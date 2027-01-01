"""Streamlit dashboard for the sentiment API."""

import json
import os
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

import streamlit as st

from darija_sentiment.presentation import (
    comment_rows,
    csv_report,
    model_rows,
    summarize_labels,
)

st.set_page_config(page_title="Darija Sentiment", layout="wide")
st.title("Moroccan Darija sentiment analysis")
api_url = os.environ.get("API_URL", "http://localhost:8000").rstrip("/")

live, metrics, data_tab = st.tabs(["Live prediction", "Model metrics", "Dataset"])
with live:
    mode = st.radio("Input type", ["YouTube video", "Comments"], horizontal=True)
    value = st.text_area("Video URL or ID" if mode == "YouTube video" else "One comment per line")
    limit = st.number_input("Maximum video comments", min_value=1, max_value=500, value=100)
    caller_youtube_key = ""
    if mode == "YouTube video":
        caller_youtube_key = st.text_input(
            "YouTube API key (optional per-request override)",
            type="password",
            help="Leave blank to use the server's configured key. This value is sent only with this request.",
        ).strip()
    want_summary = st.checkbox("Generate optional LLM theme summary", value=False)
    theme_language = "en"
    if want_summary:
        theme_language = {"English": "en", "French": "fr"}[st.selectbox("Theme language", ["English", "French"])]
    if st.button("Analyze") and value.strip():
        payload = ({"video": value.strip(), "limit": int(limit)} if mode == "YouTube video"
                   else {"comments": value.splitlines()})
        payload["generate_summary"] = want_summary
        payload["theme_language"] = theme_language
        headers = {"Content-Type": "application/json"}
        api_token = os.environ.get("API_BEARER_TOKEN", "").strip()
        if api_token:
            headers["Authorization"] = f"Bearer {api_token}"
        if mode == "YouTube video" and caller_youtube_key:
            headers["X-YouTube-API-Key"] = caller_youtube_key
        request = Request(api_url + "/v1/predict", data=json.dumps(payload).encode("utf-8"),
                          headers=headers)
        try:
            with st.spinner("Fetching and analyzing comments…"), urlopen(request, timeout=180) as response:
                result = json.load(response)
            st.session_state["last_result"] = result
            st.session_state["last_mode"] = mode
        except (URLError, TimeoutError, ValueError) as exc:
            st.error(f"Could not complete the request: {exc}")
    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        predictions = result["predictions"]
        selected = result.get("selected_summary") or summarize_labels([r["label"] for r in predictions])
        consensus = result["summary"]
        st.subheader("Video sentiment summary" if st.session_state["last_mode"] == "YouTube video" else "Sentiment summary")
        st.caption(f"Selected model · {result['selected_model']}")
        cols = st.columns(3)
        count = selected["count"]
        cols[0].metric("Comments", count)
        cols[1].metric("Positive", f"{100 * selected['positive'] / count:.1f}%" if count else "—")
        cols[2].metric("Negative", f"{100 * selected['negative'] / count:.1f}%" if count else "—")
        st.bar_chart({"Positive": [selected["positive"]], "Negative": [selected["negative"]]}, y_label="Count")
        st.subheader("Per-comment predictions")
        st.dataframe(comment_rows(predictions), width="stretch")
        st.subheader("Model consensus")
        st.write(f"Positive: {consensus['positive']} · Negative: {consensus['negative']} · Tied: {consensus['tied']}")
        st.caption("Consensus uses a majority of model votes. Ties are shown separately.")
        with st.expander("Compare individual models"):
            st.dataframe(model_rows(predictions), width="stretch")
        if "summary_error" in result:
            st.warning(result["summary_error"])
        if "generated_summary" in result:
            generated = result["generated_summary"]
            st.subheader("LLM theme summary")
            st.caption("Generated from selected examples. Check the cited comments for support.")
            for label in ("positive", "negative"):
                st.write(label.title())
                for theme in generated["themes"][label]:
                    st.write(f"{theme['theme']} · {', '.join(theme['evidence'])}")
            with st.expander("Summary evidence"):
                st.dataframe(generated["evidence"], width="stretch")
        st.download_button("Download predictions as CSV", csv_report(predictions).encode("utf-8-sig"),
                           file_name="darija_predictions.csv", mime="text/csv")
with metrics:
    root = Path(__file__).resolve().parent.parent
    for name in ("tfidf", "word2vec", "marbert"):
        path = root / "artifacts/models" / name / "metrics.json"
        if path.exists():
            st.subheader(name)
            data = json.loads(path.read_text(encoding="utf-8"))
            st.dataframe([{ "classifier": model, "split": split,
                            "macro_f1": score["classification_report"]["macro avg"]["f1-score"]}
                          for model, splits in data["classifiers"].items() for split, score in splits.items()],
                         width="stretch")
    tuned_path = Path(__file__).resolve().parent.parent / "artifacts/experiments/marbert_finetuned/metrics.json"
    if tuned_path.exists():
        st.subheader("Fine-tuned MARBERT")
        tuned = json.loads(tuned_path.read_text(encoding="utf-8"))
        st.dataframe([{ "split": split, "macro_f1": tuned[split]["macro_f1"]}
                      for split in ("validation", "test_holdout", "test_msac")], width="stretch")
with data_tab:
    path = Path(__file__).resolve().parent.parent / "reports/dataset_manifest.json"
    if path.exists():
        manifest = json.loads(path.read_text(encoding="utf-8"))
        st.write("Rows by split", {name: split["rows"] for name, split in manifest["splits"].items()})
        st.json(manifest["splits"])
    else:
        st.info("Dataset manifest is unavailable.")
