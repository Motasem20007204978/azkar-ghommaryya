"""The side list and quick access come from content files: a section added by a
content update must appear without a new app, and a bad download must never
hide the bundled content.
"""
import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest

from data.quick_access import build_catalog, migrate_id
from domain import content_sync
from domain.content import SEED_DIR, ContentRepository, cache_dir
from domain.quick_access import QuickAccessRepository


def _seed(name):
    with open(f"{SEED_DIR}/{name}.json", encoding="utf-8") as f:
        return json.load(f)


def _cache(name, version, data):
    with open(f"{cache_dir()}/{name}.json", "w", encoding="utf-8") as f:
        json.dump({"version": version, "data": data}, f)


def _menu_with_new_section():
    menu = _seed("menu")["data"]
    menu["sections"].append({"id": "salawat", "title": "الصلوات", "menu_title": "الصلوات",
                             "icon": "STAR_OUTLINED", "file": "salawat", "layout": "numbered",
                             "quick_access": True})
    return menu


NEW_ITEMS = [{"id": "one", "type": "text", "title": "صلاة", "body": "نص"}]


def test_seed_loads_every_section(user_data):
    content = ContentRepository()
    assert [s.id for s in content.sections] == ["azkar", "awrad", "adiya", "ahzab"]
    assert [len(s.items) for s in content.sections] == [7, 5, 60, 9]
    assert all(content.daily_wird(day) for day in range(7))


def test_new_section_appears_in_content_and_quick_access(user_data):
    _cache("menu", 2, _menu_with_new_section())
    _cache("salawat", 1, NEW_ITEMS)
    content = ContentRepository()
    assert content.sections[-1].menu_title == "الصلوات"
    assert "salawat/one" in [e["id"] for e in build_catalog(content)]


def test_section_without_its_file_is_not_listed(user_data):
    _cache("menu", 2, _menu_with_new_section())
    assert "salawat" not in ContentRepository().sections_by_id


@pytest.mark.parametrize("data", [None, [], {"schema": 99, "sections": []}, {"schema": 1, "sections": []}])
def test_bad_cached_menu_falls_back_to_seed(user_data, data):
    _cache("menu", 50, data)
    assert len(ContentRepository().sections) == 4


def test_bad_cached_section_falls_back_to_seed(user_data):
    _cache("ahzab", 50, [{"id": "x", "type": "text"}])  # no title or body
    assert len(ContentRepository().sections_by_id["ahzab"].items) == 9


def test_unknown_item_type_is_skipped(user_data):
    _cache("ahzab", 50, [{"id": "a", "type": "video", "title": "v"}, *NEW_ITEMS])
    assert [i["id"] for i in ContentRepository().sections_by_id["ahzab"].items] == ["one"]


def test_file_names_cannot_escape_the_cache(user_data):
    menu = _menu_with_new_section()
    menu["sections"][-1]["file"] = "../../evil"
    _cache("menu", 2, menu)
    assert "salawat" not in ContentRepository().sections_by_id


def test_newer_seed_beats_older_cache(user_data):
    _cache("ahzab", 0, NEW_ITEMS)
    assert len(ContentRepository().sections_by_id["ahzab"].items) == 9


def test_adiya_stays_out_of_quick_access(user_data):
    assert not [e for e in build_catalog(ContentRepository()) if e["section_id"] == "adiya"]


@pytest.mark.parametrize("old,new", [
    ("azkar_sabah", "azkar/azkar_sabah"),
    ("muaqqibat_fajr", "azkar/muaqqibat_fajr"),
    ("ahzab_bahr", "ahzab/bahr"),
    ("wird_jumua", "awrad/wird_jumua"),
    ("awrad/wird_jumua", "awrad/wird_jumua"),
])
def test_saved_quick_access_ids_are_migrated(user_data, old, new):
    assert migrate_id(old) == new
    repo = QuickAccessRepository()
    repo.set_ids([old])
    assert repo.get_ids() == [new]
    assert new in [e["id"] for e in build_catalog(ContentRepository())]


def test_sync_fetches_a_new_section_listed_by_the_new_menu(user_data, monkeypatch):
    served = {"menu": {"version": 2, "data": _menu_with_new_section()},
              "salawat": {"version": 1, "data": NEW_ITEMS},
              "ahzab": {"version": 9, "data": "broken"}}
    requested = []

    def _handler(request):
        assert request.url.path.startswith("/v2/")  # never the 1.x root files
        name = request.url.path.removeprefix("/v2/").removesuffix(".json")
        requested.append(name)
        return httpx.Response(200, json=served[name]) if name in served else httpx.Response(404)

    real = httpx.AsyncClient
    monkeypatch.setattr(content_sync.httpx, "AsyncClient",
                        lambda: real(transport=httpx.MockTransport(_handler)))

    assert asyncio.run(content_sync.sync_all()) is True
    assert requested[0] == "menu" and "salawat" in requested
    content = ContentRepository()
    assert "salawat" in content.sections_by_id
    assert len(content.sections_by_id["ahzab"].items) == 9  # broken file not cached
