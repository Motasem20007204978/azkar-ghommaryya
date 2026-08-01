"""Curated catalog of Home 'وصول سريع' destinations.

Each entry is either a plain route (`route`) or a DhikrSession attribute on
AppState (`session_attr` + `title`) that the reader screen is loaded with —
mirrors the two ways items already navigate in home.py (`go()` vs.
`_open_wird()`).
"""
import flet as ft

QUICK_ACCESS_CATALOG = [
    {"id": "azkar_sabah", "label": "أذكار\nالصباح", "icon": ft.Icons.WB_SUNNY_OUTLINED,
     "route": "/azkar/azkar_sabah"},
    {"id": "azkar_masaa", "label": "أذكار\nالمساء", "icon": ft.Icons.NIGHTLIGHT_OUTLINED,
     "route": "/azkar/azkar_masaa"},
    {"id": "post_prayer", "label": "معقبات\nالصلاة", "icon": ft.Icons.VOLUNTEER_ACTIVISM_OUTLINED,
     "route": "/azkar/post_prayer"},
    {"id": "daily_wird", "label": "الورد\nاليومي", "icon": ft.Icons.COLLECTIONS_BOOKMARK_OUTLINED,
     "session_attr": "daily_wird_session", "title": "الورد اليومي"},
    {"id": "wazifa", "label": "الوظيفة\nالشاذلية", "icon": ft.Icons.AUTO_STORIES_OUTLINED,
     "session_attr": "wazifa_session", "title": "الوظيفة الشاذلية"},
    {"id": "wird_am", "label": "الورد\nالعام", "icon": ft.Icons.BOOKMARKS_OUTLINED,
     "session_attr": "wird_am_session", "title": "الورد العام"},
    {"id": "tasbih", "label": "المسبحة", "icon": ft.Icons.CIRCLE_OUTLINED,
     "route": "/tasbih"},
    {"id": "adiya", "label": "الأدعية", "icon": ft.Icons.FRONT_HAND_OUTLINED,
     "route": "/adiya"},
    {"id": "ahzab", "label": "الأحزاب", "icon": ft.Icons.BOOKMARKS_OUTLINED,
     "route": "/ahzab"},
]

DEFAULT_QUICK_ACCESS_IDS = [
    "azkar_sabah", "azkar_masaa", "post_prayer", "daily_wird", "tasbih", "adiya",
]

QUICK_ACCESS_BY_ID = {item["id"]: item for item in QUICK_ACCESS_CATALOG}
