"""NavBar and TopBar controls — Flet ports of app/presentation/widgets/nav.py."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT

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
    t = theme.active()
    color = t.accent if active else t.text_primary
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(icon, color=color, size=22),
                ft.Text(label, color=color, size=FS.CAPTION,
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
    t = theme.active()
    return ft.Container(
        content=ft.Row(
            [_nav_item(page, icon, label, route, route == active)
             for label, route, icon in _TABS],
            spacing=0,
        ),
        height=72, bgcolor=t.surface,
        border=ft.Border(top=ft.BorderSide(0.9, ft.Colors.with_opacity(0.30, t.accent))),
    )


# Parent route of the screen being built, recorded by build_top_bar so the
# system back button can follow the same target as the on-screen arrow.
# main._rebuild resets it before each build; Home has no top-bar back, so it
# stays None there (back closes the app).
current_back_route: str | None = None


def build_top_bar(page: ft.Page, title: str, back_route: str | None = None,
                   on_menu=None, action: ft.Control | None = None) -> ft.Container:
    """Screen header: primary button (menu, or back when no menu) + centred
    Arabic title + a secondary slot (a caller-supplied trailing `action`
    control, or — only alongside a menu button — a second back button).
    page.rtl mirrors the Row, so the control listed first ends up
    physically on the right (the leading/start edge in RTL) and the last
    on the left — the primary button is listed first so it lands top-right,
    matching Home's header and the natural "back = swipe/point right" RTL
    convention."""
    global current_back_route
    current_back_route = back_route
    t = theme.active()
    primary: ft.Control
    if on_menu:
        primary = ft.IconButton(icon=ft.Icons.MENU, icon_color=t.accent, on_click=lambda _: on_menu())
    elif back_route:
        primary = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=t.accent,
                                 on_click=lambda _: go(page, back_route))
    else:
        primary = ft.Container(width=44)

    # Secondary slot: an explicit trailing action takes priority; failing
    # that, a second back button (only shown alongside a menu button).
    secondary: ft.Control
    if action is not None:
        secondary = action
    elif on_menu and back_route:
        secondary = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=t.accent,
                                   on_click=lambda _: go(page, back_route))
    else:
        secondary = ft.Container(width=44)

    return ft.Container(
        content=ft.Row(
            [
                primary,
                ft.Text(title, size=FS.HEADING, weight=ft.FontWeight.BOLD, color=t.accent,
                        font_family=AR_FONT, expand=True, text_align=ft.TextAlign.CENTER),
                secondary,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        height=58, bgcolor=t.surface, padding=ft.Padding(8, 6, 8, 6),
    )
