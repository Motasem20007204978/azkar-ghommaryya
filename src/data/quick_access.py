"""Curated catalog of Home 'وصول سريع' destinations.

Each entry is one of:
- a plain route (`route`)
- a DhikrSession attribute on AppState (`session_attr` + `title`) opened via
  the tap-counter reader
- an awrad content id (`awrad_id`) opened via the full-text prose reader
  (mirrors how home.py's own wird card opens today's awrad item).
"""
import flet as ft

QUICK_ACCESS_CATALOG = [
    {"id": "azkar_sabah", "label": "أذكار\nالصباح", "icon": ft.Icons.WB_SUNNY_OUTLINED,
     "route": "/azkar/azkar_sabah"},
    {"id": "azkar_masaa", "label": "أذكار\nالمساء", "icon": ft.Icons.NIGHTLIGHT_OUTLINED,
     "route": "/azkar/azkar_masaa"},
    {"id": "wird_sabt", "label": "وِرْدُ\nالسَّبْت", "icon": ft.Icons.COLLECTIONS_BOOKMARK_OUTLINED,
     "awrad_id": "wird_sabt"},
    {"id": "wird_ithnayn", "label": "وِرْدُ\nالِاثْنَيْن", "icon": ft.Icons.BOOKMARKS_OUTLINED,
     "awrad_id": "wird_ithnayn"},
    {"id": "wird_khamis", "label": "وِرْدُ\nالخَمِيس", "icon": ft.Icons.AUTO_STORIES_OUTLINED,
     "awrad_id": "wird_khamis"},
    {"id": "wird_jumua", "label": "وِرْدُ\nالجُمُعَة", "icon": ft.Icons.MOSQUE_OUTLINED,
     "awrad_id": "wird_jumua"},
    {"id": "wird_wazifa_shadhiliyya", "label": "الوِرْدُ\nاليَوْمِيّ", "icon": ft.Icons.SCHEDULE_OUTLINED,
     "awrad_id": "wird_wazifa_shadhiliyya"},
    {"id": "tasbih", "label": "المسبحة", "icon": ft.Icons.CIRCLE_OUTLINED,
     "route": "/tasbih"},
    {"id": "adiya", "label": "الأدعية", "icon": ft.Icons.FRONT_HAND_OUTLINED,
     "route": "/adiya"},
    {"id": "ahzab", "label": "الأحزاب", "icon": ft.Icons.BOOKMARKS_OUTLINED,
     "route": "/ahzab"},
]

DEFAULT_QUICK_ACCESS_IDS = [
    "azkar_sabah", "azkar_masaa", "tasbih", "adiya",
]

QUICK_ACCESS_BY_ID = {item["id"]: item for item in QUICK_ACCESS_CATALOG}
