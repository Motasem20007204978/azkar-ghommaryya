"""Background server sync for content JSON — checks each file for a newer
"version" at most once every SYNC_INTERVAL_HOURS, and only touches the local
cache when a newer, valid version is found.

menu.json is synced first because it names the section files to fetch.

Wired from main.py: fired as a background task right after the first route
is pushed, so it never blocks app startup. Never raises — a missing network,
a bad URL, or malformed JSON all just mean "no update this time".
"""
from __future__ import annotations
import asyncio
import json
import os
from datetime import datetime, timezone

import httpx

from domain._storage import JsonStore, data_dir
from domain.content import cache_dir, load_file
from domain.content_schema import parser_for

# Content JSON is served from our own server. Must be HTTPS (Android blocks
# cleartext HTTP). The files at the bucket root keep the old 1.x format and
# must never be changed to this one: installed 1.x apps still read them.
CONTENT_BASE_URL = "https://azkar-bucket.hel1.your-objectstorage.com"
CONTENT_PREFIX = "v2"

SYNC_INTERVAL_HOURS = 24
_REQUEST_TIMEOUT = 5.0


def content_url(name: str) -> str:
    return f"{CONTENT_BASE_URL}/{CONTENT_PREFIX}/{name}.json"


def _meta() -> JsonStore:
    return JsonStore(os.path.join(data_dir(), "content_sync_meta_v2.json"))


def _due_for_check(name: str) -> bool:
    meta = _meta()
    if not meta.exists(name):
        return True
    last = datetime.fromisoformat(meta.get(name)["last_checked"])
    age_hours = (datetime.now(timezone.utc) - last).total_seconds() / 3600
    return age_hours >= SYNC_INTERVAL_HOURS


def _mark_checked(name: str) -> None:
    _meta().put(name, last_checked=datetime.now(timezone.utc).isoformat())


async def _sync_file(client: httpx.AsyncClient, name: str) -> bool:
    try:
        if not _due_for_check(name):
            return False
        resp = await client.get(content_url(name), timeout=_REQUEST_TIMEOUT)
        resp.raise_for_status()
        envelope = resp.json()
        version = int(envelope["version"])
        parser_for(name)(envelope["data"])  # never cache what we can't show

        local = load_file(name)
        if local and version <= local[0]:
            _mark_checked(name)
            return False

        path = os.path.join(cache_dir(), f"{name}.json")
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump({"version": version, "data": envelope["data"]}, f, ensure_ascii=False)
        os.replace(path + ".tmp", path)
        _mark_checked(name)
        return True
    except Exception:
        return False


async def sync_all() -> bool:
    """Returns True if anything changed, in which case the caller should
    reload its ContentRepository and rebuild."""
    async with httpx.AsyncClient() as client:
        menu_changed = await _sync_file(client, "menu")
        menu = load_file("menu")
        sections = menu[1].sections if menu else ()
        names = ["content", "cities", *(s.file for s in sections)]
        results = await asyncio.gather(*(_sync_file(client, n) for n in dict.fromkeys(names)))
    return menu_changed or any(results)
