"""Background server sync for content JSON — checks each section's file for a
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

# Content JSON is served from our own server, one file per section:
# "{CONTENT_BASE_URL}/ahzab.json", "{CONTENT_BASE_URL}/azkar.json", ...
# Must be HTTPS (Android blocks cleartext HTTP).
CONTENT_BASE_URL = "https://azkar-bucket.hel1.your-objectstorage.com"

CONTENT_URLS: dict[str, str] = {
    section: f"{CONTENT_BASE_URL}/{section}.json"
    for section in ("ahzab", "azkar", "adiya", "awrad", "muaqqibat", "wird", "content", "cities")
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

    url = CONTENT_URLS.get(section)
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
    """Check every section's file (throttled) and update the cache for any
    that have a newer version. Returns True if anything changed, in which
    case the caller should reload its ContentRepository and rebuild."""
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(*(_sync_section(client, section) for section in SECTIONS))
    return any(results)
