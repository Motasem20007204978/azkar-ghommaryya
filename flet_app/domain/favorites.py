"""FavoritesRepository — persists saved dhikr/dua items via a JSON file.

Same public API as app/domain/favorites.py (the Kivy version), ported off
kivy.storage.JsonStore since there's no Kivy app to supply user_data_dir here.
"""
from __future__ import annotations
import hashlib
import os

from flet_app.domain._storage import JsonStore, data_dir


class FavoritesRepository:
    def __init__(self):
        self._store: JsonStore | None = None

    def _s(self) -> JsonStore:
        if self._store is None:
            self._store = JsonStore(os.path.join(data_dir(), "favorites.json"))
        return self._store

    @staticmethod
    def key_for(text: str) -> str:
        return hashlib.md5(text.encode("utf-8")).hexdigest()[:12]

    def is_favorite(self, text: str) -> bool:
        return self._s().exists(self.key_for(text))

    def toggle(self, text: str, source: str, label: str) -> bool:
        """Add if absent, remove if present. Returns True when now a favourite."""
        k, s = self.key_for(text), self._s()
        if s.exists(k):
            s.delete(k)
            return False
        s.put(k, text=text, source=source, label=label)
        return True

    def remove(self, key: str):
        s = self._s()
        if s.exists(key):
            s.delete(key)

    def all(self) -> list[dict]:
        s = self._s()
        return [dict(s.get(k), key=k) for k in s.keys()]
