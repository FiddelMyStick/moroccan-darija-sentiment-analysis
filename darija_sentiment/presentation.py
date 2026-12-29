"""Prepare prediction reports for display and CSV export."""

import csv
import io
from collections import Counter

LABEL_NAMES = {0: "Negative", 1: "Positive", None: "Tied"}


def summarize_labels(labels):
    counts = Counter(labels)
    decided = counts[0] + counts[1]
    return {"count": len(labels), "positive": counts[1], "negative": counts[0],
            "tied": counts[None], "positive_fraction": counts[1] / decided if decided else None}


def comment_rows(predictions):
    return [{"Comment": r["comment"], "Selected prediction": LABEL_NAMES[r["label"]],
             "Model consensus": LABEL_NAMES[r["consensus"]]} for r in predictions]


def model_rows(predictions):
    return [{"Comment": r["comment"], **{name: LABEL_NAMES[label] for name, label in r["models"].items()}}
            for r in predictions]


def csv_report(predictions):
    rows = [{**base, **{name: LABEL_NAMES[label] for name, label in pred["models"].items()}}
            for base, pred in zip(comment_rows(predictions), predictions)]
    if not rows:
        return ""
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()
