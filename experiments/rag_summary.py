"""Retrieve representative CSV comments and optionally summarize them with a local LLM."""

import argparse
import csv
import json
from pathlib import Path

from darija_sentiment.rag import GROUPS, THEME_LANGUAGES, retrieve, summarize


def read_comments(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"Comment", "Selected prediction"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV needs Comment and Selected prediction columns")
        rows = []
        seen = set()
        for index, row in enumerate(reader, 1):
            text = (row["Comment"] or "").strip()
            label = (row["Selected prediction"] or "").strip()
            if not text or label not in GROUPS or text in seen:
                continue
            seen.add(text)
            rows.append({"id": f"C{index:03d}", "label": label, "text": text})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--per-class", type=int, default=4)
    parser.add_argument("--base-url", help="Local llama.cpp server origin, without /v1")
    parser.add_argument("--model", help="Model name reported by the local server")
    parser.add_argument("--language", choices=THEME_LANGUAGES, default="en", help="Output theme language")
    parser.add_argument("--dry-run", action="store_true", help="Retrieve evidence without calling an LLM")
    parser.add_argument("--output", type=Path, help="Write UTF-8 JSON to a file")
    args = parser.parse_args()
    if not args.dry_run and not (args.base_url and args.model):
        parser.error("Provide --base-url and --model, or use --dry-run")
    try:
        evidence = retrieve(read_comments(args.csv), args.per_class)
        result = {"evidence": evidence}
        if not args.dry_run:
            result["summary"] = summarize(evidence, args.base_url, args.model, args.language)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Saved {len(evidence)} evidence comments to {args.output}")
        else:
            print(json.dumps(result, ensure_ascii=True, indent=2))
    except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
        parser.exit(1, f"Could not complete the summary: {exc}\n")


if __name__ == "__main__":
    main()
