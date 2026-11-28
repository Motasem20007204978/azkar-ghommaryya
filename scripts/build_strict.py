"""Whitelist-only Android build: copy ONLY the files the app actually needs
into a throwaway staging dir, build from that copy, then remove it.

[tool.flet.app].exclude (pyproject.toml) is best-effort — this is the
guaranteed-clean alternative for release builds, since a staging dir that
never contained dev/test/venv files can't leak them into the APK/AAB.

Usage: uv run python scripts/build_strict.py apk|aab [extra flet-build args...]
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "build" / "_strict_stage"

# Exactly what main.py needs at runtime: entry point, build config, source,
# assets. Nothing else is copied into the staging dir.
WHITELIST = ["main.py", "pyproject.toml", "src", "assets"]


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("apk", "aab"):
        print(__doc__, file=sys.stderr)
        return 1
    target = sys.argv[1]
    extra_args = sys.argv[2:]

    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]["version"]

    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)

    for name in WHITELIST:
        src = ROOT / name
        dst = STAGE / name
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)

    out_dir = ROOT / "build" / target
    # Never leave an earlier build where the checks would find it.
    shutil.rmtree(out_dir, ignore_errors=True)
    try:
        subprocess.run(
            [
                "uv", "run", "flet", "build", target, str(STAGE),
                "--build-version", version,
                # ABI split + target archs (arm64-v8a, armeabi-v7a): see [tool.flet.android].
                "--no-rich-output",
                "-o", str(out_dir),
                *extra_args,
            ],
            cwd=ROOT,
            check=True,
        )
    finally:
        shutil.rmtree(STAGE, ignore_errors=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
