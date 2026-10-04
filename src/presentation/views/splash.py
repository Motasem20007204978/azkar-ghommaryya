"""SplashScreen — shown while main.py builds AppState in the background;
leaves for /home once loading is done and the splash has been visible for at
least MIN_SPLASH_S (so the branding doesn't just flash on fast devices)."""
from __future__ import annotations
import asyncio
import flet as ft

from core.theme import FS, image_asset

MIN_SPLASH_S = 1.2

# The splash is fixed brand chrome shown before any screen (or the
# user's theme choice) has loaded — intentionally not theme-driven.
_GREEN = "#123817"
_CREAM = "#F0E0BD"
_GOLD = "#C78F1F"
_GOLD_SOFT = ft.Colors.with_opacity(0.20, _GOLD)
_GOLD_DIM = ft.Colors.with_opacity(0.55, _GOLD)


def build(page: ft.Page, ready: asyncio.Event) -> ft.View:
    async def _go_home():
        await asyncio.gather(ready.wait(), asyncio.sleep(MIN_SPLASH_S))
        await page.push_route("/home")

    page.run_task(_go_home)

    glow = ft.Stack(
        [
            ft.Container(
                width=310, height=310, border_radius=155,
                bgcolor=ft.Colors.with_opacity(0.08, _GOLD),
                alignment=ft.Alignment.CENTER,
            ),
            ft.Container(
                width=236, height=236, border_radius=118,
                bgcolor=_GOLD_SOFT,
                border=ft.Border.all(0.6, _GOLD_SOFT),
                alignment=ft.Alignment.CENTER,
            ),
        ],
        alignment=ft.Alignment.CENTER,
    )

    content = ft.Stack(
        [
            ft.Container(expand=True, bgcolor=_GREEN),
            ft.Container(content=glow, expand=True, alignment=ft.Alignment.CENTER),
            ft.Container(
                content=ft.Image(src=image_asset("splash.png"), fit=ft.BoxFit.CONTAIN,
                                  width=245, height=140),
                expand=True, alignment=ft.Alignment.CENTER,
            ),
            ft.Container(
                content=ft.Text("أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ",
                                 size=FS.TITLE, color=_CREAM, text_align=ft.TextAlign.CENTER),
                alignment=ft.Alignment.BOTTOM_CENTER, padding=ft.Padding(0, 0, 0, 40),
                expand=True,
            ),
        ],
        expand=True,
    )

    return ft.View(route="/splash", controls=[content], padding=0, bgcolor=_GREEN)
