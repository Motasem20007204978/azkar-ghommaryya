"""DhikrSession — tracks tap counts for a list of dhikr items."""
from __future__ import annotations
from typing import Callable, List, Optional


class DhikrSession:
    """Stateful counter session over a list of dhikr dicts.

    Each item is a copy so the original data list stays pristine,
    allowing the session to be reset without side-effects.
    """

    def __init__(self, items: List[dict], on_change: Optional[Callable[[], None]] = None):
        self.items: List[dict] = [
            {"text": i["text"], "count": i["count"], "done": 0}
            for i in items
        ]
        self.idx: int = 0
        # Fired after tap/next/prev/reset mutate state — used by
        # domain.daily_progress to persist azkar-menu sessions across
        # restarts within the same day. None for sessions that don't
        # need persistence (favorites reader, quick-access wird, etc).
        self.on_change = on_change

    def _notify(self):
        if self.on_change:
            self.on_change()

    # ── Current item ────────────────────────────────────────────────

    @property
    def current(self) -> dict:
        return self.items[self.idx]

    @property
    def total_items(self) -> int:
        return len(self.items)

    @property
    def is_current_complete(self) -> bool:
        return self.current["done"] >= self.current["count"]

    # ── Tap ─────────────────────────────────────────────────────────

    def tap(self) -> int:
        """Increment counter for the current item. Returns new done count."""
        item = self.current
        if item["done"] < item["count"]:
            item["done"] += 1
            self._notify()
        return item["done"]

    # ── Navigation ──────────────────────────────────────────────────

    def next(self) -> bool:
        if self.idx < len(self.items) - 1:
            self.idx += 1
            self._notify()
            return True
        return False

    def prev(self) -> bool:
        if self.idx > 0:
            self.idx -= 1
            self._notify()
            return True
        return False

    def reset_current(self):
        self.current["done"] = 0
        self._notify()

    def reset_all(self):
        for item in self.items:
            item["done"] = 0
        self.idx = 0
        self._notify()

    # ── Overall progress ────────────────────────────────────────────

    @property
    def overall_fraction(self) -> float:
        total = sum(i["count"] for i in self.items)
        done  = sum(i["done"]  for i in self.items)
        return done / total if total else 0.0
