"""Exercise drift checks with synthetic summaries and the saved training reference."""

import argparse
import json
import tempfile
from pathlib import Path

from darija_sentiment.drift import check, reference


def run_demo(base):
    count = 100
    positives = round(base["positive_fraction"] * count)
    scenarios = {
        "reference_like": {"count": count, "mean_length": base["mean_length"],
                           "arabic_fraction": base["arabic_fraction"],
                           "summary": {"positive": positives, "negative": count - positives}},
        "shifted": {"count": count, "mean_length": base["mean_length"] * 2,
                    "arabic_fraction": 0.0 if base["arabic_fraction"] > 0.5 else 1.0,
                    "summary": {"positive": count if base["positive_fraction"] < 0.5 else 0,
                                "negative": 0 if base["positive_fraction"] < 0.5 else count}},
    }
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "summaries.jsonl"
        results = {}
        for name, row in scenarios.items():
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            results[name] = check(path, reference_stats=base)
    return {"scope": "Synthetic aggregate summaries; not measured production drift.", "scenarios": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional JSON result path")
    args = parser.parse_args()
    result = json.dumps(run_demo(reference()), indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result + "\n", encoding="utf-8")
    else:
        print(result)


if __name__ == "__main__":
    main()
