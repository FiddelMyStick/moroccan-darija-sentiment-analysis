"""Validate the layout and checksum of a portable release archive."""

import argparse
import hashlib
import zipfile
from pathlib import Path

REQUIRED = (
    "Dockerfile.release", "compose.yaml", "dashboard/app.py", "darija_sentiment/api.py",
    "darija_sentiment/presentation.py", "artifacts/encoders/marbertv2/model.safetensors",
    "artifacts/experiments/marbert_finetuned/model/model.safetensors",
)


def check_release(path, version):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    expected = path.with_suffix(".zip.sha256").read_text(encoding="ascii").split()[0]
    if digest != expected:
        raise ValueError("Release checksum mismatch")
    with zipfile.ZipFile(path) as archive:
        missing = set(REQUIRED) - set(archive.namelist())
        if missing:
            raise ValueError(f"Missing release files: {sorted(missing)}")
        if b"ENV PYTHONPATH=/app" not in archive.read("Dockerfile.release"):
            raise ValueError("Dashboard import path missing")
        if f"darija-sentiment:{version}".encode() not in archive.read("compose.yaml"):
            raise ValueError("Unexpected image version")
        if archive.read(".env").strip() != b"YOUTUBE_API_KEY=":
            raise ValueError("Expected an empty environment template")
        if archive.testzip() is not None:
            raise ValueError("Invalid archive member")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    check_release(args.archive, args.version)
    print(f"Release {args.version} passed archive checks")


if __name__ == "__main__":
    main()
