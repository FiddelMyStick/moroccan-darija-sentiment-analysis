"""Show feature contributions for the saved TF-IDF logistic baseline."""

import argparse
import json
from pathlib import Path

import joblib

from darija_sentiment.baseline import ROOT
from darija_sentiment.text import clean_text


def explain(vectorizer, classifier, text, top=8):
    """Decompose the binary logistic decision score into feature contributions."""
    if top < 1:
        raise ValueError("top must be positive")
    if list(classifier.classes_) != [0, 1]:
        raise ValueError("Expected a binary classifier with classes 0 and 1")
    features = vectorizer.transform([clean_text(text)]).tocsr()
    names = vectorizer.get_feature_names_out()
    weights = classifier.coef_[0]
    contributions = [(str(names[i]), float(value * weights[i]))
                     for i, value in zip(features.indices, features.data)]
    positive = sorted((item for item in contributions if item[1] > 0), key=lambda item: -item[1])[:top]
    negative = sorted((item for item in contributions if item[1] < 0), key=lambda item: item[1])[:top]
    return {"model": "tfidf/logistic", "prediction": int(classifier.predict(features)[0]),
            "decision_score": float(classifier.decision_function(features)[0]),
            "intercept": float(classifier.intercept_[0]),
            "sum_feature_contributions": sum(value for _, value in contributions),
            "positive_features": [{"feature": name, "contribution": value} for name, value in positive],
            "negative_features": [{"feature": name, "contribution": value} for name, value in negative]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", required=True)
    parser.add_argument("--model-dir", type=Path, default=ROOT / "artifacts/models/tfidf")
    parser.add_argument("--top", type=int, default=8)
    args = parser.parse_args()
    vectorizer = joblib.load(args.model_dir / "vectorizer.joblib")
    classifier = joblib.load(args.model_dir / "logistic.joblib")
    print(json.dumps(explain(vectorizer, classifier, args.text, args.top), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
