"""زاد الذاكر — Flet entry point.

Run from the project root:
    uv run python main.py
"""
from __future__ import annotations
import asyncio
import os
import sys

_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

import flet as ft

from domain.dhikr import DhikrSession
from domain.location import LocationRepository
from domain.prayer import PrayerSchedule
from domain.content import ContentRepository
from domain import daily_progress

from domain.favorites import FavoritesRepository
from domain.tasbih_stats import TasbihStatsRepository
from domain.quick_access import QuickAccessRepository
from domain.theme import ThemeRepository
from core import theme as theme_module
from core.app_info import APP_NAME
from core.theme import ASSETS_DIR

# Every other view/route (and domain.content_sync, which pulls in httpx) is
# imported lazily below, only once its route/task actually runs — splash is
# the one screen guaranteed to run on every launch, so it's the only view
# imported eagerly.
from presentation.controls import nav
from presentation.views import splash


def _view(name: str):
    """Lazy-import a presentation.views module by route name, so a route
    the user never visits never pays for importing it (or its content)."""
    import importlib
    return importlib.import_module(f"presentation.views.{name}")


class AppState:
    """Holds the domain services every screen needs."""

    def __init__(self):
        self.favorites = FavoritesRepository()
        self.tasbih_stats = TasbihStatsRepository()
        self.quick_access = QuickAccessRepository()
        self.theme_repo = ThemeRepository()
        self.content = ContentRepository()
        self.location = LocationRepository(self.content)
        self.prayer_schedule = PrayerSchedule(self.content, self.location)
        self._build_sessions()
        # Set by a screen just before navigating to "/reader":
        # (DhikrSession, title, back_route).
        self.pending_reader = None
        # Set by ahzab.py just before navigating to "/ahzab_reader": the
        # selected hizb dict from content.ahzab.
        self.pending_hizb = None
        # Set by adiya.py just before navigating to "/adiya_reader": the
        # selected dua dict from content.adiya.
        self.pending_dua = None
        # Set by awrad_menu.py just before navigating to "/awrad_reader":
        # the selected entry dict from content.awrad.
        self.pending_awrad = None
        # Set to a real callback in main(); lets a screen (e.g. Settings,
        # after switching themes) force the current route to rebuild.
        self.rebuild = lambda: None

    def _build_sessions(self):
        c = self.content
        self.daily_wird_session = DhikrSession(c.daily_wird)
        self.wazifa_session = DhikrSession(c.wazifa_shadhiliyya)
        self.wird_am_session = DhikrSession(c.wird_am)
        self.azkar_sabah_session = self._daily_session("azkar_sabah_session", c.wird_sabah)
        self.azkar_masaa_session = self._daily_session("azkar_masaa_session", c.wird_masaa)
        self.muaqqibat_fajr_session = self._daily_session("muaqqibat_fajr_session", c.muaqqibat_fajr)
        self.muaqqibat_dhuhr_session = self._daily_session("muaqqibat_dhuhr_session", c.muaqqibat_dhuhr)
        self.muaqqibat_asr_session = self._daily_session("muaqqibat_asr_session", c.muaqqibat_asr)
        self.muaqqibat_maghrib_session = self._daily_session("muaqqibat_maghrib_session", c.muaqqibat_maghrib)
        self.muaqqibat_isha_session = self._daily_session("muaqqibat_isha_session", c.muaqqibat_isha)

    @staticmethod
    def _daily_session(key: str, items) -> DhikrSession:
        """Build an azkar-menu session whose tap progress survives app
        restarts on the same day, and resets automatically the next day."""
        session = DhikrSession(items, on_change=lambda: daily_progress.save(key, session))
        daily_progress.restore(key, session)
        return session

    def reload_content(self):
        """Re-read content JSON (bundled seed + any synced cache) and rebuild
        every DhikrSession from it. Called after content_sync finds updates."""
        self.content.reload()
        self.prayer_schedule.invalidate()  # city data (offsets/method) may have changed
        self._build_sessions()


# Routes ported so far. "/splash" isn't here: it's built in main() because it
# needs the "app loaded" event rather than the (not yet built) AppState. Anything else falls back to a "not yet ported"
# placeholder so navigation never dead-ends during the incremental port.
_BUILDERS = {
    "/home": lambda page, app: _view("home").build(page, app),
    "/tasbih": lambda page, app: _view("tasbih").build(page, app),
    "/favorites": lambda page, app: _view("favorites").build(page, app),
    "/settings": lambda page, app: _view("settings").build(page, app),
    "/reader": lambda page, app: _view("dhikr_reader").build(page, app),
    "/quick_access_editor": lambda page, app: _view("quick_access_editor").build(page, app),
    "/ahzab": lambda page, app: _view("ahzab").build(page, app),
    "/ahzab_reader": lambda page, app: _view("ahzab_reader").build(page, app),
    "/adiya": lambda page, app: _view("adiya").build(page, app),
    "/adiya_reader": lambda page, app: _view("adiya_reader").build(page, app),
    "/azkar_menu": lambda page, app: _view("azkar_menu").build(page, app),
    "/azkar/azkar_sabah": lambda page, app: _open_azkar(page, app, "azkar_sabah_session", "أذكار الصباح"),
    "/azkar/azkar_masaa": lambda page, app: _open_azkar(page, app, "azkar_masaa_session", "أذكار المساء"),
    "/awrad_menu": lambda page, app: _view("awrad_menu").build(page, app),
    "/awrad_reader": lambda page, app: _view("awrad_reader").build(page, app),
}


def _open_azkar(page: ft.Page, app, session_attr: str, title: str) -> ft.View:
    """Quick-access entry points (Home's 'وصول سريع') that jump straight into
    the tap-counted reader — sets pending_reader then delegates, same as
    home.py's session_attr quick-access cards do explicitly before go()."""
    app.pending_reader = (getattr(app, session_attr), title, "/home")
    return _view("dhikr_reader").build(page, app)


def _with_safe_area(view: ft.View) -> ft.View:
    """Android draws edge-to-edge, so the status bar overlaps the header and
    the system nav buttons overlap the bottom nav bar. Keep content inside the
    system insets; the exposed strips take the theme's surface colour so they
    read as an extension of the header / nav bar."""
    content = ft.Column(
        view.controls, spacing=view.spacing or 0, expand=True,
        alignment=view.vertical_alignment or ft.MainAxisAlignment.START,
    )
    inner = ft.Container(content=content, bgcolor=view.bgcolor, expand=True)
    view.controls = [ft.SafeArea(content=inner, expand=True)]
    view.bgcolor = theme_module.active().surface
    view.vertical_alignment = ft.MainAxisAlignment.START
    return view


def _placeholder(page: ft.Page, route: str) -> ft.View:
    return ft.View(
        route=route,
        controls=[
            ft.AppBar(title=ft.Text(f"{route} — لم يُنقل بعد")),
            ft.ElevatedButton("العودة للرئيسية",
                              on_click=lambda _: page.run_task(page.push_route, "/home")),
        ],
    )


def main(page: ft.Page):
    page.title = APP_NAME
    page.rtl = True
    page.bgcolor = "#123817"
    page.padding = 0
    page.fonts = {"Amiri": "fonts/Amiri-Regular.ttf", "Amiri-Bold": "fonts/Amiri-Bold.ttf"}
    page.theme = ft.Theme(font_family="Amiri")
    page.window.width = 380
    page.window.height = 700

    # AppState (content JSON, sessions, saved progress) is built off the UI
    # loop *behind* the splash, so the splash paints immediately instead of
    # after loading. Every non-splash route only runs once `ready` is set.
    app: AppState | None = None
    ready = asyncio.Event()

    _update_checked = False

    # The app swaps one View per route instead of stacking them, so the
    # system back button has nothing to pop on its own. Tabs and nested
    # screens both declare a parent via their top bar (tabs -> /home,
    # nested -> their menu/list); follow it. Home has none, so it exits.
    async def _on_back(e):
        target = nav.current_back_route
        if target and target != page.route:
            await e.control.confirm_pop(False)
            await page.push_route(target)
        else:
            await e.control.confirm_pop(True)

    def _rebuild():
        nav.current_back_route = None
        page.views.clear()
        if page.route == "/splash":
            view = splash.build(page, ready)
        else:
            builder = _BUILDERS.get(page.route)
            view = builder(page, app) if builder else _placeholder(page, page.route)
        if page.route != "/splash":
            view = _with_safe_area(view)
            view.can_pop = False
            view.on_confirm_pop = _on_back
        page.views.append(view)
        page.update()

    def route_change(_):
        nonlocal _update_checked
        _rebuild()
        # Splash auto-navigates to /home once loading is done — an
        # AlertDialog shown while still on /splash gets torn down along with
        # it the moment _rebuild() replaces the view. So the update dialog
        # only gets a chance to actually stay on screen once splash is done
        # and the route has settled past it (checked once, on the first such
        # route change).
        if not _update_checked and page.route != "/splash":
            _update_checked = True
            page.run_task(_check_update)

    page.on_route_change = route_change
    page.run_task(page.push_route, "/splash")

    async def _load_app():
        nonlocal app
        try:
            app = await asyncio.to_thread(AppState)
            theme_module.set_active_id(app.theme_repo.get_active_id())
            app.rebuild = _rebuild
            # Warm the first screen's import too, so leaving splash is instant.
            await asyncio.to_thread(_view, "home")
        finally:
            # Never strand the user on splash, even if loading failed.
            ready.set()
        page.run_task(_sync_content)

    page.run_task(_load_app)

    async def _sync_content():
        # Lazy: content_sync pulls in httpx (+ anyio/httpcore/certifi) — no
        # reason to pay that import cost before the first frame paints.
        from domain import content_sync
        updated = await content_sync.sync_all(app)
        if updated:
            app.reload_content()
            app.rebuild()

    async def _check_update():
        # Lazy: pulls in updater.update_controller (+ httpx, same reasoning
        # as _sync_content) only once this task actually runs.
        from updater.update_controller import UpdateController
        await UpdateController(page).check_and_prompt()


if __name__ == "__main__":
    ft.run(main, assets_dir=ASSETS_DIR)
