"""Prepare balanced annotation batches from Moroccan YouTube comments."""

import argparse
import hashlib
import json
import random
import re
from collections import Counter, defaultdict, deque
from pathlib import Path

from darija_sentiment.baseline import ROOT, normalize, read_rows
from darija_sentiment.config import youtube_key
from darija_sentiment.youtube import fetch_comments, youtube_page, youtube_request


def arabic_candidate(text):
    """Script heuristic only. Human reviewers decide whether text is Darija."""
    arabic = len(re.findall(r"[\u0621-\u064a]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return arabic >= 3 and arabic >= latin


def fingerprint(text):
    return hashlib.sha256(normalize(text).casefold().encode("utf-8")).hexdigest()


def api_resource(resource, params, key):
    return youtube_request(resource, params, key)


def channel_videos(channel_id, key, max_videos):
    info = api_resource("channels", {"part": "contentDetails", "id": channel_id}, key)
    items = info.get("items", [])
    if not items:
        raise ValueError(f"Channel not found: {channel_id}")
    playlist = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    videos, token = [], None
    while len(videos) < max_videos:
        params = {"part": "contentDetails", "playlistId": playlist,
                  "maxResults": min(50, max_videos - len(videos))}
        if token:
            params["pageToken"] = token
        page = api_resource("playlistItems", params, key)
        videos.extend(item["contentDetails"]["videoId"] for item in page.get("items", [])
                      if "videoId" in item.get("contentDetails", {}))
        token = page.get("nextPageToken")
        if not token:
            break
    return videos[:max_videos]


def legacy_candidates():
    raw = read_rows(ROOT / "legacy/data/badr_jsn/youtube_comments.comments.json")
    labeled = read_rows(ROOT / "data/annotations/legacy_youtube_train.json")
    labeled += read_rows(ROOT / "data/annotations/legacy_youtube_test.json")
    used_pairs = {(r.get("video_id"), r.get("author")) for r in labeled}
    return [dict(r, source="legacy_unlabeled") for r in raw
            if (r.get("video_id"), r.get("author")) not in used_pairs]


def collect_candidates(rows, target):
    labeled = read_rows(ROOT / "data/annotations/legacy_youtube_train.json")
    labeled += read_rows(ROOT / "data/annotations/legacy_youtube_test.json")
    seen = {fingerprint(r["comment"]) for r in labeled if isinstance(r.get("comment"), str)}
    groups = defaultdict(list)
    for row in rows:
        text = row.get("comment")
        if not isinstance(text, str) or not arabic_candidate(text):
            continue
        digest = fingerprint(text)
        if digest in seen:
            continue
        seen.add(digest)
        groups[row.get("video_id") or "unknown"].append({
            "id": row.get("comment_id") or digest, "video_id": row.get("video_id"),
            "comment": text, "normalized_comment": normalize(text),
            "source": row.get("source", "youtube"), "label": None, "notes": ""})
    rng = random.Random(42)
    queues = []
    for video in sorted(groups):
        rng.shuffle(groups[video])
        queues.append(deque(groups[video]))
    rng.shuffle(queues)
    selected = []
    while queues and len(selected) < target:
        remaining = []
        for queue in queues:
            if len(selected) == target:
                break
            selected.append(queue.popleft())
            if queue:
                remaining.append(queue)
        queues = remaining
    return selected


def write_batches(rows, output):
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Output folder is not empty. Choose a new folder to preserve annotations.")
    output.mkdir(parents=True, exist_ok=True)
    (output / "all_comments.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    for index in range(4):
        batch = rows[index::4]
        (output / f"annotator_{index + 1}.json").write_text(
            json.dumps(batch, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {"total": len(rows), "batch_sizes": [len(rows[i::4]) for i in range(4)],
               "videos": dict(Counter(row["video_id"] for row in rows))}
    (output / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def read_seed(folder):
    batches = [read_rows(Path(folder) / f"annotator_{i}.json") for i in range(1, 5)]
    rows = [batches[i][j] for j in range(max(map(len, batches), default=0))
            for i in range(4) if j < len(batches[i])]
    if len({fingerprint(row["comment"]) for row in rows}) != len(rows):
        raise ValueError("Seed batches contain duplicate comments")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--target", type=int, default=2300)
    parser.add_argument("--channel", action="append", default=[])
    parser.add_argument("--max-videos", type=int, default=80)
    parser.add_argument("--per-video", type=int, default=250)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--seed-folder", type=Path, help="Preserve existing annotator batches and labels")
    args = parser.parse_args()
    if min(args.target, args.max_videos, args.per_video) < 1:
        parser.error("Target and limits must be positive")
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Output folder is not empty; choose a new folder")
    rows = legacy_candidates()
    if not args.offline:
        key = youtube_key()
        if not key:
            parser.error("Set YOUTUBE_API_KEY in the project .env file, or use --offline")
        channels = args.channel or ["UCvyivffb2WwNKonKiLwVAEQ"]
        videos = []
        for channel in channels:
            videos.extend(channel_videos(channel, key, args.max_videos))
        known = read_rows(ROOT / "legacy/data/badr_jsn/youtube_comments.comments.json")
        known += read_rows(ROOT / "json_split/yt_comments_all_labeled.json")
        known += read_rows(ROOT / "json_split/yt_comments_labeled_testing.json")
        known_hashes = {fingerprint(r["comment"]) for r in known if isinstance(r.get("comment"), str)}
        known_pairs = {(r.get("video_id"), r.get("author")) for r in known}
        for video in dict.fromkeys(videos):
            try:
                fetched = fetch_comments(video, lambda v, t, s: youtube_page(key, v, t, s), args.per_video)
            except RuntimeError as exc:
                print(f"Video {video} skipped: {exc}")
                continue
            rows.extend(r for r in fetched if isinstance(r.get("comment"), str)
                        and fingerprint(r["comment"]) not in known_hashes
                        and (r.get("video_id"), r.get("author")) not in known_pairs)
            if len(collect_candidates(rows, args.target)) >= args.target:
                break
    selected = collect_candidates(rows, args.target)
    if args.seed_folder:
        seed = read_seed(args.seed_folder)
        if len(seed) > args.target:
            parser.error("Seed is larger than the target")
        seed_hashes = {fingerprint(row["comment"]) for row in seed}
        selected = (seed + [row for row in selected if fingerprint(row["comment"]) not in seed_hashes])[:args.target]
    summary = write_batches(selected, args.output)
    print(json.dumps({"total": summary["total"], "batch_sizes": summary["batch_sizes"],
                      "target_reached": len(selected) >= args.target}, indent=2))


if __name__ == "__main__":
    main()
