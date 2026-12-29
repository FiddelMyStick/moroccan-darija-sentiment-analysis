"""Package or unpack the fine-tuned checkpoint for a best-model Docker build."""

import argparse
import hashlib
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKPOINT = ROOT / "artifacts/experiments/marbert_finetuned"
FILES = ("metrics.json", "model/config.json", "model/model.safetensors",
         "model/tokenizer.json", "model/tokenizer_config.json")


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pack(checkpoint, output):
    checkpoint, output = Path(checkpoint), Path(output)
    if output.exists():
        raise FileExistsError(output)
    if not all((checkpoint / name).is_file() for name in FILES):
        raise FileNotFoundError("Fine-tuned checkpoint is incomplete")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for name in FILES:
            archive.write(checkpoint / name, name)
    output.with_suffix(".zip.sha256").write_text(f"{digest(output)}  {output.name}\n", encoding="ascii")


def unpack(archive_path, expected_digest, destination):
    archive_path, destination = Path(archive_path), Path(destination)
    if digest(archive_path) != expected_digest.lower():
        raise ValueError("Model bundle checksum mismatch")
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        if sorted(archive.namelist()) != sorted(FILES):
            raise ValueError("Unexpected model bundle contents")
        with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
            staged = Path(temp) / "checkpoint"
            for name in FILES:
                target = staged / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(name) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)
            staged.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("pack")
    create.add_argument("--output", type=Path, required=True)
    extract = commands.add_parser("unpack")
    extract.add_argument("--archive", type=Path, required=True)
    extract.add_argument("--sha256", required=True)
    args = parser.parse_args()
    if args.command == "pack":
        pack(CHECKPOINT, args.output)
    else:
        unpack(args.archive, args.sha256, CHECKPOINT)
    print("Model bundle ready")


if __name__ == "__main__":
    main()
