"""Fetch a video's comments and generate a baseline sentiment report."""

import argparse
import json
from pathlib import Path

from .baseline import ROOT, predict
from .config import youtube_key
from .youtube import fetch_comments, parse_video_id, youtube_page


def run_video(video, api_key, model, output_dir, limit=None):
    video_id = parse_video_id(video)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    comments = fetch_comments(video_id, lambda v, t, s: youtube_page(api_key, v, t, s), limit)
    raw = output_dir / "comments.json"
    raw.write_text(json.dumps(comments, ensure_ascii=False, indent=2), encoding="utf-8")
    return predict(raw, model, output_dir / "sentiment.json")["summary"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--model", type=Path, default=ROOT / "artifacts/tfidf/model.joblib")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    key = youtube_key()
    if not key:
        parser.error("Set YOUTUBE_API_KEY in the project .env file before fetching")
    print(json.dumps(run_video(args.video, key, args.model, args.output, args.limit), indent=2))


if __name__ == "__main__":
    main()
