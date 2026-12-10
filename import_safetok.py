"""Install the owner's original media locally, without publishing any video.

Usage: python import_safetok.py path/to/Safetok.rar
   or: python import_safetok.py path/to/extracted/Safetok
Only the inventoried, hash-verified files are accepted. No archive code is run.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONTENT = json.loads((BASE / "safetok-content.json").read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def install_folder(source, destination):
    source, destination = Path(source), Path(destination)
    # Validate every file before changing the destination.
    for video in CONTENT["videos"]:
        file = source / video["filename"]
        if file.is_symlink() or not file.is_file() or file.stat().st_size != video["bytes"] or digest(file) != video["sha256"]:
            raise ValueError(f"Missing or altered original video: {video['filename']}")
    destination.mkdir(parents=True, exist_ok=True)
    for video in CONTENT["videos"]:
        target = destination / video["filename"]
        if target.is_symlink():
            raise ValueError("Refusing a symbolic-link destination")
    for video in CONTENT["videos"]:
        shutil.copyfile(source / video["filename"], destination / video["filename"])
    return len(CONTENT["videos"])


def import_source(source, destination):
    source = Path(source)
    if source.is_dir():
        return install_folder(source, destination)
    if not source.is_file() or source.suffix.lower() != ".rar" or digest(source) != CONTENT["source"]["archive_sha256"]:
        raise ValueError("This is not the inventoried original Safetok.rar archive; extraction refused")
    # The exact archive is pinned first; list entries again before extracting.
    expected = {"Safetok", "Safetok/"} | {"Safetok/" + v["filename"] for v in CONTENT["videos"]} | {"Safetok/" + name for name in CONTENT["source"]["html"]}
    members = subprocess.run(["tar", "-tf", str(source.resolve())], check=True, capture_output=True, text=True).stdout.splitlines()
    if not members or any(member not in expected for member in members):
        raise ValueError("Unexpected archive entry; extraction refused")
    with tempfile.TemporaryDirectory(prefix="wiqaya-safetok-") as temporary:
        subprocess.run(["tar", "-xf", str(source.resolve()), "-C", temporary], check=True)
        return install_folder(Path(temporary) / "Safetok", destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        count = import_source(args.source, BASE / "private_media" / "safetok")
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Import failed: {error}\n")
    print(f"Installed {count} original videos for local use. private_media/ is excluded from Git.")
