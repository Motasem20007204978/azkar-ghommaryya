"""Newly synced content must not redraw a screen someone is using: it applies
on Home, either at once or when they next get there.
"""
import asyncio
import json

import httpx
import pytest

import main as app_main
from domain import content_sync
from domain.content import SEED_DIR


class _Page:
    def __init__(self):
        from types import SimpleNamespace
        self.views, self.route, self.tasks = [], "/", []
        self.window = SimpleNamespace(width=380, height=700)
        self.width, self.height = 380, 700

    def run_task(self, handler, *args):
        self.tasks.append(handler)

    def update(self):
        pass

    async def push_route(self, route):
        pass

    def go_to(self, route):
        self.route = route
        self.on_route_change(None)

    def run(self, name):
        asyncio.run(next(t for t in self.tasks if t.__name__ == name)())


@pytest.fixture
def started(user_data, monkeypatch):
    """The app loaded, sitting on `route`, with a content update about to land."""
    reloads = []
    real_reload = app_main.AppState.reload_content

    def _reload(self):
        reloads.append(1)
        real_reload(self)

    async def _updated():
        return True

    monkeypatch.setattr(app_main.AppState, "reload_content", _reload)
    monkeypatch.setattr(content_sync, "sync_all", _updated)

    def _start(route):
        page = _Page()
        app_main.main(page)
        page.run("_load_app")
        page.go_to(route)
        return page, reloads

    return _start


def test_update_waits_while_a_screen_is_in_use(started):
    page, reloads = started("/favorites")
    shown = page.views[-1]
    page.run("_sync_content")
    assert page.views[-1] is shown and not reloads

    page.go_to("/settings")
    assert not reloads
    page.go_to("/home")
    assert len(reloads) == 1
    page.go_to("/home")
    assert len(reloads) == 1  # applied once


def test_update_applies_at_once_on_home(started):
    page, reloads = started("/home")
    shown = page.views[-1]
    page.run("_sync_content")
    assert len(reloads) == 1 and page.views[-1] is not shown


def test_content_downloaded_while_reading_survives_closing_and_going_offline(user_data, monkeypatch):
    """The real sync: only the screen refresh is deferred, not the saving."""
    with open(f"{SEED_DIR}/ahzab.json", encoding="utf-8") as f:
        items = json.load(f)["data"]
    items[0]["title"] = "عنوان جديد"
    online = {"ahzab": {"version": 2, "data": items}}

    def _server(request):
        name = request.url.path.rsplit("/", 1)[-1].removesuffix(".json")
        if online is None:
            raise httpx.ConnectError("offline")
        return httpx.Response(200, json=online[name]) if name in online else httpx.Response(404)

    real = httpx.AsyncClient
    monkeypatch.setattr(content_sync.httpx, "AsyncClient",
                        lambda: real(transport=httpx.MockTransport(_server)))

    page = _Page()
    app_main.main(page)
    page.run("_load_app")
    page.go_to("/item")          # reading
    page.run("_sync_content")    # downloaded now, not yet shown

    online = None                # closed from the reading screen, then offline
    relaunched = app_main.AppState()
    assert relaunched.content.sections_by_id["ahzab"].items[0]["title"] == "عنوان جديد"
    assert asyncio.run(content_sync.sync_all()) is False
