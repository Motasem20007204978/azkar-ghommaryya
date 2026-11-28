"""A damaged data file (e.g. the app killed mid-save) must never stop the app
from starting, and a save must never leave a half-written file behind.
"""
import json
import os

import pytest

import main as app_main
from domain._storage import JsonStore


@pytest.mark.parametrize("content", ['{"a": {"ki', "[1, 2]", "", "\xff\xfe"])
def test_damaged_file_reads_as_empty_and_is_kept_aside(tmp_path, content):
    path = tmp_path / "x.json"
    path.write_bytes(content.encode("latin-1"))
    store = JsonStore(str(path))
    assert store.keys() == []
    assert (tmp_path / "x.json.corrupt").read_bytes() == content.encode("latin-1")
    store.put("k", v=1)
    assert JsonStore(str(path)).get("k") == {"v": 1}


def test_failed_save_leaves_the_previous_file_intact(tmp_path, monkeypatch):
    path = tmp_path / "x.json"
    store = JsonStore(str(path))
    store.put("k", v=1)

    def _die(*args):
        raise OSError("killed")

    monkeypatch.setattr(os, "replace", _die)
    with pytest.raises(OSError):
        store.put("k", v=2)
    assert json.loads(path.read_text(encoding="utf-8")) == {"k": {"v": 1}}


@pytest.mark.parametrize("content", ['{"a": {"ki', '{"abc": "not a record"}'])
def test_app_starts_with_damaged_favorites(user_data, content):
    (user_data / "favorites.json").write_text(content, encoding="utf-8")
    app = app_main.AppState()
    assert app.favorites.all() == []
