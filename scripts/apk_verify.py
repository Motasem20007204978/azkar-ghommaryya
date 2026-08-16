"""Assert no dev/test/venv/log/db files leaked into a built APK/AAB.

Recurses into nested zip archives (Flet packs the Python app, and
site-packages, as zip blobs inside the outer APK/AAB zip — this walks
every level rather than assuming a fixed nesting depth or filename).

Usage: uv run python scripts/apk_verify.py <path-to-apk-or-aab>
Exit code 1 if any banned pattern is found, or a required marker is missing.
"""
from __future__ import annotations

import argparse
import fnmatch
import sys
import zipfile
from pathlib import Path

# Patterns that must never appear anywhere in the packaged app.
BANNED = [
    "*.venv/*", "*/.venv/*",
    "*.git/*", "*/.git/*",
    "*/tests/*", "*/test_*.py",
    "*.pyi",
    "*/__pycache__/*",
    "*.sqlite", "*.sqlite-shm", "*.sqlite-wal", "*.db",
    "*.log", "*.bak",
    "*/.mypy_cache/*", "*/.ruff_cache/*", "*/.pytest_cache/*",
    "*/scripts/*", "*/tools/*", "*/docs/*",
    "*.env", "*/.env",
    "config.json",  # local dev config, not app content
]

# Runtime deps this app actually needs — build fails loudly if any is absent,
# which would mean packaging silently dropped something required.
REQUIRED_MARKERS = [
    "*adhanpy*",
    "*httpx*",
    "*main.py",
]


def iter_entries(data: bytes, path: str):
    """Yield (path, entry_bytes) for every file in this zip, recursing into
    any entry that is itself a zip (PK magic), however deep it's nested."""
    import io

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            entry_bytes = zf.read(info.filename)
            entry_path = f"{path}/{info.filename}"
            yield entry_path, entry_bytes
            if entry_bytes[:2] == b"PK":
                try:
                    yield from iter_entries(entry_bytes, entry_path)
                except zipfile.BadZipFile:
                    pass


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()

    if not args.archive.exists():
        print(f"error: {args.archive} not found", file=sys.stderr)
        return 1

    violations: list[str] = []
    seen_paths: list[str] = []

    for entry_path, entry_bytes in iter_entries(args.archive.read_bytes(), args.archive.name):
        seen_paths.append(entry_path)
        for pattern in BANNED:
            if fnmatch.fnmatch(entry_path, pattern) or fnmatch.fnmatch(
                "/" + entry_path.split("/", 1)[-1], pattern
            ):
                violations.append(f"{entry_path}  (matched {pattern})")

    missing = [
        marker for marker in REQUIRED_MARKERS
        if not any(fnmatch.fnmatch(p, marker) for p in seen_paths)
    ]

    if violations:
        print(f"FAIL: {len(violations)} banned file(s) found in {args.archive.name}:")
        for v in violations:
            print(f"  {v}")

    if missing:
        print(f"FAIL: required marker(s) not found in {args.archive.name}: {missing}")

    if violations or missing:
        return 1

    print(f"OK: {args.archive.name} — no banned files, all required markers present "
          f"({len(seen_paths)} entries scanned).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
