"""TasbihStatsRepository — persists daily tap totals via a JSON file.

Same public API as app/domain/tasbih_stats.py (the Kivy version), ported
off kivy.storage.JsonStore. See flet_app/domain/favorites.py for why.
"""
from __future__ import annotations
import os
from datetime import date

from flet_app.domain._storage import JsonStore, data_dir


class TasbihStatsRepository:
    def __init__(self):
        self._store: JsonStore | None = None

    def _s(self) -> JsonStore:
        if self._store is None:
            self._store = JsonStore(os.path.join(data_dir(), "tasbih_stats.json"))
        return self._store

    def _load(self) -> dict:
        s = self._s()
        if not s.exists("stats"):
            s.put("stats", day=date.today().isoformat(),
                  today_total=0, best_day_total=0)
        data = dict(s.get("stats"))
        today = date.today().isoformat()
        if data["day"] != today:
            data["best_day_total"] = max(data["best_day_total"], data["today_total"])
            data["day"] = today
            data["today_total"] = 0
            s.put("stats", **data)
        return data

    @property
    def today_total(self) -> int:
        return self._load()["today_total"]

    @property
    def best_day_total(self) -> int:
        return self._load()["best_day_total"]

    def add_tap(self, n: int = 1) -> tuple[int, int]:
        data = self._load()
        data["today_total"] += n
        data["best_day_total"] = max(data["best_day_total"], data["today_total"])
        self._s().put("stats", **data)
        return data["today_total"], data["best_day_total"]
