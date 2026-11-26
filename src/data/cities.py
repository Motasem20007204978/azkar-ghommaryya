"""City model + validation for prayer-times locations.

The list itself lives in assets/content/cities.json (bundled seed) and can be
replaced by a newer synced copy (see domain.content / content_sync). Each city
carries its own IANA timezone and adhanpy calculation-method name, so a GPS fix
can snap to the nearest city with no network or timezone-lookup library.
"""
from __future__ import annotations
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from adhanpy.calculation.CalculationMethod import CalculationMethod

DEFAULT_CITY_ID = "gaza"
_PRAYER_KEYS = ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")


@dataclass(frozen=True)
class City:
    id: str
    name: str       # Arabic display name
    lat: float
    lng: float
    tz: str         # IANA zone
    method: str     # adhanpy CalculationMethod member name
    adjustments: tuple[tuple[str, int], ...] = ()  # per-prayer minute offsets
    country: str = ""   # Arabic country name (display + search)
    en: str = ""        # English city + country names (search only)


def _parse_city(raw: dict) -> City:
    """Raises on any invalid field; callers skip that entry."""
    method = str(raw["method"])
    CalculationMethod[method]
    tz = str(raw["tz"])
    ZoneInfo(tz)
    lat, lng = float(raw["lat"]), float(raw["lng"])
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        raise ValueError("coordinates out of range")
    adj = raw.get("adjustments") or {}
    adjustments = tuple((k, int(adj[k])) for k in _PRAYER_KEYS if k in adj)
    name = str(raw["name"]).strip()
    if not name:
        raise ValueError("empty name")
    return City(str(raw["id"]), name, lat, lng, tz, method, adjustments,
                str(raw.get("country") or ""), str(raw.get("en") or ""))


def parse_cities(data) -> list[City]:
    """Valid cities from a raw JSON list; malformed entries are skipped so one
    bad remote row can never break prayer times."""
    cities: list[City] = []
    seen: set[str] = set()
    for raw in data if isinstance(data, list) else []:
        try:
            city = _parse_city(raw)
        except Exception:
            continue
        if city.id not in seen:
            seen.add(city.id)
            cities.append(city)
    return cities
