"""Minimal JSON-file key/value store — Flet-native replacement for Kivy's
JsonStore, used by favorites.py and tasbih_stats.py so those repositories
don't need a running Kivy app to resolve a data directory.
"""
from __future__ import annotations
import json
import os


def data_dir() -> str:
    """Persistent per-user data directory.

    Flet sets FLET_APP_STORAGE_DATA when the app is packaged for desktop/
    mobile; fall back to a dotfolder under the user's home directory for
    plain `python main.py` runs during development.
    """
    d = os.environ.get("FLET_APP_STORAGE_DATA") or os.path.join(
        os.path.expanduser("~"), ".azkar_app"
    )
    os.makedirs(d, exist_ok=True)
    return d


class JsonStore:
    """Tiny subset of kivy.storage.jsonstore.JsonStore's API."""

    def __init__(self, filename: str):
        self._path = filename
        self._data: dict = {}
        if os.path.exists(self._path):
            self._load()

    def _load(self):
        """A damaged file must not stop the app: set it aside (so nothing is
        destroyed) and start empty."""
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Every record is written by put(), so each value is a dict.
            if not isinstance(data, dict) or not all(isinstance(v, dict) for v in data.values()):
                raise ValueError("not a record store")
            self._data = data
        except ValueError:  # includes bad JSON and bad UTF-8
            os.replace(self._path, self._path + ".corrupt")

    def _flush(self):
        # Write beside, then swap: being killed mid-save keeps the old file.
        tmp = self._path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False)
        os.replace(tmp, self._path)

    def exists(self, key: str) -> bool:
        return key in self._data

    def get(self, key: str) -> dict:
        return self._data[key]

    def put(self, key: str, **kwargs):
        self._data[key] = kwargs
        self._flush()

    def delete(self, key: str):
        del self._data[key]
        self._flush()

    def keys(self):
        return list(self._data.keys())
