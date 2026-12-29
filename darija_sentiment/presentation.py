"""Prepare prediction reports for display and CSV export."""

import csv
import io

LABEL_NAMES = {0: "Negative", 1: "Positive", None: "Tied"}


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
