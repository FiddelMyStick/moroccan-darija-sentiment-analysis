"""Train and run a reproducible TF-IDF sentiment baseline."""

import argparse
import hashlib
import html
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import joblib
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

ROOT = Path(__file__).resolve().parent.parent
URL = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
BREAK = re.compile(r"<br\s*/?>", re.IGNORECASE)


def normalize(text):
    """Light normalization shared by training and prediction."""
    text = unicodedata.normalize("NFKC", html.unescape(text))
    text = BREAK.sub(" ", text)
    text = URL.sub(" ", text)
    return " ".join(text.split())


def read_rows(path):
    with Path(path).open(encoding="utf-8-sig") as stream:
        rows = json.load(stream)
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Expected a JSON array of comment objects")
    return rows


def labeled_rows(rows):
    """Keep one example per normalized text, excluding conflicting labels."""
    groups = {}
    skipped = 0
    for row in rows:
        text = normalize(row.get("comment", "")) if isinstance(row.get("comment"), str) else ""
        label = row.get("label")
        if not text or type(label) is not int or label not in (0, 1):
            skipped += 1
            continue
        groups.setdefault(text, set()).add(label)
    conflicts = sum(len(labels) > 1 for labels in groups.values())
    examples = [(text, next(iter(labels))) for text, labels in groups.items() if len(labels) == 1]
    return examples, {"invalid_rows": skipped, "conflicting_texts": conflicts,
                      "duplicate_rows": len(rows) - skipped - len(groups)}


def make_model():
    features = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=30000, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), max_features=50000,
                                sublinear_tf=True)),
    ])
    return Pipeline([("features", features), ("classifier", LogisticRegression(
        max_iter=1000, class_weight="balanced", random_state=42))])


def metrics(y_true, predicted):
    return {"classification_report": classification_report(
        y_true, predicted, labels=[0, 1], output_dict=True, zero_division=0),
        "confusion_matrix": confusion_matrix(y_true, predicted, labels=[0, 1]).tolist()}


def train(data_path, output_dir):
    data_path, output_dir = Path(data_path), Path(output_dir)
    examples, audit = labeled_rows(read_rows(data_path))
    texts, labels = zip(*examples) if examples else ([], [])
    if len(set(labels)) != 2:
        raise ValueError("Training requires both labels after deduplication")
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, stratify=labels, random_state=42)
    model = make_model()
    model.fit(x_train, y_train)
    dummy = DummyClassifier(strategy="most_frequent")
    dummy.fit([[0]] * len(y_train), y_train)
    report = {
        "model": "word_char_tfidf_logistic_regression",
        "data_sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
        "random_state": 42, "test_fraction": 0.2,
        "audit": audit, "unique_examples": len(examples),
        "label_counts": dict(Counter(labels)), "train_count": len(y_train), "test_count": len(y_test),
        "holdout": metrics(y_test, model.predict(x_test)),
        "dummy_holdout": metrics(y_test, dummy.predict([[0]] * len(y_test))),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_dir / "model.joblib")
    (output_dir / "metrics.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def predict(data_path, model_path, output_path):
    rows = read_rows(data_path)
    model = joblib.load(model_path)
    valid = [(i, normalize(row["comment"])) for i, row in enumerate(rows)
             if isinstance(row.get("comment"), str) and normalize(row["comment"])]
    predictions = model.predict([text for _, text in valid]) if valid else []
    results = [{"row_index": i, "comment": rows[i]["comment"], "label": int(label)}
               for (i, _), label in zip(valid, predictions)]
    counts = Counter(row["label"] for row in results)
    report = {"summary": {"predicted": len(results), "skipped": len(rows) - len(results),
                          "negative": counts[0], "positive": counts[1],
                          "positive_fraction": counts[1] / len(results) if results else None},
              "predictions": results}
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def evaluate(data_path, model_path, training_data):
    """Evaluate on labeled examples absent from the training source."""
    train_examples, _ = labeled_rows(read_rows(training_data))
    seen = {text for text, _ in train_examples}
    examples, audit = labeled_rows(read_rows(data_path))
    unseen = [(text, label) for text, label in examples if text not in seen]
    if not unseen:
        raise ValueError("No unseen labeled examples remain")
    texts, labels = zip(*unseen)
    model = joblib.load(model_path)
    return {"evaluated": len(unseen), "excluded_overlap": len(examples) - len(unseen),
            "audit": audit, "metrics": metrics(labels, model.predict(texts))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    train_parser = commands.add_parser("train")
    train_parser.add_argument("--data", type=Path, default=ROOT / "data/annotations/legacy_youtube_train.json")
    train_parser.add_argument("--output", type=Path, default=ROOT / "artifacts/tfidf")
    predict_parser = commands.add_parser("predict")
    predict_parser.add_argument("--data", type=Path, required=True)
    predict_parser.add_argument("--model", type=Path, default=ROOT / "artifacts/tfidf/model.joblib")
    predict_parser.add_argument("--output", type=Path, required=True)
    evaluate_parser = commands.add_parser("evaluate")
    evaluate_parser.add_argument("--data", type=Path, required=True)
    evaluate_parser.add_argument("--model", type=Path, default=ROOT / "artifacts/tfidf/model.joblib")
    evaluate_parser.add_argument("--training-data", type=Path,
                                 default=ROOT / "data/annotations/legacy_youtube_train.json")
    evaluate_parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "train":
        report = train(args.data, args.output)
        print(json.dumps({"test_count": report["test_count"], "holdout": report["holdout"]}, indent=2))
    elif args.command == "predict":
        print(json.dumps(predict(args.data, args.model, args.output)["summary"], indent=2))
    else:
        report = evaluate(args.data, args.model, args.training_data)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
