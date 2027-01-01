"""Train comparable classifiers on fixed, provenance-aware dataset splits."""

import argparse
import json
import time
from importlib.metadata import version

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from darija_sentiment.baseline import metrics
from darija_sentiment.data_tools.dataset import prepare
from darija_sentiment.paths import ENCODER, MODELS
from darija_sentiment.representations import (
    ENCODER_NAME,
    ArabicEncoder,
    Word2VecFeatures,
    download_encoder,
    tfidf_features,
)
from darija_sentiment.text import clean_text


def classifiers():
    return {"logistic": LogisticRegression(max_iter=1500, class_weight="balanced", random_state=42),
            "svm": LinearSVC(class_weight="balanced", random_state=42),
            "random_forest": RandomForestClassifier(n_estimators=120, min_samples_leaf=2,
                                                     class_weight="balanced", n_jobs=4, random_state=42)}


def write_model_info(folder, result):
    packages = ["numpy", "scikit-learn", "joblib", "gensim"]
    if result["representation"] == "marbert":
        packages.extend(["torch", "transformers"])
    info = {"representation": result["representation"], "encoder": result["encoder"],
            "input": "Arabic-script comment text", "labels": {"0": "negative", "1": "positive"},
            "normalization": "darija_sentiment.text.clean_text",
            "classifiers": list(result["classifiers"]), "split_sha256": result["dataset_split_sha256"],
            "packages": {name: version(name) for name in packages}}
    (folder / "model_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")


def train(representation, allow_download=False):
    splits, manifest = prepare()
    texts = {name: [clean_text(r["comment"]) for r in rows] for name, rows in splits.items()}
    labels = {name: np.asarray([r["label"] for r in rows]) for name, rows in splits.items()}
    output = MODELS / representation
    output.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    if representation == "tfidf":
        vectorizer = tfidf_features()
    elif representation == "word2vec":
        vectorizer = Word2VecFeatures()
    elif representation == "marbert":
        if not (ENCODER / "config.json").exists():
            if not allow_download:
                raise RuntimeError("Arabic encoder is missing; rerun with --download-encoder")
            download_encoder(ENCODER)
        vectorizer = ArabicEncoder(ENCODER)
    else:
        raise ValueError("Unknown representation")
    if representation == "marbert":
        features = {name: vectorizer.transform(values) for name, values in texts.items()}
    else:
        vectorizer.fit(texts["train"])
        features = {name: vectorizer.transform(values) for name, values in texts.items()}
        joblib.dump(vectorizer, output / "vectorizer.joblib")
    results = {"representation": representation, "dataset_split_sha256": manifest["split_sha256"],
               "encoder": ENCODER_NAME if representation == "marbert" else None, "classifiers": {}}
    for name, classifier in classifiers().items():
        classifier.fit(features["train"], labels["train"])
        scores = {split: metrics(labels[split], classifier.predict(features[split]))
                  for split in ("validation", "test_holdout", "test_msac")}
        joblib.dump(classifier, output / f"{name}.joblib")
        results["classifiers"][name] = scores
    results["elapsed_seconds"] = round(time.monotonic() - started, 2)
    (output / "metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    write_model_info(output, results)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--representation", choices=("tfidf", "word2vec", "marbert", "all"), default="all")
    parser.add_argument("--download-encoder", action="store_true")
    args = parser.parse_args()
    for name in ("tfidf", "word2vec", "marbert") if args.representation == "all" else (args.representation,):
        print(f"Training {name}", flush=True)
        result = train(name, args.download_encoder)
        print(json.dumps({model: {split: round(score["classification_report"]["macro avg"]["f1-score"], 3)
                                  for split, score in scores.items()}
                          for model, scores in result["classifiers"].items()}, indent=2), flush=True)


if __name__ == "__main__":
    main()
