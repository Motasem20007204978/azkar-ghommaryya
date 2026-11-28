"""QuickAccessRepository — persists the user's chosen Home quick-access ids.

Doesn't validate ids against the catalog itself — the catalog is built
from ContentRepository (see data.quick_access.build_catalog), which isn't
constructed yet when AppState builds this repository. Callers (home.py,
quick_access_editor.py) filter get_ids() against their own build-time
catalog instead, once content is available.
"""
from __future__ import annotations
import os

from domain._storage import JsonStore, data_dir
from data.quick_access import DEFAULT_QUICK_ACCESS_IDS, migrate_id


class QuickAccessRepository:
    def __init__(self):
        self._store: JsonStore | None = None

    def _s(self) -> JsonStore:
        if self._store is None:
            self._store = JsonStore(os.path.join(data_dir(), "quick_access.json"))
        return self._store

    def get_ids(self) -> list[str]:
        s = self._s()
        if not s.exists("selection"):
            return list(DEFAULT_QUICK_ACCESS_IDS)
        ids = s.get("selection").get("ids", [])
        return [migrate_id(i) for i in ids] or list(DEFAULT_QUICK_ACCESS_IDS)

    def set_ids(self, ids: list[str]):
        self._s().put("selection", ids=list(ids))
