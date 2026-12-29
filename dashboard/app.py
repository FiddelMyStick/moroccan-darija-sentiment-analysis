"""Streamlit dashboard for the sentiment API."""

import json
import os
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

import streamlit as st

st.set_page_config(page_title="Darija Sentiment", layout="wide")
st.title("Moroccan Darija sentiment analysis")
api_url = os.environ.get("API_URL", "http://localhost:8000").rstrip("/")

live, metrics, data_tab = st.tabs(["Live prediction", "Model metrics", "Dataset"])
with live:
    mode = st.radio("Input type", ["YouTube video", "Comments"], horizontal=True)
    value = st.text_area("Video URL or ID" if mode == "YouTube video" else "One comment per line")
    limit = st.number_input("Maximum video comments", min_value=1, max_value=500, value=100)
    if st.button("Analyze") and value.strip():
        payload = ({"video": value.strip(), "limit": int(limit)} if mode == "YouTube video"
                   else {"comments": value.splitlines()})
        request = Request(api_url + "/v1/predict", data=json.dumps(payload).encode("utf-8"),
                          headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=180) as response:
                result = json.load(response)
            st.json(result["summary"])
            st.dataframe(result["predictions"], width="stretch")
        except (URLError, TimeoutError, ValueError) as exc:
            st.error(f"Could not complete the request: {exc}")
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
