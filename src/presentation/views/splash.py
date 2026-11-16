"""SplashScreen — a bare brand-green view shown while main.py builds AppState
in the background; leaves for /home the moment loading is done.

It is deliberately *not* a branded screen: the native splash (app icon) and
the Flet boot screen (see [tool.flet.boot_screen] in pyproject.toml) already
cover startup with the same green, so this view just keeps that colour on
screen until Home is ready — no logo, verse or minimum delay — so the user
sees one continuous loading phase instead of three screens."""
from __future__ import annotations
import asyncio
import flet as ft

# Fixed brand colour shown before any screen (or the user's theme choice) has
# loaded — intentionally not theme-driven. Must match pyproject.toml's
# [tool.flet.splash] / [tool.flet.boot_screen.flet] colours.
_GREEN = "#123817"


def build(page: ft.Page, ready: asyncio.Event) -> ft.View:
    async def _go_home():
        await ready.wait()
        await page.push_route("/home")

    page.run_task(_go_home)

    return ft.View(
        route="/splash",
        controls=[ft.Container(expand=True, bgcolor=_GREEN)],
        padding=0,
        bgcolor=_GREEN,
    )
