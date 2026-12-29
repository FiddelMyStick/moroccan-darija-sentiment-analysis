"""Audit the MSAC ARFF corpus without merging it into training data."""

import argparse
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from .baseline import ROOT, normalize, read_rows

RECORD = re.compile(r"^(['\"])(.*)\1\s*,\s*(pos|neg)\s*$", re.IGNORECASE)


def read_msac(path):
    rows, malformed, in_data = [], 0, False
    with Path(path).open(encoding="utf-8-sig") as stream:
        for line in stream:
            line = line.strip()
            if not in_data:
                in_data = line.lower() == "@data"
                continue
            if not line or line.startswith("%"):
                continue
            match = RECORD.fullmatch(line)
            if not match:
                malformed += 1
                continue
            quote, text, label = match.groups()
            text = text.replace("\\" + quote, quote).replace(quote * 2, quote).replace("\\\\", "\\")
            rows.append((text, label.lower()))
    if not in_data:
        raise ValueError("ARFF @data section not found")
    return rows, malformed


def script_profile(text):
    letters = [c for c in text if c.isalpha()]
    arabic = sum("ARABIC" in unicodedata.name(c, "") for c in letters)
    latin = sum("LATIN" in unicodedata.name(c, "") for c in letters)
    if arabic and latin:
        return "arabic_and_latin"
    if arabic:
        return "arabic_only"
    if latin:
        return "latin_only"
    return "other_or_no_letters"


def audit(path):
    if Path(path).suffix.lower() == ".json":
        rows = [(r["comment"], "pos" if r["label"] == 1 else "neg") for r in read_rows(path)]
        malformed = 0
    else:
        rows, malformed = read_msac(path)
    groups = defaultdict(set)
    for text, label in rows:
        groups[normalize(text)].add(label)
    reference = set()
    for name in ("data/annotations/legacy_youtube_train.json", "data/annotations/legacy_youtube_test.json",
                 "data/annotations/annotator_01.json", "data/annotations/annotator_02.json", "data/annotations/annotator_03.json",
                 "data/annotations/annotator_04.json"):
        source = ROOT / name
        if source.exists():
            reference.update(normalize(r["comment"]) for r in read_rows(source) if isinstance(r.get("comment"), str))
    lengths = [len(text.split()) for text, _ in rows]
    return {"rows": len(rows), "unparsed_lines": malformed,
            "labels": dict(Counter(label for _, label in rows)),
            "script_profiles": dict(Counter(script_profile(text) for text, _ in rows)),
            "median_words": statistics.median(lengths) if lengths else None,
            "unique_normalized_texts": len(groups),
            "conflicting_texts": sum(len(labels) > 1 for labels in groups.values()),
            "exact_normalized_overlap_with_youtube": len(set(groups) & reference)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data/annotations/msac.json")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/msac_audit.json")
    args = parser.parse_args()
    result = audit(args.data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
