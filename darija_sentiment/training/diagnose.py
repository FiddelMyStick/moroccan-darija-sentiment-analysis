"""Compare frozen and fine-tuned MARBERT on validation data and CPU latency."""

import argparse
import json
import re
import time
import unicodedata
from pathlib import Path

from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

from darija_sentiment.baseline import ROOT
from darija_sentiment.data_tools.dataset import prepare
from darija_sentiment.paths import ENCODER, MODELS
from darija_sentiment.representations import ArabicEncoder, FineTunedEncoder
from darija_sentiment.text import clean_text

NEGATION = re.compile(r"(?:^|\s)(?:ماشي|مشي|مش|لا|لم|ما|مكاينش|ماكينش)(?:\s|$)")


def slices(rows):
    groups = {name: [] for name in ("short", "medium", "long", "negation", "emoji", "negative", "positive")}
    for i, row in enumerate(rows):
        text = clean_text(row["comment"])
        words = len(text.split())
        groups["short" if words <= 3 else "medium" if words <= 10 else "long"].append(i)
        if NEGATION.search(text):
            groups["negation"].append(i)
        if any(unicodedata.category(c) in ("So", "Sk") for c in text):
            groups["emoji"].append(i)
        groups["positive" if row["label"] else "negative"].append(i)
    return groups


def metrics(truth, predictions):
    if not len(truth):
        return {"count": 0}
    return {"count": len(truth), "accuracy": accuracy_score(truth, predictions),
            "macro_f1": f1_score(truth, predictions, labels=[0, 1], average="macro", zero_division=0),
            "confusion_matrix": confusion_matrix(truth, predictions, labels=[0, 1]).tolist()}


def benchmark(predict, texts):
    single = texts[:8]
    batch = texts[:32]
    predict(single[:1])
    start = time.perf_counter()
    for text in single:
        predict([text])
    single_ms = (time.perf_counter() - start) * 1000 / len(single)
    start = time.perf_counter()
    predict(batch)
    return {"single_mean_ms": round(single_ms, 2), "batch_count": len(batch),
            "batch_ms": round((time.perf_counter() - start) * 1000, 2)}


def run(output):
    import joblib
    import torch

    torch.set_num_threads(min(4, torch.get_num_threads()))
    splits, manifest = prepare()
    rows = splits["validation"]
    texts = [clean_text(r["comment"]) for r in rows]
    truth = [r["label"] for r in rows]
    classifier = joblib.load(MODELS / "marbert/logistic.joblib")
    frozen = ArabicEncoder(ENCODER, device="cpu")

    def frozen_predict(batch):
        return classifier.predict(frozen.transform(batch)).tolist()

    print("Evaluating frozen MARBERT on CPU", flush=True)
    frozen_predictions = frozen_predict(texts)
    frozen_speed = benchmark(frozen_predict, texts)
    frozen = None
    tuned = FineTunedEncoder(ROOT / "artifacts/experiments/marbert_finetuned/model", device="cpu")

    def tuned_predict(batch):
        return tuned.transform(batch).argmax(axis=1).tolist()

    print("Evaluating fine-tuned MARBERT on CPU", flush=True)
    tuned_predictions = tuned_predict(texts)
    tuned_speed = benchmark(tuned_predict, texts)
    groups = {"all": list(range(len(rows))), **slices(rows)}
    results = {"validation_sha256": manifest["split_sha256"]["validation"], "device": "cpu", "torch_threads": torch.get_num_threads(),
               "latency": {"frozen": frozen_speed, "finetuned": tuned_speed}, "slices": {}}
    for name, indices in groups.items():
        results["slices"][name] = {"frozen": metrics([truth[i] for i in indices], [frozen_predictions[i] for i in indices]),
                                  "finetuned": metrics([truth[i] for i in indices], [tuned_predictions[i] for i in indices])}
    results["paired_changes"] = {"corrected": sum(a != y and b == y for a, b, y in zip(frozen_predictions, tuned_predictions, truth)),
                                "regressed": sum(a == y and b != y for a, b, y in zip(frozen_predictions, tuned_predictions, truth))}
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps({"overall": results["slices"]["all"], "latency": results["latency"],
                      "paired_changes": results["paired_changes"]}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "reports/validation_diagnostics.json")
    run(parser.parse_args().output)

if __name__ == "__main__":
    main()
