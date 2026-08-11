"""ContentRepository — loads the app's Quranic/dhikr content from JSON.

Each of the 7 sections (ahzab, azkar, adiya, awrad, muaqqibat, wird, content)
is read from data_dir()/content_cache/{section}.json if a synced copy exists
there, else from the bundled assets/content/{section}.json seed shipped with
the app. See content_sync.py for how the cache gets populated.
"""
from __future__ import annotations
import json
import os

from core.theme import ASSETS_DIR
from domain._storage import data_dir

SEED_DIR = os.path.join(ASSETS_DIR, "content")
CACHE_DIR_NAME = "content_cache"

SECTIONS = ("ahzab", "azkar", "adiya", "awrad", "muaqqibat", "wird", "content")


def cache_dir() -> str:
    d = os.path.join(data_dir(), CACHE_DIR_NAME)
    os.makedirs(d, exist_ok=True)
    return d


def _load_section(name: str) -> dict:
    cached_path = os.path.join(cache_dir(), f"{name}.json")
    path = cached_path if os.path.exists(cached_path) else os.path.join(SEED_DIR, f"{name}.json")
    with open(path, "r", encoding="utf-8") as f:
        envelope = json.load(f)
    return envelope["data"]


class ContentRepository:
    """Holds the in-memory content for every section. Call reload() after
    content_sync writes newer JSON into the cache dir to pick it up."""

    def __init__(self):
        self.reload()

    def reload(self) -> None:
        ahzab = _load_section("ahzab")
        azkar = _load_section("azkar")
        adiya = _load_section("adiya")
        awrad = _load_section("awrad")
        muaqqibat = _load_section("muaqqibat")
        wird = _load_section("wird")
        content = _load_section("content")

        self.ahzab = ahzab
        self.wird_sabah = azkar["sabah"]
        self.wird_masaa = azkar["masaa"]
        self.adiya = adiya
        self.adiya_by_id = {d["id"]: d for d in adiya}
        self.awrad = awrad
        self.awrad_by_id = {a["id"]: a for a in awrad}
        self.muaqqibat_fajr = muaqqibat["fajr"]
        self.muaqqibat_dhuhr = muaqqibat["dhuhr"]
        self.muaqqibat_asr = muaqqibat["asr"]
        self.muaqqibat_maghrib = muaqqibat["maghrib"]
        self.muaqqibat_isha = muaqqibat["isha"]
        self.daily_wird = wird["daily_wird"]
        self.wazifa_shadhiliyya = wird["wazifa_shadhiliyya"]
        self.wird_am = wird["wird_am"]
        self.day_wird_map = {int(k): v for k, v in wird["day_wird_map"].items()}
        self.hikam = content["hikam"]
        self.duas = content["duas"]
        self.jummah_sections = content["jummah_sections"]
        self.day_names = content["day_names"]
