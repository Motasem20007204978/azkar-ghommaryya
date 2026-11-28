"""Assert no dev/test/venv/log/db files leaked into a built APK/AAB.

Recurses into nested zip archives (Flet packs the Python app, and
site-packages, as zip blobs inside the outer APK/AAB zip — this walks
every level rather than assuming a fixed nesting depth or filename).

Usage: uv run python scripts/apk_verify.py <path-to-apk-or-aab>
Also fails if the archive is unsigned or signed with the "Android Debug"
certificate: users install new versions over old ones, so a release must carry
the release key (FLET_ANDROID_SIGNING_KEY_STORE and friends, read by `flet build`).

Exit code 1 if any banned pattern is found, a required marker is missing, or
the signing certificate is missing/debug.
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import struct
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

# Python's own stdlib ships venv activation templates under scripts/.
ALLOWED = ["*/stdlib.zip/venv/scripts/*"]

# Runtime deps this app actually needs — build fails loudly if any is absent,
# which would mean packaging silently dropped something required.
REQUIRED_MARKERS = [
    "*adhanpy*",
    "*httpx*",
    "*app.zip/main.py*",  # main.pyc when [tool.flet.android.compile] is on
]


# Subject of the auto-generated debug keystore ("CN=Android Debug, O=Android, C=US").
# Certificates are DER, which stores these names as plain ASCII, so a byte search is enough.
DEBUG_CERT_MARKER = b"Android Debug"
SIG_BLOCK_MAGIC = b"APK Sig Block 42"
V1_CERT_RE = re.compile(r"^META-INF/[^/]+\.(RSA|DSA|EC)$", re.IGNORECASE)


def signing_certificates(path: Path) -> list[bytes]:
    """Raw bytes that hold the signer certificate(s): v1 META-INF blocks and the
    v2/v3 APK Signing Block. Empty list means the archive is unsigned."""
    blobs: list[bytes] = []
    with zipfile.ZipFile(path) as zf:
        for name in zf.namelist():
            if V1_CERT_RE.match(name):
                blobs.append(zf.read(name))
    with path.open("rb") as fh:
        fh.seek(0, 2)
        size = fh.tell()
        tail = min(size, 1024 * 1024)  # the block sits right before the central directory
        fh.seek(size - tail)
        data = fh.read(tail)
        # The signing block is before the central directory; locate it from the
        # end-of-central-directory record (offset of the central directory).
        eocd = data.rfind(b"PK")
        if eocd != -1:
            cd_offset = struct.unpack_from("<I", data, eocd + 16)[0]
            if cd_offset >= 24:
                fh.seek(cd_offset - 24)
                footer = fh.read(24)
                if footer[8:] == SIG_BLOCK_MAGIC:
                    block_size = struct.unpack("<Q", footer[:8])[0]
                    fh.seek(cd_offset - block_size - 8)
                    blobs.append(fh.read(block_size + 8))
    return blobs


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
        if any(fnmatch.fnmatch(entry_path, pattern) for pattern in ALLOWED):
            continue
        for pattern in BANNED:
            if fnmatch.fnmatch(entry_path, pattern) or fnmatch.fnmatch(
                "/" + entry_path.split("/", 1)[-1], pattern
            ):
                violations.append(f"{entry_path}  (matched {pattern})")

    missing = [
        marker for marker in REQUIRED_MARKERS
        if not any(fnmatch.fnmatch(p, marker) for p in seen_paths)
    ]

    signing_errors: list[str] = []
    certs = signing_certificates(args.archive)
    if not certs:
        signing_errors.append("not signed (no META-INF certificate and no APK Signing Block)")
    elif any(DEBUG_CERT_MARKER in blob for blob in certs):
        signing_errors.append(
            'signed with the "Android Debug" certificate; set FLET_ANDROID_SIGNING_KEY_STORE, '
            "FLET_ANDROID_SIGNING_KEY_STORE_PASSWORD (and the key alias/password) and rebuild"
        )

    if violations:
        print(f"FAIL: {len(violations)} banned file(s) found in {args.archive.name}:")
        for v in violations:
            print(f"  {v}")

    if missing:
        print(f"FAIL: required marker(s) not found in {args.archive.name}: {missing}")

    for err in signing_errors:
        print(f"FAIL: {args.archive.name} is {err}")

    if violations or missing or signing_errors:
        return 1

    print(f"OK: {args.archive.name} — no banned files, all required markers present, "
          f"release-signed ({len(seen_paths)} entries scanned).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
