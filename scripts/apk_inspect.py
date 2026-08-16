"""Report total size and the largest entries inside a built APK/AAB.

Usage: uv run python scripts/apk_inspect.py <path-to-apk-or-aab> [--top N]

Pure zipfile-based (APK/AAB are both zip archives) — no Android SDK needed.
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path


def human_size(n: int) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}TB"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--top", type=int, default=30)
    args = parser.parse_args()

    if not args.archive.exists():
        print(f"error: {args.archive} not found", file=sys.stderr)
        return 1

    with zipfile.ZipFile(args.archive) as zf:
        infos = zf.infolist()
        total = sum(i.file_size for i in infos)
        total_compressed = sum(i.compress_size for i in infos)

        print(f"{args.archive.name}: {human_size(args.archive.stat().st_size)} on disk, "
              f"{human_size(total)} uncompressed across {len(infos)} entries\n")

        top = sorted(infos, key=lambda i: i.file_size, reverse=True)[: args.top]
        print(f"Top {len(top)} largest entries (uncompressed):")
        for i in top:
            print(f"  {human_size(i.file_size):>10}  {i.filename}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
