"""AwradMenuScreen — list of الأوراد: the longer weekly wirds (الورد العام /
وِرد الجمعة / الورد الخاص) read as continuous prose in awrad_reader.py.

وِرْدُ الصَّبَاحِ/المَسَاءِ moved to azkar_menu.py (they now back that screen's
"أذكار الصباح/المساء" tap-counted cards) so they aren't duplicated here.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from presentation.controls.nav import build_top_bar, go


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _open_awrad(item: dict, _=None):
        app.pending_awrad = item
        app.pending_awrad_back = "/awrad_menu"
        go(page, "/awrad_reader")

    def _row(icon, title: str) -> ft.Control:
        return ft.Row(
            [
                ft.Container(
                    content=ft.Icon(icon, color=t.surface, size=20),
                    width=40, height=40, border_radius=20, bgcolor=t.accent,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(title, size=FS.TITLE, weight=ft.FontWeight.BOLD,
                         color=t.text_primary, font_family=AR_FONT,
                         text_align=ft.TextAlign.RIGHT, expand=True, rtl=True),
                ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color=t.accent, size=20),
            ],
            spacing=12, alignment=ft.MainAxisAlignment.START,
        )

    _CARD_STYLE = dict(
        padding=ft.Padding(16, 14, 16, 14), border_radius=20,
        bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.WHITE),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.14, t.accent)),
        shadow=ft.BoxShadow(blur_radius=10, spread_radius=0,
                             color=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
                             offset=ft.Offset(0, 3)),
    )

    def _awrad_card(item: dict) -> ft.Control:
        return ft.Container(
            content=_row(ft.Icons.MENU_BOOK_ROUNDED, item["title"]),
            ink=True, on_click=lambda e, m=item: _open_awrad(m, e),
            **_CARD_STYLE,
        )

    body = ft.ListView(
        [_awrad_card(item) for item in app.content.awrad],
        spacing=16, padding=ft.Padding(14, 12, 14, 24), expand=True,
    )

    return ft.View(
        route="/awrad_menu",
        controls=[
            build_top_bar(page, "الأَوْرَادُ", back_route="/home"),
            body,
        ],
        padding=0,
        bgcolor=t.surface,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
