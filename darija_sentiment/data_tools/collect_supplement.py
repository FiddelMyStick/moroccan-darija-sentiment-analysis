"""Collect additional comments without changing existing annotation batches."""

import argparse
import json
from collections import Counter
from itertools import zip_longest
from pathlib import Path

from darija_sentiment.baseline import ROOT, normalize, read_rows
from darija_sentiment.config import youtube_key
from darija_sentiment.data_tools.dataset import NAMES
from darija_sentiment.data_tools.label_collection import (
    arabic_candidate,
    channel_videos,
    fingerprint,
)
from darija_sentiment.youtube import fetch_comments, youtube_page

CHANNELS = {
    "Le360": "UCGYE6-D0--78oXa4wDiOk6g",
    "MEDI1 TV": "UCfXlL8avQjg74WbRyksr9bQ",
}


def exclusion_hashes(previous):
    rows = list(previous)
    for name in ("legacy/data/badr_jsn/youtube_comments.comments.json", "data/annotations/legacy_youtube_train.json",
                 "data/annotations/legacy_youtube_test.json", "legacy/data/badr_jsn/youtube_comments.transliterated.json"):
        rows.extend(read_rows(ROOT / name))
    return {fingerprint(row["comment"]) for row in rows if isinstance(row.get("comment"), str)}


def collect(videos, key, target, per_video, seen, fetch=fetch_comments, page=youtube_page):
    selected, errors = [], []
    for video in dict.fromkeys(videos):
        try:
            rows = fetch(video, lambda v, t, s: page(key, v, t, s), per_video)
        except RuntimeError as exc:
            errors.append({"video_id": video, "error": str(exc)})
            continue
        for row in rows:
            text = row.get("comment")
            if not isinstance(text, str) or not arabic_candidate(text):
                continue
            digest = fingerprint(text)
            if digest in seen:
                continue
            seen.add(digest)
            selected.append({"id": row.get("comment_id") or digest, "video_id": video,
                             "comment": text, "normalized_comment": normalize(text),
                             "source": "youtube", "label": None, "notes": ""})
            if len(selected) == target:
                return selected, errors
    return selected, errors


def write_supplement(rows, output, previous_sizes, errors):
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Output folder is not empty; choose a new folder")
    output.mkdir(parents=True, exist_ok=True)
    batches = [[] for _ in range(4)]
    sizes = list(previous_sizes)
    for row in rows:
        index = min(range(4), key=lambda i: (sizes[i], i))
        batches[index].append(row)
        sizes[index] += 1
    for index, batch in enumerate(batches, 1):
        (output / f"annotator_{index}.json").write_text(
            json.dumps(batch, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "all_comments.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {"total": len(rows), "batch_sizes": list(map(len, batches)), "combined_sizes": sizes,
               "videos": dict(Counter(row["video_id"] for row in rows)), "fetch_errors": errors}
    (output / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, default=ROOT / "data/annotations")
    parser.add_argument("--output", type=Path, default=ROOT / "data/new_supplement")
    parser.add_argument("--target", type=int, default=1227)
    parser.add_argument("--max-videos", type=int, default=80, help="Maximum videos per channel")
    parser.add_argument("--per-video", type=int, default=80)
    parser.add_argument("--channel", action="append", help="Channel ID; repeat to override defaults")
    args = parser.parse_args()
    if min(args.target, args.max_videos, args.per_video) < 1:
        parser.error("Target and limits must be positive")
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Output folder is not empty; choose a new folder")
    key = youtube_key()
    if not key:
        parser.error("Set YOUTUBE_API_KEY in the project .env file")
    batches = [read_rows(args.previous / f"{name}.json") for name in NAMES]
    previous = [row for batch in batches for row in batch]
    sizes = list(map(len, batches))
    seen = exclusion_hashes(previous)
    lists = [channel_videos(channel, key, args.max_videos) for channel in (args.channel or CHANNELS.values())]
    videos = [video for group in zip_longest(*lists) for video in group if video]
    rows, errors = collect(videos, key, args.target, args.per_video, seen)
    summary = write_supplement(rows, args.output, sizes, errors)
    print(json.dumps({k: summary[k] for k in ("total", "batch_sizes", "combined_sizes")}, indent=2))
    print(f"Target reached: {len(rows) >= args.target}; failed videos: {len(errors)}")


if __name__ == "__main__":
    main()
