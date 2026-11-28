"""Newly synced content must not redraw a screen someone is using: it applies
on Home, either at once or when they next get there.
"""
import asyncio

import pytest

import main as app_main
from domain import content_sync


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
