"""A favorite is only a reference to a content item: it follows content edits,
disappears with the item, and favorites saved by 1.x are converted.
"""
import json
from types import SimpleNamespace

import flet as ft
import pytest

from domain.content import SEED_DIR, ContentRepository, cache_dir
from domain.favorites import FavoritesRepository
from presentation.views import favorites as favorites_view


def _seed(name):
    with open(f"{SEED_DIR}/{name}.json", encoding="utf-8") as f:
        return json.load(f)["data"]


def _publish(name, data, version=50):
    with open(f"{cache_dir()}/{name}.json", "w", encoding="utf-8") as f:
        json.dump({"version": version, "data": data}, f)


def _texts(control):
    if isinstance(control, ft.Text):
        yield control.value
    for child in [*(getattr(control, "controls", None) or []), getattr(control, "content", None)]:
        if isinstance(child, ft.Control):
            yield from _texts(child)


def _screen(content, repo):
    app = SimpleNamespace(content=content, favorites=repo)
    view = favorites_view.build(SimpleNamespace(update=lambda: None), app)
    return [t for c in view.controls for t in _texts(c)]


def test_only_the_reference_is_stored(user_data):
    repo = FavoritesRepository()
    assert repo.toggle("ahzab", "bahr") is True
    stored = json.loads((user_data / "favorites.json").read_text(encoding="utf-8"))
    assert stored == {"ahzab/bahr": {"kind": "ahzab", "ref_id": "bahr"}}
    assert repo.is_favorite("ahzab", "bahr")
    assert repo.toggle("ahzab", "bahr") is False and not repo.all()


def test_shows_the_current_title(user_data):
    repo = FavoritesRepository()
    repo.toggle("ahzab", "bahr")
    items = _seed("ahzab")
    next(i for i in items if i["id"] == "bahr")["title"] = "عنوان معدل"
    _publish("ahzab", items)
    assert "عنوان معدل" in _screen(ContentRepository(), repo)


@pytest.mark.parametrize("remove", ["section", "item"])
def test_gone_content_is_not_listed(user_data, remove):
    repo = FavoritesRepository()
    repo.toggle("ahzab", "bahr")
    title = ContentRepository().item("ahzab", "bahr")["title"]
    if remove == "section":
        menu = _seed("menu")
        menu["sections"] = [s for s in menu["sections"] if s["id"] != "ahzab"]
        _publish("menu", menu)
    else:
        _publish("ahzab", [i for i in _seed("ahzab") if i["id"] != "bahr"])
    shown = _screen(ContentRepository(), repo)
    assert title not in shown and "لا توجد عناصر مفضلة بعد" in shown


def _save_1x(user_data, **records):
    (user_data / "favorites.json").write_text(json.dumps(records), encoding="utf-8")


def test_1x_favorites_become_references(user_data):
    content = ContentRepository()
    hizb = content.item("ahzab", "bahr")
    sabah = content.item("azkar", "azkar_sabah")
    masaa = content.item("azkar", "azkar_masaa")
    _save_1x(
        user_data,
        # text favorite: already carries kind + ref_id
        a1={"text": hizb["body"], "source": "x", "label": "x", "kind": "ahzab", "ref_id": "bahr"},
        # whole-session favorite: matched by its lines
        b2={"items": sabah["items"], "source": "y", "label": "y", "kind": None, "ref_id": None},
        # lines edited since it was saved: matched by the quick-access title
        c3={"items": [{"text": "قديم", "count": 1}], "source": "أذكار المساء",
            "label": "أذكار المساء", "kind": None, "ref_id": None},
        # oldest shape: text only
        d4={"text": content.item("awrad", "wird_jumua")["body"], "source": "z", "label": "z"},
        # matches nothing: left alone, never shown
        e5={"text": "لا شيء", "source": "z", "label": "z"},
    )
    repo = FavoritesRepository()
    repo.migrate(content)
    repo.migrate(content)  # safe to run on every launch
    assert sorted(r["key"] for r in repo.all()) == [
        "ahzab/bahr", "awrad/wird_jumua", "azkar/azkar_masaa", "azkar/azkar_sabah"]
    assert masaa["title"] in _screen(content, repo)
    assert "e5" in json.loads((user_data / "favorites.json").read_text(encoding="utf-8"))
