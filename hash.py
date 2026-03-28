import os
import hashlib
from pathlib import Path

ARCHIVE_ROOT = "."


def hash_file(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def process_folder(folder):
    md5_lines = []
    sha_lines = []

    folder_path = Path(folder)
    try:
        entries = sorted(folder_path.iterdir())
    except Exception as e:
        print(f"[ERROR] Could not list directory {folder}: {e}")
        return

    for entry in entries:
        name = entry.name

        if name in ("index.html", "checksums.md5", "checksums.sha256"):
            continue

        if entry.is_dir():
            continue
        if entry.is_symlink():
            print(f"[SKIP] Symlink skipped: {entry}")
            continue

        try:
            md5 = hash_file(entry, "md5")
            sha = hash_file(entry, "sha256")
        except Exception as e:
            print(f"[ERROR] Could not hash file {entry}: {e}")
            continue

        if md5 and sha:
            md5_lines.append(f"{md5}  {name}")
            sha_lines.append(f"{sha}  {name}")
        else:
            print(f"[SKIP] File skipped: {entry}")

    # Write checksum files with UTF-8 encoding
    if md5_lines:
        try:
            with open(folder_path / "checksums.md5", "w", encoding="utf-8") as f:
                f.write("\n".join(md5_lines))
            print(f"[OK] MD5 written: {folder}")
        except Exception as e:
            print(f"[ERROR] Could not write MD5 for {folder}: {e}")

    if sha_lines:
        try:
            with open(folder_path / "checksums.sha256", "w", encoding="utf-8") as f:
                f.write("\n".join(sha_lines))
            print(f"[OK] SHA256 written: {folder}")
        except Exception as e:
            print(f"[ERROR] Could not write SHA256 for {folder}: {e}")


def build():

    for root, dirs, files in os.walk(ARCHIVE_ROOT):
        process_folder(root)
        print("Checksums generated:", root)


if __name__ == "__main__":
    build()
