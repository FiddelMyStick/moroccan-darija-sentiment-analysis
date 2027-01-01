"""Compare recent prediction summaries with training reference statistics."""

import argparse
import json
from pathlib import Path
from statistics import mean

from .baseline import ROOT
from .data_tools.dataset import prepare

REFERENCE_PATH = ROOT / "artifacts/models/drift_reference.json"


def build_reference():
    splits, _ = prepare()
    texts = [r["comment"] for r in splits["train"]]
    return {"mean_length": mean(map(len, texts)),
            "arabic_fraction": mean(any("\u0600" <= c <= "\u06ff" for c in t) for t in texts),
            "positive_fraction": mean(r["label"] for r in splits["train"])}


def reference():
    if REFERENCE_PATH.exists():
        return json.loads(REFERENCE_PATH.read_text(encoding="utf-8"))
    return build_reference()


def check(path, reference_stats=None):
    base = reference() if reference_stats is None else reference_stats
    with Path(path).open(encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream if line.strip()]
    if not rows:
        raise ValueError("No prediction summaries available")
    count = sum(row["count"] for row in rows)
    decided = sum(row["summary"]["positive"] + row["summary"]["negative"] for row in rows)
    observed = {key: sum(row[key] * row["count"] for row in rows) / count
                for key in ("mean_length", "arabic_fraction")}
    observed["positive_fraction"] = sum(row["summary"]["positive"] for row in rows) / decided if decided else None
    flags = {"length_shift": abs(observed["mean_length"] - base["mean_length"]) / max(base["mean_length"], 1) > 0.5,
             "script_shift": abs(observed["arabic_fraction"] - base["arabic_fraction"]) > 0.2,
             "positive_rate_shift": observed["positive_fraction"] is not None and
                abs(observed["positive_fraction"] - base["positive_fraction"]) > 0.2}
    return {"count": count, "reference": base, "observed": observed, "flags": flags, "drift": any(flags.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=Path, default=ROOT / "logs/predictions.jsonl")
    parser.add_argument("--write-reference", action="store_true")
    args = parser.parse_args()
    if args.write_reference:
        REFERENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
        REFERENCE_PATH.write_text(json.dumps(build_reference(), indent=2), encoding="utf-8")
        print(f"Saved {REFERENCE_PATH}")
        return
    result = check(args.logs)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(result["drift"]))

if __name__ == "__main__":
    main()
