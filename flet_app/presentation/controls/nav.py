"""NavBar and TopBar controls — Flet ports of app/presentation/widgets/nav.py."""
from __future__ import annotations
import flet as ft

from flet_app.core.theme import NAV_BG, GOLD, TEXT_LT, AR_FONT

# Reading order (RTL): rightmost tab first. The page is set rtl=True in
# main.py, so a Row built in this natural order mirrors automatically —
# Home ends up on the right, matching the Kivy nav bar.
_TABS = [
    ("الرئيسية", "/home", ft.Icons.HOME_ROUNDED),
    ("المسبحة", "/tasbih", ft.Icons.CIRCLE_OUTLINED),
    ("المفضلة", "/favorites", ft.Icons.FAVORITE_BORDER_ROUNDED),
    ("الإعدادات", "/settings", ft.Icons.SETTINGS_OUTLINED),
]


def go(page: ft.Page, route: str):
    if page.route != route:
        page.run_task(page.push_route, route)


def _nav_item(page: ft.Page, icon, label: str, route: str, active: bool) -> ft.Control:
    color = GOLD if active else TEXT_LT
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(icon, color=color, size=22),
                ft.Text(label, color=color, size=13,
                        weight=ft.FontWeight.BOLD if active else ft.FontWeight.NORMAL,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ],
            spacing=2, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        expand=1, padding=ft.Padding(2, 7, 2, 7), ink=True,
        on_click=lambda _: go(page, route),
        alignment=ft.Alignment.CENTER,
    )


def build_nav_bar(page: ft.Page, active: str = "/home") -> ft.Container:
    """Bottom navigation bar — 4 tabs, gold top-separator."""
    return ft.Container(
        content=ft.Row(
            [_nav_item(page, icon, label, route, route == active)
             for label, route, icon in _TABS],
            spacing=0,
        ),
        height=72, bgcolor=NAV_BG,
        border=ft.Border(top=ft.BorderSide(0.9, ft.Colors.with_opacity(0.30, GOLD))),
    )


def build_top_bar(page: ft.Page, title: str, back_route: str | None = None,
                   on_menu=None) -> ft.Container:
    """Screen header: optional menu/back button (left) + centred Arabic
    title + optional secondary back button (right, only when both on_menu
    and back_route are given). page.rtl mirrors the Row, so the control
    listed first ends up physically on the right and the last on the left —
    build the list right-to-left to match."""
    # Primary button (menu, or back when no menu): physically on the left.
    left: ft.Control
    if on_menu:
        left = ft.IconButton(icon=ft.Icons.MENU, icon_color=GOLD, on_click=lambda _: on_menu())
    elif back_route:
        left = ft.IconButton(icon=ft.Icons.ARROW_FORWARD, icon_color=GOLD,
                              on_click=lambda _: go(page, back_route))
    else:
        left = ft.Container(width=44)

    # Secondary back button: only shown alongside a menu button, on the right.
    right: ft.Control
    if on_menu and back_route:
        right = ft.IconButton(icon=ft.Icons.ARROW_FORWARD, icon_color=GOLD,
                               on_click=lambda _: go(page, back_route))
    else:
        right = ft.Container(width=44)

    return ft.Container(
        content=ft.Row(
            [
                right,
                ft.Text(title, size=20, weight=ft.FontWeight.BOLD, color=GOLD,
                        font_family=AR_FONT, expand=True, text_align=ft.TextAlign.CENTER),
                left,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        height=58, bgcolor=NAV_BG, padding=ft.Padding(8, 6, 8, 6),
    )
