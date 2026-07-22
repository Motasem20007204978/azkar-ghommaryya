"""أذكار الشاذلية — Flet entry point.

Run from the project root:
    uv run python -m flet_app.main

Reuses the framework-agnostic domain/data modules from app/ (DhikrSession,
PrayerSchedule, the azkar/wird content) by adding app/ to sys.path, same
trick app/main.py uses for the Kivy build. Favorites and tasbih-stat
persistence get Flet-native replacements (flet_app/domain/) since the Kivy
versions depend on kivy.storage.JsonStore + a running Kivy app.
"""
from __future__ import annotations
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_APP_DIR = os.path.join(_ROOT, "app")
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import flet as ft

from domain.dhikr import DhikrSession
from domain.prayer import PrayerSchedule
from data.wird import DAILY_WIRD, WAZIFA_SHADHILIYYA, WIRD_AM

from flet_app.domain.favorites import FavoritesRepository
from flet_app.domain.tasbih_stats import TasbihStatsRepository
from flet_app.core.theme import ASSETS_DIR

from flet_app.presentation.views import splash, home, tasbih


class AppState:
    """Holds the domain services every screen needs — the Flet equivalent
    of the attributes ShadiliApp (app/application.py) sets on itself."""

    def __init__(self):
        self.favorites = FavoritesRepository()
        self.tasbih_stats = TasbihStatsRepository()
        self.prayer_schedule = PrayerSchedule()
        self.daily_wird_session = DhikrSession(DAILY_WIRD)
        self.wazifa_session = DhikrSession(WAZIFA_SHADHILIYYA)
        self.wird_am_session = DhikrSession(WIRD_AM)


# Routes ported so far. Anything else falls back to a "not yet ported"
# placeholder so navigation never dead-ends during the incremental port.
_BUILDERS = {
    "/splash": lambda page, app: splash.build(page),
    "/home": lambda page, app: home.build(page, app),
    "/tasbih": lambda page, app: tasbih.build(page, app),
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

    def route_change(_):
        page.views.clear()
        builder = _BUILDERS.get(page.route)
        page.views.append(
            builder(page, app) if builder else _placeholder(page, page.route)
        )
        page.update()

    page.on_route_change = route_change
    page.run_task(page.push_route, "/splash")


if __name__ == "__main__":
    ft.run(main, assets_dir=ASSETS_DIR)
