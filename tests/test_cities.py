"""Offline checks for the bundled cities seed and the remote-data validator."""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from data.cities import DEFAULT_CITY_ID, parse_cities  # noqa: E402
from domain.city_search import search  # noqa: E402
from domain.location import Location, nearest_city  # noqa: E402
from domain.prayer import _calculate_prayers  # noqa: E402

SEED = json.loads((ROOT / "assets" / "content" / "v2" / "cities.json").read_text(encoding="utf-8"))["data"]


def test_seed_fully_valid_and_has_default():
    cities = parse_cities(SEED)
    assert len(cities) == len(SEED)
    assert any(c.id == DEFAULT_CITY_ID for c in cities)


def test_every_city_calculates():
    for c in parse_cities(SEED):
        assert len(_calculate_prayers(date(2026, 11, 26), Location(c, c.lat, c.lng, c.name))) == 6


def test_bad_entries_skipped_not_fatal():
    good = dict(SEED[0])
    bad = [
        {**good, "id": "b1", "method": "NOPE"},
        {**good, "id": "b2", "tz": "Mars/Base"},
        {**good, "id": "b3", "lat": 123},
        {**good, "id": "b4", "name": " "},
        {"id": "b5"},
        "junk",
    ]
    assert [c.id for c in parse_cities([good, *bad, good])] == [good["id"]]
    assert parse_cities({"not": "a list"}) == []


def test_gaza_keeps_awqaf_offsets_others_none():
    by_id = {c.id: c for c in parse_cities(SEED)}
    assert dict(by_id["gaza"].adjustments) == {"sunrise": 1, "dhuhr": -1, "maghrib": 2, "isha": -1}
    assert by_id["cairo"].adjustments == ()


def test_nearest_city():
    cities = parse_cities(SEED)
    assert nearest_city(cities, 51.4, -0.2).id == "london"
    assert nearest_city(cities, 30.1, 31.4).id == "cairo"


def test_fuzzy_search_arabic_variants_and_country():
    cities = parse_cities(SEED)
    names = lambda q: [c.name for c in search(cities, q)]
    assert names("غزه") == ["غزة"]
    assert names("القاهره") == ["القاهرة"]
    assert names("رياظ") == ["الرياض"]
    assert "القدس" in names("فلسطين") and len(names("فلسطين")) == 7
    assert names("cairo") == ["القاهرة"]
    assert names("xyz") == []
    assert len(search(cities, "")) == len(cities)
