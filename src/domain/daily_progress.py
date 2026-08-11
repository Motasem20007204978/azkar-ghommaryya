"""Persists tap-progress for the azkar-menu DhikrSessions (أذكار الصباح/
المساء and the 5 مُعقّبات) across app restarts within the same day.

Progress is only meaningful for "today" — a session opened again tomorrow
should start fresh rather than resume yesterday's counts, so each saved
record carries the date it was written and is only restored if that date
is still today.
"""
from __future__ import annotations
import os
from datetime import date

from domain._storage import JsonStore, data_dir
from domain.dhikr import DhikrSession

_store = JsonStore(os.path.join(data_dir(), "daily_progress.json"))


def restore(key: str, session: DhikrSession) -> None:
    if not _store.exists(key):
        return
    record = _store.get(key)
    if record.get("date") != date.today().isoformat():
        return
    done = record.get("done", [])
    if len(done) != len(session.items):
        return
    for item, d in zip(session.items, done):
        item["done"] = min(d, item["count"])
    session.idx = min(max(record.get("idx", 0), 0), len(session.items) - 1)


def save(key: str, session: DhikrSession) -> None:
    _store.put(
        key,
        date=date.today().isoformat(),
        done=[i["done"] for i in session.items],
        idx=session.idx,
    )
