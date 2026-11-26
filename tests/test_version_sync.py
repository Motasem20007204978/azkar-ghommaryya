"""The version shown on Settings (core.app_info) must equal what `flet build`
bakes into the APK, which it reads from pyproject.toml. app_info.py can't read
pyproject at runtime (the packaged app has no reliable copy of it), so this
test fails the build instead if the two drift apart.
"""
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from core.app_info import APP_VERSION, APP_VERSION_CODE  # noqa: E402

PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def test_settings_version_matches_pyproject():
    assert APP_VERSION == PYPROJECT["project"]["version"]


def test_version_code_matches_build_number():
    assert APP_VERSION_CODE == PYPROJECT["tool"]["flet"]["build_number"]
