"""Run a small, illustrative Darija script and emoji smoke test."""

import argparse
import json
from pathlib import Path

from darija_sentiment.baseline import ROOT

# Hand-written examples for diagnostics only. These are not training data.
PAIRS = (
    (1, "هاد الفيديو زوين بزاف", "had lvideo zwin bzaf", "😊"),
    (0, "هاد الفيديو خايب بزاف", "had lvideo khayb bzaf", "😡"),
    (1, "عجبني الشرح ديالك", "3jbni char7 dyalk", "❤️"),
    (0, "ما عجبنيش الشرح", "ma 3jbni ch char7", "👎"),
    (1, "خدمة نقية وتستاهل الدعم", "khedma n9iya w tstahel dda3m", "👏"),
    (0, "الصوت خايب وما واضحش", "ssout khayb w ma wade7ch", "😞"),
    (1, "شكرا على هاد المجهود", "chokran 3la had lmajhoud", "🙏"),
    (0, "ماشي مزيان نهائيا", "machi mzyan nihaiyan", "😠"),
)


def examples():
    return [{"pair": i, "label": label, "variant": variant, "text": text}
            for i, (label, arabic, latin, emoji) in enumerate(PAIRS)
            for variant, text in (("arabic", arabic), ("latin", latin), ("arabic_emoji", f"{arabic} {emoji}"))]


def summarize(rows, predictions):
    if len(rows) != len(predictions):
        raise ValueError("Prediction count does not match examples")
    details = [{**row, "prediction": int(pred)} for row, pred in zip(rows, predictions)]
    groups = {}
    for variant in ("arabic", "latin", "arabic_emoji"):
        subset = [r for r in details if r["variant"] == variant]
        groups[variant] = {"correct": sum(r["prediction"] == r["label"] for r in subset), "count": len(subset)}
    by_pair = {}
    for row in details:
        by_pair.setdefault(row["pair"], {})[row["variant"]] = row["prediction"]
    return {"scope": "Hand-written smoke examples only; not an estimate of real-world accuracy.",
            "variants": groups,
            "latin_agrees_with_arabic": sum(p["latin"] == p["arabic"] for p in by_pair.values()),
            "emoji_agrees_with_arabic": sum(p["arabic_emoji"] == p["arabic"] for p in by_pair.values()),
            "pairs": len(by_pair), "examples": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "reports/variation_smoke.json")
    args = parser.parse_args()
    from darija_sentiment.representations import FineTunedEncoder

    encoder = FineTunedEncoder(ROOT / "artifacts/experiments/marbert_finetuned/model", device="cpu")
    rows = examples()
    result = summarize(rows, encoder.transform([r["text"] for r in rows]).argmax(axis=1))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "examples"}, indent=2))


if __name__ == "__main__":
    main()
