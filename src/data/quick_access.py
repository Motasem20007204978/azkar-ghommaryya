"""Catalog of Home 'وصول سريع' destinations the user can pick from.

Every item of every side list section marked `quick_access` in menu.json, so
sections added by a content update show up without a new app. Ids are
"section/item".
"""
from __future__ import annotations

DEFAULT_QUICK_ACCESS_IDS = ["azkar/azkar_sabah", "azkar/azkar_masaa"]


def migrate_id(old: str) -> str:
    """Translate an id saved by 1.x ("azkar_sabah", "ahzab_<id>", or a bare
    awrad id) to "section/item". Current ids pass through."""
    if "/" in old:
        return old
    if old.startswith(("azkar_", "muaqqibat_")):
        return f"azkar/{old}"
    if old.startswith("ahzab_"):
        return f"ahzab/{old.removeprefix('ahzab_')}"
    return f"awrad/{old}"


def build_catalog(content) -> list[dict]:
    """`content` is an AppState.content (ContentRepository). `icon` is an
    ft.Icons member name."""
    return [
        {
            "id": f"{section.id}/{item['id']}",
            "label": item.get("short_title") or item["title"],
            "icon": item.get("icon") or section.item_icon or section.icon,
            "section_id": section.id,
            "item_id": item["id"],
        }
        for section in content.sections if section.quick_access
        for item in section.items
    ]


def catalog_by_id(catalog: list[dict]) -> dict[str, dict]:
    return {entry["id"]: entry for entry in catalog}
