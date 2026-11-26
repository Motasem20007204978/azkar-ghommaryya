"""The update dialog shows the "delete the app first" note only when the
installed version is 1.0.0 (its signing certificate differs from later ones).
"""
import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import flet as ft  # noqa: E402

from updater._version_checker import ReleaseMetadata  # noqa: E402
from updater.update_controller import REINSTALL_NOTE, UpdateController  # noqa: E402

META = ReleaseMetadata(2003, "1.1.0", "https://example.com", False, "notes")


def _dialog_texts(local_version: str) -> list[str]:
    shown = []
    page = SimpleNamespace(show_dialog=shown.append, update=lambda: None)
    asyncio.run(UpdateController(page)._show_update_dialog(local_version, META))
    column = shown[0].content.content
    return [c.value for c in column.controls if isinstance(c, ft.Text)]


def test_note_is_shown_to_1_0_0():
    assert REINSTALL_NOTE in _dialog_texts("1.0.0")


@pytest.mark.parametrize("version", ["1.0.1", "1.1.0"])
def test_note_is_hidden_from_other_versions(version):
    assert REINSTALL_NOTE not in _dialog_texts(version)
