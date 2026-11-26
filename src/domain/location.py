"""LocationRepository — the user's chosen prayer-times location.

Either a bundled city picked manually, or a GPS fix snapped to the nearest
bundled city (which supplies the timezone and calculation method offline).
Defaults to Gaza.
"""
from __future__ import annotations
import math
import os
from dataclasses import dataclass

from data.cities import DEFAULT_CITY_ID, City
from domain._storage import JsonStore, data_dir


@dataclass(frozen=True)
class Location:
    city: City          # supplies timezone + calculation method
    lat: float
    lng: float
    label: str          # shown in the UI
    gps: bool = False


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def nearest_city(cities: list[City], lat: float, lng: float) -> City:
    return min(cities, key=lambda c: _haversine_km(lat, lng, c.lat, c.lng))


class LocationRepository:
    def __init__(self, content):
        self._content = content  # .cities / .cities_by_id (reloaded on sync)
        self._store: JsonStore | None = None

    def _s(self) -> JsonStore:
        if self._store is None:
            self._store = JsonStore(os.path.join(data_dir(), "location.json"))
        return self._store

    @staticmethod
    def _city_location(city: City) -> Location:
        return Location(city, city.lat, city.lng, city.name)

    def get(self) -> Location:
        s = self._s()
        default = self._city_location(self._content.cities_by_id[DEFAULT_CITY_ID])
        if not s.exists("current"):
            return default
        d = s.get("current")
        city = self._content.cities_by_id.get(d.get("city_id", ""))
        if city is None:
            return default
        if d.get("mode") == "gps":
            try:
                return Location(city, float(d["lat"]), float(d["lng"]),
                                f"موقعي (قرب {city.name})", gps=True)
            except (KeyError, TypeError, ValueError):
                return default
        return self._city_location(city)

    def set_city(self, city_id: str) -> None:
        if city_id in self._content.cities_by_id:
            self._s().put("current", mode="city", city_id=city_id)

    def set_gps(self, lat: float, lng: float) -> Location:
        city = nearest_city(self._content.cities, lat, lng)
        self._s().put("current", mode="gps", city_id=city.id, lat=lat, lng=lng)
        return self.get()
