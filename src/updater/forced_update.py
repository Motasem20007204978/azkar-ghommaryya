"""Remembers that the server required an update, so the app stays blocked on
later launches even offline. Cleared once the installed version catches up or
the server stops requiring it.

No httpx import here: main.py reads this during startup.
"""
from __future__ import annotations
import os
from dataclasses import asdict

from core.app_info import APP_VERSION
from domain._storage import JsonStore, data_dir
from updater._version_checker import ReleaseMetadata, VersionChecker


def _store() -> JsonStore:
    return JsonStore(os.path.join(data_dir(), "forced_update.json"))


def save(meta: ReleaseMetadata) -> None:
    _store().put("required", **asdict(meta))


def clear() -> None:
    store = _store()
    if store.exists("required"):
        store.delete("required")


def pending() -> ReleaseMetadata | None:
    """The required release, if this install is still older than it."""
    try:
        store = _store()
        if not store.exists("required"):
            return None
        meta = ReleaseMetadata(**store.get("required"))
        if VersionChecker("").is_update_available(APP_VERSION, meta):
            return meta
        clear()
    except (OSError, TypeError, ValueError, KeyError):
        pass  # an unreadable record must never lock the user out
    return None
