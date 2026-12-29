"""Read the project's optional local environment file."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def youtube_key(env_file=None):
    """Prefer the project .env value, then the process environment."""
    path = Path(env_file) if env_file else ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            key, separator, value = line.strip().partition("=")
            if separator and key.strip() == "YOUTUBE_API_KEY":
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                    value = value[1:-1]
                if value:
                    return value
    return os.environ.get("YOUTUBE_API_KEY", "").strip() or None
