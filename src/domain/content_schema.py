"""Validators for the content JSON files — pure functions, no I/O.

Everything remote passes through here before it is cached or shown. A file
that fails raises ValueError (the caller falls back to another copy); a single
bad or unknown entry inside an otherwise good file is skipped, so newer
content can't break an older app.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field

from data.cities import DEFAULT_CITY_ID, City, parse_cities

MENU_SCHEMA = 1
LAYOUTS = ("cards", "numbered")
ITEM_TYPES = ("counter", "text")

# Ids are joined as "section/item" and `file` becomes a URL and a path, so
# both are restricted to a safe alphabet.
_NAME = re.compile(r"[a-z0-9_]+")
_RESERVED_FILES = ("menu", "content", "cities", "update")


def is_name(value) -> bool:
    return isinstance(value, str) and _NAME.fullmatch(value) is not None


@dataclass(frozen=True)
class Section:
    id: str
    title: str          # screen header
    menu_title: str     # side list label
    icon: str           # ft.Icons member name
    file: str
    layout: str = "cards"
    header: str = ""    # one-line description above the list
    ornament: bool = False
    quick_access: bool = True
    item_icon: str = ""
    fav_title: str = ""
    items: tuple = field(default=(), compare=False)


@dataclass(frozen=True)
class Menu:
    sections: tuple[Section, ...]
    daily_wird: dict    # {day index (Sunday=0): (section_id, item_id)}


def _text(d: dict, key: str, default: str | None = None) -> str:
    value = d.get(key, default)
    if value is None:  # optional fields are often written as null
        value = default
    if not isinstance(value, str) or (default is None and not value.strip()):
        raise ValueError(f"missing or non-text {key!r}")
    return value


def parse_menu(data) -> Menu:
    if not isinstance(data, dict) or data.get("schema") != MENU_SCHEMA:
        raise ValueError("unsupported menu schema")
    sections, seen = [], set()
    for raw in data.get("sections") or []:
        try:
            sid, file = raw["id"], raw["file"]
            if not is_name(sid) or not is_name(file) or file in _RESERVED_FILES or sid in seen:
                continue
            layout = raw.get("layout")
            sections.append(Section(
                id=sid, file=file,
                title=_text(raw, "title"),
                menu_title=_text(raw, "menu_title"),
                icon=_text(raw, "icon", ""),
                layout=layout if layout in LAYOUTS else "cards",
                header=_text(raw, "header", ""),
                ornament=raw.get("ornament") is True,
                quick_access=raw.get("quick_access", True) is True,
                item_icon=_text(raw, "item_icon", ""),
                fav_title=_text(raw, "fav_title", ""),
            ))
            seen.add(sid)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    if not sections:
        raise ValueError("menu has no usable section")

    daily_wird = {}
    for day, ref in (data.get("daily_wird") or {}).items():
        parts = str(ref).split("/")
        if str(day) in "0123456" and len(str(day)) == 1 and len(parts) == 2:
            daily_wird[int(day)] = (parts[0], parts[1])
    return Menu(tuple(sections), daily_wird)


def _parse_item(raw: dict) -> dict:
    if not is_name(raw["id"]) or raw["type"] not in ITEM_TYPES:
        raise ValueError("bad id or unknown type")
    _text(raw, "title")
    for key in ("short_title", "icon", "note", "poem_title"):
        _text(raw, key, "")
    if raw["type"] == "counter":
        lines = raw["items"]
        if not lines or not all(
            isinstance(x["text"], str) and type(x["count"]) is int and x["count"] > 0
            for x in lines
        ):
            raise ValueError("bad counter lines")
    else:
        _text(raw, "body")
        for verse in raw.get("poem") or []:
            if len(verse) != 2 or not all(isinstance(h, str) for h in verse):
                raise ValueError("bad poem verse")
    return raw


def parse_items(data) -> tuple[dict, ...]:
    if not isinstance(data, list):
        raise ValueError("section data must be a list")
    items, seen = [], set()
    for raw in data:
        try:
            item = _parse_item(raw)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        if item["id"] not in seen:
            seen.add(item["id"])
            items.append(item)
    if not items:
        raise ValueError("section has no usable item")
    return tuple(items)


def parse_content(data) -> dict:
    """content.json: Home's hikam and weekday names."""
    try:
        hikam = data["hikam"]
        day_names = data["day_names"]
        ok = (hikam and all(len(h) == 2 and all(isinstance(x, str) for x in h) for h in hikam)
              and len(day_names) == 7 and all(isinstance(d, str) for d in day_names))
    except (KeyError, TypeError) as e:
        raise ValueError("bad content file") from e
    if not ok:
        raise ValueError("bad content file")
    return data


def whatsapp_number(content: dict) -> str:
    """content.json's contact number, digits only with the country code, or ""
    if it is absent or malformed (the contact button is then hidden)."""
    contact = content.get("contact")
    number = contact.get("whatsapp") if isinstance(contact, dict) else None
    return number if isinstance(number, str) and re.fullmatch(r"[0-9]{8,15}", number) else ""


def parse_city_list(data) -> list[City]:
    try:
        cities = parse_cities(data)
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError("bad cities file") from e
    if not any(c.id == DEFAULT_CITY_ID for c in cities):
        raise ValueError("default city missing")
    return cities


def parser_for(name: str):
    """Validator for the file called `name` (without .json)."""
    return {"menu": parse_menu, "content": parse_content, "cities": parse_city_list}.get(name, parse_items)
