"""Load saved representations once and compare their classifiers."""

import json
from collections import Counter

import joblib

from .baseline import ROOT
from .representations import ArabicEncoder, FineTunedEncoder, LogitClassifier
from .text import clean_text
from .train_models import ENCODER, MODELS


def summarize_labels(labels):
    counts = Counter(labels)
    decided = counts[0] + counts[1]
    return {"count": len(labels), "positive": counts[1], "negative": counts[0],
            "tied": counts[None], "positive_fraction": counts[1] / decided if decided else None}


class ModelRegistry:
    def __init__(self, model_dir=MODELS, encoder_dir=ENCODER, include_finetuned=False):
        self.models = {}
        self.vectorizers = {}
        self.scores = {}
        for representation in ("tfidf", "word2vec", "marbert"):
            folder = model_dir / representation
            if not (folder / "metrics.json").exists():
                continue
            metrics = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
            self.vectorizers[representation] = (ArabicEncoder(encoder_dir) if representation == "marbert"
                                                 else joblib.load(folder / "vectorizer.joblib"))
            self.models[representation] = {}
            for classifier, scores in metrics["classifiers"].items():
                self.models[representation][classifier] = joblib.load(folder / f"{classifier}.joblib")
                self.scores[f"{representation}/{classifier}"] = scores["validation"]["classification_report"]["macro avg"]["f1-score"]
        if include_finetuned:
            folder = ROOT / "artifacts/experiments/marbert_finetuned"
            result = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
            self.vectorizers["marbert_finetuned"] = FineTunedEncoder(folder / "model")
            self.models["marbert_finetuned"] = {"head": LogitClassifier()}
            self.scores["marbert_finetuned/head"] = result["validation"]["macro_f1"]
        if not self.scores:
            raise RuntimeError("No trained models found")
        self.best = max(self.scores, key=self.scores.get)

    def predict(self, texts):
        cleaned = [clean_text(text) for text in texts]
        if any(not text for text in cleaned):
            raise ValueError("Comments must contain text after normalization")
        predictions = [{} for _ in texts]
        for representation, vectorizer in self.vectorizers.items():
            features = vectorizer.transform(cleaned)
            for name, classifier in self.models[representation].items():
                for row, label in zip(predictions, classifier.predict(features)):
                    row[f"{representation}/{name}"] = int(label)
        results = []
        for text, votes in zip(texts, predictions):
            counts = Counter(votes.values())
            consensus = None if counts[0] == counts[1] else int(counts[1] > counts[0])
            results.append({"comment": text, "label": votes[self.best], "consensus": consensus, "models": votes})
        return {"selected_model": self.best,
                "summary": summarize_labels([r["consensus"] for r in results]),
                "selected_summary": summarize_labels([r["label"] for r in results]), "predictions": results}
