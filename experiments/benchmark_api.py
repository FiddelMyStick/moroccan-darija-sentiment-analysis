"""Measure in-process FastAPI direct-text prediction latency with the real model registry."""

import argparse
import json
import math
import os
import platform
import statistics
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

SAMPLES = (
    "هاد الشرح زوين بزاف",
    "الصوت خايب وما واضحش",
    "عجبني المونتاج ديال الفيديو",
    "الفيديو طويل بزاف",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-sizes", type=int, nargs="+", default=[1, 8, 32])
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.batch_sizes or min(args.batch_sizes) < 1 or args.warmup < 0 or args.repeats < 1 or args.threads < 1:
        parser.error("Batch sizes, repeats and threads must be positive; warmup must be nonnegative")

    import torch
    from fastapi.testclient import TestClient

    from darija_sentiment.api import app

    torch.set_num_threads(args.threads)
    os.environ["INCLUDE_FINETUNED"] = "1"
    results = []
    with (tempfile.TemporaryDirectory() as folder,
          patch("darija_sentiment.api.LOG_DIR", Path(folder)), TestClient(app) as client):
        for size in args.batch_sizes:
            comments = [SAMPLES[index % len(SAMPLES)] for index in range(size)]

            def request_once(current_comments=comments):
                response = client.post("/v1/predict", json={"comments": current_comments})
                response.raise_for_status()
                return response.json()["selected_model"]

            for _ in range(args.warmup):
                request_once()
            measurements = []
            selected_model = ""
            for _ in range(args.repeats):
                started = time.perf_counter()
                selected_model = request_once()
                measurements.append((time.perf_counter() - started) * 1000)
            ordered = sorted(measurements)
            results.append({
                "batch_size": size,
                "mean_request_ms": statistics.mean(measurements),
                "median_request_ms": statistics.median(measurements),
                "p95_request_ms": ordered[math.ceil(0.95 * args.repeats) - 1],
                "mean_ms_per_comment": statistics.mean(measurements) / size,
                "selected_model": selected_model,
            })

    report = {
        "scope": "FastAPI TestClient direct-text request; includes app preprocessing, inference, response serialization and test-client overhead. Excludes process/model startup, network sockets, YouTube and optional LLM.",
        "platform": platform.platform(),
        "threads": args.threads,
        "warmup_requests_per_batch": args.warmup,
        "measured_requests_per_batch": args.repeats,
        "results": results,
    }
    output = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
