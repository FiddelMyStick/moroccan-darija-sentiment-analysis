"""Package the local application and trained models for container validation."""

import argparse
import hashlib
import re
import zipfile

from .baseline import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="Package the portable image build")
    parser.add_argument("--version", default="0.3.0", help="Release version, for example 0.3.0")
    args = parser.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        parser.error("Version must contain three numeric components")
    output = ROOT / (f"release/darija-release-{args.version}.zip" if args.release else "release/darija-local-validation.zip")
    if args.release and output.exists():
        parser.error(f"Release already exists: {output.name}. Choose a new version.")
    files = {ROOT / name: name for name in (".dockerignore", "requirements.txt", "reports/dataset_manifest.json")}
    if args.release:
        files.update({ROOT / "Dockerfile.release": "Dockerfile.release", ROOT / "compose.release.yaml": "compose.yaml",
                      ROOT / "RELEASE.md": "RELEASE.md"})
        for path in (ROOT / "artifacts/experiments/marbert_finetuned").rglob("*"):
            if path.is_file():
                files[path] = path.relative_to(ROOT).as_posix()
        if not (ROOT / "artifacts/experiments/marbert_finetuned/model/model.safetensors").is_file():
            raise FileNotFoundError("Fine-tuned checkpoint is missing")
    else:
        files.update({ROOT / "Dockerfile": "Dockerfile", ROOT / "compose.yaml": "compose.yaml"})
    for folder in ("darija_sentiment", "dashboard", "artifacts/models", "artifacts/encoders"):
        for path in (ROOT / folder).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                files[path] = path.relative_to(ROOT).as_posix()
    if not (ROOT / "artifacts/encoders/marbertv2/model.safetensors").exists():
        raise FileNotFoundError("Saved MARBERT encoder is missing")
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for path, name in files.items():
            if args.release and name in ("compose.yaml", "RELEASE.md"):
                template_version = "0.2.0" if name == "compose.yaml" else "0.3.0"
                content = path.read_text(encoding="utf-8").replace(template_version, args.version)
                archive.writestr(name, content)
            else:
                archive.write(path, name)
        archive.writestr(".env", "YOUTUBE_API_KEY=\n")
        archive.writestr("VALIDATION.md", "# Local container validation\n\n"
                         "Run `docker compose up --build -d`, then `docker compose ps`.\n"
                         "Read logs with `docker compose logs --tail=40 api dashboard`.\n"
                         "Text predictions work without a YouTube key.\n")
    if args.release:
        with output.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        output.with_suffix(".zip.sha256").write_text(f"{digest}  {output.name}\n", encoding="ascii")
    print(f"Created {output} ({output.stat().st_size / 1024**2:.1f} MiB)")

if __name__ == "__main__":
    main()
