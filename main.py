"""أذكار الشاذلية — Flet entry point.

Run from the project root:
    uv run python main.py
"""
from __future__ import annotations
import os
import sys

_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

import flet as ft

from domain.dhikr import DhikrSession
from domain.prayer import PrayerSchedule
from data.wird import DAILY_WIRD, WAZIFA_SHADHILIYYA, WIRD_AM

from domain.favorites import FavoritesRepository
from domain.tasbih_stats import TasbihStatsRepository
from domain.quick_access import QuickAccessRepository
from domain.theme import ThemeRepository
from core import theme as theme_module
from core.theme import ASSETS_DIR

from presentation.views import (
    splash, home, tasbih, favorites, settings, dhikr_reader, quick_access_editor,
    ahzab, ahzab_reader,
)


class AppState:
    """Holds the domain services every screen needs."""

    def __init__(self):
        self.favorites = FavoritesRepository()
        self.tasbih_stats = TasbihStatsRepository()
        self.quick_access = QuickAccessRepository()
        self.theme_repo = ThemeRepository()
        self.prayer_schedule = PrayerSchedule()
        self.daily_wird_session = DhikrSession(DAILY_WIRD)
        self.wazifa_session = DhikrSession(WAZIFA_SHADHILIYYA)
        self.wird_am_session = DhikrSession(WIRD_AM)
        # Set by a screen just before navigating to "/reader":
        # (DhikrSession, title, back_route).
        self.pending_reader = None
        # Set by ahzab.py just before navigating to "/ahzab_reader": the
        # selected hizb dict from data.ahzab.AHZAB.
        self.pending_hizb = None
        # Set to a real callback in main(); lets a screen (e.g. Settings,
        # after switching themes) force the current route to rebuild.
        self.rebuild = lambda: None


# Routes ported so far. Anything else falls back to a "not yet ported"
# placeholder so navigation never dead-ends during the incremental port.
_BUILDERS = {
    "/splash": lambda page, app: splash.build(page),
    "/home": lambda page, app: home.build(page, app),
    "/tasbih": lambda page, app: tasbih.build(page, app),
    "/favorites": lambda page, app: favorites.build(page, app),
    "/settings": lambda page, app: settings.build(page, app),
    "/reader": lambda page, app: dhikr_reader.build(page, app),
    "/quick_access_editor": lambda page, app: quick_access_editor.build(page, app),
    "/ahzab": lambda page, app: ahzab.build(page, app),
    "/ahzab_reader": lambda page, app: ahzab_reader.build(page, app),
}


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
    page.title = "أذكار الشاذلية"
    page.rtl = True
    page.bgcolor = "#123817"
    page.padding = 0
    page.fonts = {"Amiri": "fonts/Amiri-Regular.ttf", "Amiri-Bold": "fonts/Amiri-Bold.ttf"}
    page.theme = ft.Theme(font_family="Amiri")
    page.window.width = 380
    page.window.height = 700

    app = AppState()
    theme_module.set_active_id(app.theme_repo.get_active_id())

    def _rebuild():
        page.views.clear()
        builder = _BUILDERS.get(page.route)
        page.views.append(
            builder(page, app) if builder else _placeholder(page, page.route)
        )
        page.update()

    app.rebuild = _rebuild

    def route_change(_):
        _rebuild()

    page.on_route_change = route_change
    page.run_task(page.push_route, "/splash")


if __name__ == "__main__":
    ft.run(main, assets_dir=ASSETS_DIR)
