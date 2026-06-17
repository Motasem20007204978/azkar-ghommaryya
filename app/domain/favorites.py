"""FavoritesRepository — persists saved dhikr/dua items via Kivy JsonStore."""
from __future__ import annotations
import hashlib
from kivy.app import App
from kivy.storage.jsonstore import JsonStore


class FavoritesRepository:
    """Lazy-loaded JSON store; initialised on first access so App.user_data_dir
    is available (requires a running Kivy App)."""

    def __init__(self):
        self._store: JsonStore | None = None

    # ── Internal ────────────────────────────────────────────────────

    def _s(self) -> JsonStore:
        if self._store is None:
            path = App.get_running_app().user_data_dir
            self._store = JsonStore(f"{path}/favorites.json")
        return self._store

    @staticmethod
    def key_for(text: str) -> str:
        return hashlib.md5(text.encode("utf-8")).hexdigest()[:12]

    # ── Public API ──────────────────────────────────────────────────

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
