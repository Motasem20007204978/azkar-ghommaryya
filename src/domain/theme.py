"""ThemeRepository — persists the user's chosen theme id."""
from __future__ import annotations
import os

from domain._storage import JsonStore, data_dir
from core.theme import DEFAULT_THEME_ID, THEMES


class ThemeRepository:
    def __init__(self):
        self._store: JsonStore | None = None

    def _s(self) -> JsonStore:
        if self._store is None:
            self._store = JsonStore(os.path.join(data_dir(), "theme.json"))
        return self._store

    def get_active_id(self) -> str:
        s = self._s()
        if not s.exists("active"):
            return DEFAULT_THEME_ID
        theme_id = s.get("active").get("id")
        return theme_id if theme_id in THEMES else DEFAULT_THEME_ID

    def set_active_id(self, theme_id: str) -> None:
        self._s().put("active", id=theme_id)
