"""Catalog of Home 'وصول سريع' destinations the user can pick from.

Every ahzab/awrad content item is offered individually (as-is, one entry
per item — not a curated subset), plus azkar sabah/masaa and the 5
muaqqibat (per-prayer) sessions as fixed entries since those have no
finer per-item content id to key off of (each is a `session_attr`
DhikrSession, not a set of addressable content entries). adiya is
deliberately excluded (60 items — too many/too granular for this picker).

Each entry is one of:
- a plain route (`route`)
- a DhikrSession attribute on AppState (`session_attr` + `title`) opened via
  the tap-counter reader
- a content id opened via its dedicated full-text reader:
  `ahzab_id` -> /ahzab_reader, `awrad_id` -> /awrad_reader (mirrors how
  home.py's own wird card opens today's awrad item).

The catalog depends on ContentRepository (for titles), so it's built at
screen-build time from `app.content` rather than as static module data —
see build_catalog().
"""
from __future__ import annotations
import flet as ft

# Labels/icons/session_attr names mirror azkar_menu.py's _ITEMS exactly, so
# a session opened via quick access reads identically to opening it there.
_FIXED_ENTRIES = [
    {"id": "azkar_sabah", "label": "أذكار\nالصباح", "icon": ft.Icons.WB_SUNNY_OUTLINED,
     "route": "/azkar/azkar_sabah"},
    {"id": "azkar_masaa", "label": "أذكار\nالمساء", "icon": ft.Icons.NIGHTLIGHT_OUTLINED,
     "route": "/azkar/azkar_masaa"},
    {"id": "muaqqibat_fajr", "label": "معقبات\nالصبح", "icon": ft.Icons.WB_TWILIGHT_ROUNDED,
     "session_attr": "muaqqibat_fajr_session", "title": "مُعَقِّبَاتُ صَلَاةِ الصُّبْحِ"},
    {"id": "muaqqibat_dhuhr", "label": "معقبات\nالظهر", "icon": ft.Icons.LIGHT_MODE_ROUNDED,
     "session_attr": "muaqqibat_dhuhr_session", "title": "مُعَقِّبَاتُ صَلَاةِ الظُّهْرِ"},
    {"id": "muaqqibat_asr", "label": "معقبات\nالعصر", "icon": ft.Icons.WB_CLOUDY_ROUNDED,
     "session_attr": "muaqqibat_asr_session", "title": "مُعَقِّبَاتُ صَلَاةِ العَصْرِ"},
    {"id": "muaqqibat_maghrib", "label": "معقبات\nالمغرب", "icon": ft.Icons.NIGHTS_STAY_ROUNDED,
     "session_attr": "muaqqibat_maghrib_session", "title": "مُعَقِّبَاتُ صَلَاةِ المَغْرِبِ"},
    {"id": "muaqqibat_isha", "label": "معقبات\nالعشاء", "icon": ft.Icons.BEDTIME_ROUNDED,
     "session_attr": "muaqqibat_isha_session", "title": "مُعَقِّبَاتُ صَلَاةِ الْعِشَاءِ"},
]

_AHZAB_ICON = ft.Icons.BOOKMARKS_OUTLINED
_AWRAD_ICON = ft.Icons.COLLECTIONS_BOOKMARK_OUTLINED

# Fixed ids only — safe to use as a default before any content is loaded.
DEFAULT_QUICK_ACCESS_IDS = ["azkar_sabah", "azkar_masaa"]


def build_catalog(content) -> list[dict]:
    """One entry per ahzab/awrad content item (as-is) + the fixed azkar
    pair. `content` is an AppState.content (ContentRepository)."""
    catalog = list(_FIXED_ENTRIES)
    for hizb in content.ahzab:
        catalog.append({"id": f"ahzab_{hizb['id']}", "label": hizb["title"],
                         "icon": _AHZAB_ICON, "ahzab_id": hizb["id"]})
    for item in content.awrad:
        # Bare content id (no "awrad_" prefix) — these ids were already
        # unique and used bare in the catalog before it became dynamic;
        # keeping them bare preserves any already-saved user selections.
        catalog.append({"id": item["id"], "label": item["title"],
                         "icon": _AWRAD_ICON, "awrad_id": item["id"]})
    return catalog


def catalog_by_id(catalog: list[dict]) -> dict[str, dict]:
    return {entry["id"]: entry for entry in catalog}
