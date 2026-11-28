"""ContentRepository — loads the side list and its content from JSON.

menu.json lists the sections and names one file per section; content.json and
cities.json hold the rest. Each file exists as a bundled seed
(assets/content/v2/) and possibly a synced copy (data_dir()/content_cache_v2/,
see content_sync.py). The valid copy with the higher "version" wins, so a bad
download never hides the seed and an app update never loses to a stale cache.
"""
from __future__ import annotations
import json
import os
from dataclasses import replace

from core.theme import ASSETS_DIR
from domain._storage import data_dir
from domain.content_schema import Section, parser_for, whatsapp_number

SEED_DIR = os.path.join(ASSETS_DIR, "content", "v2")
CACHE_DIR_NAME = "content_cache_v2"


def cache_dir() -> str:
    d = os.path.join(data_dir(), CACHE_DIR_NAME)
    os.makedirs(d, exist_ok=True)
    return d


def _read(path: str, parse):
    """(version, parsed data) or None if the file is missing or invalid."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            envelope = json.load(f)
        return int(envelope["version"]), parse(envelope["data"])
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        return None


def load_file(name: str):
    """Newest valid copy of `name` as (version, data), else None. On equal
    versions the synced copy wins."""
    parse = parser_for(name)
    best = None
    for directory in (cache_dir(), SEED_DIR):
        found = _read(os.path.join(directory, f"{name}.json"), parse)
        if found and (best is None or found[0] > best[0]):
            best = found
    return best


def _require(name: str):
    found = load_file(name)
    if found is None:
        raise RuntimeError(f"bundled {name}.json is missing or invalid")
    return found[1]


class ContentRepository:
    """Holds the in-memory content. Call reload() after content_sync writes
    newer JSON into the cache dir to pick it up."""

    def __init__(self):
        self.reload()

    def reload(self) -> None:
        self.cities = _require("cities")
        self.cities_by_id = {c.id: c for c in self.cities}
        extra = _require("content")
        self.hikam = extra["hikam"]
        self.day_names = extra["day_names"]
        self.whatsapp = whatsapp_number(extra)

        menu = _require("menu")
        sections = []
        for section in menu.sections:
            found = load_file(section.file)
            # A section whose file hasn't arrived yet is simply not listed.
            if found:
                sections.append(replace(section, items=found[1]))
        self.sections: list[Section] = sections
        self.sections_by_id = {s.id: s for s in sections}
        self._items = {(s.id, i["id"]): i for s in sections for i in s.items}
        self._daily_wird = menu.daily_wird

    def item(self, section_id: str, item_id: str) -> dict | None:
        return self._items.get((section_id, item_id))

    def daily_wird(self, day_idx: int) -> tuple[str, dict] | None:
        """(section_id, item) for the weekday (Sunday=0), or None."""
        ref = self._daily_wird.get(day_idx)
        item = self.item(*ref) if ref else None
        return (ref[0], item) if item else None
