"""Background gist sync for content JSON — checks each section's gist for a
newer "version" at most once every SYNC_INTERVAL_HOURS, and only touches
the local cache when a newer version is actually found.

Wired from main.py: fired as a background task right after the first route
is pushed, so it never blocks app startup. Never raises — a missing network,
a bad gist URL, or malformed JSON all just mean "no update this time".
"""
from __future__ import annotations
import asyncio
import json
import os
from datetime import datetime, timezone

import httpx

from domain._storage import JsonStore, data_dir
from domain.content import SECTIONS, cache_dir

# Fill in after creating each gist: raw URL with no commit SHA, e.g.
# "https://gist.githubusercontent.com/<user>/<gist_id>/raw/ahzab.json"
# (the SHA-less /raw/ URL always serves the gist's latest revision).
GIST_URLS: dict[str, str] = {
    "ahzab": "https://gist.githubusercontent.com/Motasem20007204978/3f14fa2b55a18a79e97aa8bb1926e824/raw",
    "azkar": "https://gist.githubusercontent.com/Motasem20007204978/2bffca3b6a969db82511f5b4a6c06b61/raw",
    "adiya": "https://gist.githubusercontent.com/Motasem20007204978/acbbc232cbd9359a2a06e020bbc2f880/raw",
    "awrad": "https://gist.githubusercontent.com/Motasem20007204978/368211fb995d65034bee80c0f3e67442/raw",
    "muaqqibat": "https://gist.githubusercontent.com/Motasem20007204978/ab354646bb96af575b7dbf479a0d5ced/raw",
    "wird": "https://gist.githubusercontent.com/Motasem20007204978/ff28a709d7a3dc43f480f9702b9e547f/raw",
    "content": "https://gist.githubusercontent.com/Motasem20007204978/26295774b472a8a07fa3343771b1b96b/raw",
}

SYNC_INTERVAL_HOURS = 24
_REQUEST_TIMEOUT = 5.0

_meta = JsonStore(os.path.join(data_dir(), "content_sync_meta.json"))


def _local_version(section: str) -> int:
    return _meta.get(section)["version"] if _meta.exists(section) else 0


def _last_checked(section: str) -> datetime | None:
    if not _meta.exists(section):
        return None
    raw = _meta.get(section).get("last_checked")
    return datetime.fromisoformat(raw) if raw else None


def _due_for_check(section: str) -> bool:
    last = _last_checked(section)
    if last is None:
        return True
    age_hours = (datetime.now(timezone.utc) - last).total_seconds() / 3600
    return age_hours >= SYNC_INTERVAL_HOURS


def _mark_checked(section: str, version: int) -> None:
    _meta.put(section, version=version, last_checked=datetime.now(timezone.utc).isoformat())


async def _sync_section(client: httpx.AsyncClient, section: str) -> bool:
    if not _due_for_check(section):
        return False

    url = GIST_URLS.get(section)
    if not url:
        return False

    try:
        resp = await client.get(url, timeout=_REQUEST_TIMEOUT)
        resp.raise_for_status()
        envelope = resp.json()
        remote_version = int(envelope["version"])
        remote_data = envelope["data"]
    except Exception:
        return False

    local_version = _local_version(section)
    if remote_version <= local_version:
        _mark_checked(section, local_version)
        return False

    path = os.path.join(cache_dir(), f"{section}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"version": remote_version, "data": remote_data}, f, ensure_ascii=False)
    _mark_checked(section, remote_version)
    return True


async def sync_all(app) -> bool:
    """Check every section's gist (throttled) and update the cache for any
    that have a newer version. Returns True if anything changed, in which
    case the caller should reload its ContentRepository and rebuild."""
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(*(_sync_section(client, section) for section in SECTIONS))
    return any(results)
