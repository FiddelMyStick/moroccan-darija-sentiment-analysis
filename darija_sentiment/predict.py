"""Predict sentiment for text, a JSON file, or a YouTube video."""

import argparse
import json
from pathlib import Path

from .baseline import read_rows
from .config import youtube_key
from .inference import ModelRegistry
from .text import clean_text
from .youtube import fetch_comments, parse_video_id, youtube_page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", action="append")
    source.add_argument("--data", type=Path)
    source.add_argument("--video")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--include-finetuned", action="store_true", help="Include the local experimental checkpoint")
    args = parser.parse_args()
    if args.video:
        key = youtube_key()
        if not key:
            parser.error("Set YOUTUBE_API_KEY in .env")
        rows = fetch_comments(parse_video_id(args.video), lambda v, t, s: youtube_page(key, v, t, s), args.limit)
        texts = [row["comment"] for row in rows]
    elif args.data:
        texts = [row["comment"] for row in read_rows(args.data) if isinstance(row.get("comment"), str)]
    else:
        texts = args.text
    texts = [text for text in texts if clean_text(text)]
    if not texts:
        parser.error("No usable comments")
    report = ModelRegistry(include_finetuned=args.include_finetuned).predict(texts)
    output = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
