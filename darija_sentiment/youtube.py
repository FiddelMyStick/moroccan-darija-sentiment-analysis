"""Fetch top-level YouTube comments into local JSON."""

import argparse
import http.client
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import urlopen

from .config import youtube_key

VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")


def parse_video_id(value):
    value = value.strip()
    if VIDEO_ID.fullmatch(value):
        return value
    parsed = urlparse(value if "://" in value else "https://" + value)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Expected a YouTube URL or video ID")
    host = (parsed.hostname or "").lower()
    parts = parsed.path.strip("/").split("/")
    candidate = None
    if host == "youtu.be" and len(parts) == 1:
        candidate = parts[0]
    elif host in ("youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"):
        if parsed.path.rstrip("/") == "/watch":
            candidate = parse_qs(parsed.query).get("v", [None])[0]
        elif len(parts) == 2 and parts[0] in ("shorts", "embed", "live"):
            candidate = parts[1]
    if not candidate or not VIDEO_ID.fullmatch(candidate):
        raise ValueError("Expected a YouTube URL or video ID")
    return candidate


def fetch_comments(video_id, fetch_page, limit=None):
    if limit is not None and limit < 1:
        raise ValueError("Limit must be positive")
    comments, tokens = [], set()
    token = None
    while True:
        size = min(100, limit - len(comments)) if limit else 100
        page = fetch_page(video_id, token, size)
        for item in page.get("items", []):
            top = item.get("snippet", {}).get("topLevelComment", {})
            snippet = top.get("snippet", {})
            if "textDisplay" not in snippet:
                continue
            comments.append({"video_id": video_id, "comment_id": top.get("id"),
                             "comment": snippet["textDisplay"],
                             "author": snippet.get("authorDisplayName"),
                             "published_at": snippet.get("publishedAt")})
            if limit and len(comments) >= limit:
                return comments
        token = page.get("nextPageToken")
        if not token:
            return comments
        if token in tokens:
            raise RuntimeError("YouTube returned a repeated page token")
        tokens.add(token)


def youtube_request(resource, params, api_key):
    url = "https://www.googleapis.com/youtube/v3/" + resource + "?" + urlencode({**params, "key": api_key})
    for attempt in range(3):
        try:
            with urlopen(url, timeout=30) as response:
                return json.load(response)
        except HTTPError as exc:
            if (exc.code == 429 or exc.code >= 500) and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            reason = ""
            try:
                payload = json.loads(exc.read().decode("utf-8"))
                candidate = payload.get("error", {}).get("errors", [{}])[0].get("reason", "")
                if re.fullmatch(r"[A-Za-z0-9_]+", candidate):
                    reason = f" ({candidate})"
            except (ValueError, IndexError, AttributeError, TypeError):
                pass
            raise RuntimeError(f"YouTube API returned HTTP {exc.code}{reason}") from None
        except (URLError, TimeoutError, OSError, http.client.HTTPException, ValueError) as exc:
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            if isinstance(exc, (ValueError, UnicodeError)):
                detail = "response was not valid JSON"
            elif isinstance(exc, (TimeoutError,)) or isinstance(getattr(exc, "reason", None), TimeoutError):
                detail = "connection timed out"
            else:
                detail = "network connection failed"
            raise RuntimeError(f"YouTube API {detail} after 3 attempts ({resource})") from None


def youtube_page(api_key, video_id, token, size):
    params = {"part": "snippet", "videoId": video_id, "maxResults": size, "textFormat": "plainText"}
    if token:
        params["pageToken"] = token
    return youtube_request("commentThreads", params, api_key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    video_id = parse_video_id(args.video)
    key = youtube_key()
    if not key:
        parser.error("Set YOUTUBE_API_KEY in the project .env file before fetching")
    comments = fetch_comments(video_id, lambda v, t, s: youtube_page(key, v, t, s), args.limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(comments, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(comments)} top-level comments to {args.output}")


if __name__ == "__main__":
    main()
