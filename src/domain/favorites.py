"""FavoritesRepository — persists saved dhikr/dua items via a JSON file."""
from __future__ import annotations
import hashlib
import os

from domain._storage import JsonStore, data_dir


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

    def toggle(self, text: str, source: str, label: str,
               kind: str | None = None, ref_id: str | None = None) -> bool:
        """Add if absent, remove if present. Returns True when now a favourite.

        `kind`/`ref_id` (e.g. kind="awrad", ref_id="wird_sabt") let the
        favorites screen reopen the original reader instead of a synthetic
        tap-counter; omit for content types without a dedicated reader.
        """
        k, s = self.key_for(text), self._s()
        if s.exists(k):
            s.delete(k)
            return False
        s.put(k, text=text, source=source, label=label, kind=kind, ref_id=ref_id)
        return True

    def remove(self, key: str):
        s = self._s()
        if s.exists(key):
            s.delete(key)

    def all(self) -> list[dict]:
        s = self._s()
        return [dict(s.get(k), key=k) for k in s.keys()]

    def clear_all(self):
        s = self._s()
        for k in list(s.keys()):
            s.delete(k)
