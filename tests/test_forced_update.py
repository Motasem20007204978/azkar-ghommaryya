"""A required update must not be skippable: every route shows the blocking
screen, system back never reveals the app, and it holds offline.
"""
import asyncio
from types import SimpleNamespace

import flet as ft
import pytest

import main as app_main
from updater import forced_update
from updater._version_checker import ReleaseMetadata
from updater.update_controller import UpdateController

NEWER = ReleaseMetadata(9999, "9.0.0", "https://example.com", True, "notes")


def _check(fetched):
    """Run one update check; `fetched` is the server's answer or an error."""
    shown, changes = [], []
    controller = UpdateController(SimpleNamespace(show_dialog=shown.append, update=lambda: None),
                                  on_required_change=lambda: changes.append(1))

    async def _fetch():
        if isinstance(fetched, Exception):
            raise fetched
        return fetched

    controller._checker.fetch_metadata = _fetch
    asyncio.run(controller.check_and_prompt())
    return shown, changes


def test_required_update_blocks_without_a_dismissable_dialog(user_data):
    shown, changes = _check(NEWER)
    assert not shown and changes
    assert forced_update.pending() == NEWER


def test_stays_required_when_offline(user_data):
    _check(NEWER)
    _check(OSError("offline"))
    assert forced_update.pending() == NEWER


def test_server_can_withdraw_the_requirement(user_data):
    _check(NEWER)
    shown, changes = _check(ReleaseMetadata(9999, "9.0.0", "https://example.com", False, ""))
    assert forced_update.pending() is None
    assert changes and len(shown) == 1  # now just an optional prompt


def test_cleared_once_the_installed_version_catches_up(user_data):
    forced_update.save(ReleaseMetadata(1, "1.0.0", "https://example.com", True, ""))
    assert forced_update.pending() is None


class _Page:
    """Just enough of ft.Page to drive main()'s routing."""

    def __init__(self):
        self.views, self.route = [], "/"
        self.window = SimpleNamespace(width=0, height=0)

    def run_task(self, handler, *args):
        pass  # no event loop: loading, sync and the update check stay idle

    def update(self):
        pass

    async def push_route(self, route):
        pass

    def go_to(self, route):
        self.route = route
        self.on_route_change(None)


def _texts(control):
    if isinstance(control, ft.Text):
        yield control.value
    for child in [*(getattr(control, "controls", None) or []), getattr(control, "content", None)]:
        if isinstance(child, ft.Control):
            yield from _texts(child)


def _shows_block(view):
    return any("يلزم تحديث التطبيق" == t for c in view.controls for t in _texts(c))


def _press_back(view):
    answers = []

    async def _confirm(value):
        answers.append(value)

    event = SimpleNamespace(control=SimpleNamespace(confirm_pop=_confirm))
    asyncio.run(view.on_confirm_pop(event))
    return answers


@pytest.mark.parametrize("route", ["/home", "/settings", "/section", "/favorites"])
def test_every_route_is_blocked_and_back_only_closes_the_app(user_data, route):
    forced_update.save(NEWER)
    page = _Page()
    app_main.main(page)
    page.go_to(route)

    view = page.views[-1]
    assert len(page.views) == 1 and _shows_block(view)
    assert view.can_pop is False
    pushed = []

    async def _push(target):
        pushed.append(target)

    page.push_route = _push
    assert _press_back(view) == [True]  # leave the app...
    assert not pushed                   # ...never navigate behind the block


def _restart():
    """A new launch: nothing from the last server answer is left in memory."""
    forced_update._live = None


def _view_buttons(view):
    def _walk(c):
        if isinstance(c, ft.TextButton):
            yield c.content.value
        for child in [*(getattr(c, "controls", None) or []), getattr(c, "content", None)]:
            if isinstance(child, ft.Control):
                yield from _walk(child)
    return [label for c in view.controls for label in _walk(c)]


def _blocked_view():
    page = _Page()
    app_main.main(page)
    page.go_to("/home")
    return page.views[-1]


def test_only_the_requirement_is_stored_not_the_link(user_data):
    _check(NEWER)
    stored = (user_data / "forced_update.json").read_text(encoding="utf-8")
    assert "9.0.0" in stored
    assert NEWER.drive_url not in stored and NEWER.release_notes not in stored


def test_offline_restart_stays_blocked_and_offers_retry_instead_of_a_link(user_data):
    _check(NEWER)
    _restart()
    _check(OSError("offline"))
    assert forced_update.pending().drive_url == ""
    view = _blocked_view()
    assert _shows_block(view)
    assert _view_buttons(view) == ["إعادة المحاولة"]


def test_a_corrected_link_reaches_blocked_users(user_data):
    _check(NEWER)
    _restart()
    _check(ReleaseMetadata(9999, "9.0.0", "https://example.com/fixed", True, "notes"))
    assert forced_update.pending().drive_url == "https://example.com/fixed"
    assert _view_buttons(_blocked_view()) == ["تحديث"]


def _retry_button(view):
    def _walk(c):
        if isinstance(c, ft.TextButton):
            yield c
        for child in [*(getattr(c, "controls", None) or []), getattr(c, "content", None)]:
            if isinstance(child, ft.Control):
                yield from _walk(child)
    return next(b for c in view.controls for b in _walk(c))


def test_retry_says_when_the_server_is_still_unreachable(user_data):
    from presentation.views import update_required

    async def _still_offline():
        pass

    page = SimpleNamespace(route="/home", views=[], update=lambda: None)
    meta = ReleaseMetadata(9999, "9.0.0", "", True, "")
    view = update_required.build(page, meta, on_retry=_still_offline)
    page.views.append(view)
    asyncio.run(_retry_button(view).on_click(None))
    assert any("تعذّر" in (t or "") for c in view.controls for t in _texts(c))


@pytest.mark.parametrize("help_url,shown", [
    ("https://example.com/help", True), ("", False), ("javascript:alert(1)", False)])
def test_blocked_screen_has_install_steps_and_an_optional_help_link(user_data, help_url, shown):
    _check(ReleaseMetadata(9999, "9.0.0", "https://example.com", True, "", help_url))
    view = _blocked_view()
    assert any("خطوات التثبيت" in (t or "") for c in view.controls for t in _texts(c))
    assert ("تواصل معنا" in _view_buttons(view)) is shown


def test_install_steps_also_show_offline(user_data):
    forced_update.save(NEWER)
    _restart()
    view = _blocked_view()
    assert any("خطوات التثبيت" in (t or "") for c in view.controls for t in _texts(c))
