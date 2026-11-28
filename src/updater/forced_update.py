"""Remembers that the server required an update, so the app stays blocked on
later launches even offline. Cleared once the installed version catches up or
the server stops requiring it.

Only the required version is stored. The download link and notes are used from
the latest server answer and never saved, so a corrected link always reaches
blocked users.

No httpx import here: main.py reads this during startup.
"""
from __future__ import annotations
import os

from core.app_info import APP_VERSION
from domain._storage import JsonStore, data_dir
from updater._version_checker import ReleaseMetadata, VersionChecker

# The server's answer from this launch, if there was one.
_live: ReleaseMetadata | None = None


def _store() -> JsonStore:
    return JsonStore(os.path.join(data_dir(), "forced_update.json"))


def save(meta: ReleaseMetadata) -> None:
    global _live
    _live = meta
    _store().put("required", latest_version_code=meta.latest_version_code,
                 latest_version_name=meta.latest_version_name)


def clear() -> None:
    global _live
    _live = None
    store = _store()
    if store.exists("required"):
        store.delete("required")


def pending() -> ReleaseMetadata | None:
    """The required release, if this install is still older than it. Its
    `drive_url` is empty until the server has answered in this launch."""
    try:
        store = _store()
        if not store.exists("required"):
            return None
        record = store.get("required")
        meta = ReleaseMetadata(int(record["latest_version_code"]),
                               str(record["latest_version_name"]), "", True, "")
        if not VersionChecker("").is_update_available(APP_VERSION, meta):
            clear()
            return None
        if _live and _live.latest_version_code == meta.latest_version_code:
            return _live
        return meta
    except (OSError, TypeError, ValueError, KeyError):
        return None  # an unreadable record must never lock the user out
