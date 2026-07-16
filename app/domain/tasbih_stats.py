"""TasbihStatsRepository — persists daily tap totals via Kivy JsonStore."""
from __future__ import annotations
from datetime import date
from kivy.app import App
from kivy.storage.jsonstore import JsonStore


class TasbihStatsRepository:
    """Tracks today's total taps and the best day's total, persisted across
    restarts. Call `add_tap()` on every counter increment; it folds the
    previous day's total into best_day_total automatically on rollover."""

    def __init__(self):
        self._store: JsonStore | None = None

    def _s(self) -> JsonStore:
        if self._store is None:
            path = App.get_running_app().user_data_dir
            self._store = JsonStore(f"{path}/tasbih_stats.json")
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
        """Record n taps for today. Returns (today_total, best_day_total)."""
        data = self._load()
        data["today_total"] += n
        data["best_day_total"] = max(data["best_day_total"], data["today_total"])
        self._s().put("stats", **data)
        return data["today_total"], data["best_day_total"]
