"""FavoritesRepository — the user's saved content items, as references only.

A favorite is (side list section id, item id): no text or title is copied, so
it always shows the current content and isn't shown once the item is gone. The
reference itself is kept, so an item that is only temporarily unavailable
comes back.
"""
from __future__ import annotations
import os

from domain._storage import JsonStore, data_dir


class FavoritesRepository:
    def __init__(self):
        self._store: JsonStore | None = None

    def _s(self) -> JsonStore:
        if self._store is None:
            self._store = JsonStore(os.path.join(data_dir(), "favorites.json"))
        return self._store

    @staticmethod
    def _key(section_id: str, item_id: str) -> str:
        return f"{section_id}/{item_id}"

    def is_favorite(self, section_id: str, item_id: str) -> bool:
        return self._s().exists(self._key(section_id, item_id))

    def toggle(self, section_id: str, item_id: str) -> bool:
        """Add if absent, remove if present. Returns True when now a favourite."""
        key, s = self._key(section_id, item_id), self._s()
        if s.exists(key):
            s.delete(key)
            return False
        s.put(key, kind=section_id, ref_id=item_id)
        return True

    def remove(self, key: str):
        s = self._s()
        if s.exists(key):
            s.delete(key)

    def all(self) -> list[dict]:
        s = self._s()
        # Keys without "/" are 1.x records that matched no content.
        return [dict(s.get(k), key=k) for k in s.keys() if "/" in k]

    def clear_all(self):
        s = self._s()
        for k in list(s.keys()):
            s.delete(k)

    # ── 1.x records ─────────────────────────────────────────────────

    def migrate(self, content) -> None:
        """Turn 1.x records, which copied the text, into references. A record
        that matches no current item is left in the file untouched."""
        s = self._s()
        for old_key in [k for k in s.keys() if "/" not in k]:
            ref = _find(content, s.get(old_key))
            if ref:
                if not s.exists(self._key(*ref)):
                    s.put(self._key(*ref), kind=ref[0], ref_id=ref[1])
                s.delete(old_key)


def _find(content, record: dict) -> tuple[str, str] | None:
    kind, ref_id = record.get("kind"), record.get("ref_id")
    if kind and ref_id and content.item(kind, ref_id):
        return kind, ref_id

    items = [(s.id, i) for s in content.sections for i in s.items]
    lines = record.get("items")
    if lines:  # a whole tap-count session
        wanted = [(x.get("text"), x.get("count")) for x in lines]
        for section_id, item in items:
            if [(x["text"], x["count"]) for x in item.get("items") or []] == wanted:
                return section_id, item["id"]
        # The lines changed since: fall back to the title it was saved under
        # (the screen title, or the quick access label).
        label = record.get("label")
        for section_id, item in items:
            if item["type"] == "counter" and label in (
                    item["title"], item.get("short_title", "").replace("\n", " ")):
                return section_id, item["id"]
        return None

    for section_id, item in items:
        if item.get("body") and item["body"] == record.get("text"):
            return section_id, item["id"]
    return None
