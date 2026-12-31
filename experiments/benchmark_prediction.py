"""Measure local fine-tuned model inference, excluding model loading and HTTP."""

import argparse
import json
import math
import platform
import statistics
import time
from pathlib import Path

from darija_sentiment.baseline import ROOT
from darija_sentiment.representations import FineTunedEncoder, LogitClassifier
from darija_sentiment.text import clean_text

SAMPLES = (
    "هاد الشرح زوين بزاف",
    "الصوت خايب وما واضحش",
    "عجبني المونتاج ديال الفيديو",
    "الفيديو طويل بزاف",
)


def measure(predict, batch_sizes, warmup, repeats, synchronize=lambda: None):
    if not batch_sizes or any(size < 1 for size in batch_sizes) or warmup < 0 or repeats < 1:
        raise ValueError("Use positive batch sizes and repeats, and nonnegative warmup")
    results = []
    for size in batch_sizes:
        batch = [SAMPLES[i % len(SAMPLES)] for i in range(size)]
        for _ in range(warmup):
            predict(batch)
            synchronize()
        elapsed = []
        for _ in range(repeats):
            synchronize()
            start = time.perf_counter()
            predict(batch)
            synchronize()
            elapsed.append((time.perf_counter() - start) * 1000)
        ordered = sorted(elapsed)
        results.append({"batch_size": size, "mean_ms": statistics.mean(elapsed),
                        "median_ms": statistics.median(elapsed),
                        "p95_ms": ordered[math.ceil(0.95 * repeats) - 1],
                        "mean_ms_per_comment": statistics.mean(elapsed) / size})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=ROOT / "artifacts/experiments/marbert_finetuned/model")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--batch-sizes", type=int, nargs="+", default=[1, 8, 32])
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.threads < 1 or min(args.batch_sizes) < 1 or args.warmup < 0 or args.repeats < 1:
        parser.error("Threads, batch sizes and repeats must be positive; warmup must be nonnegative")
    import torch

    torch.set_num_threads(args.threads)
    encoder = FineTunedEncoder(args.model_dir, device=args.device)
    classifier = LogitClassifier()

    def predict(batch):
        return classifier.predict(encoder.transform([clean_text(text) for text in batch]))

    synchronize = torch.cuda.synchronize if args.device == "cuda" else lambda: None
    results = measure(predict, args.batch_sizes, args.warmup, args.repeats, synchronize)
    report = {"scope": "Local normalization, tokenization and fine-tuned inference; excludes startup, HTTP, YouTube and LLM.",
              "device": args.device, "torch_threads": args.threads, "platform": platform.platform(),
              "warmup": args.warmup, "repeats": args.repeats, "results": results}
    output = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
