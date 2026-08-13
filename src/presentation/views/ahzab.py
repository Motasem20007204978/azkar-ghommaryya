"""AhzabScreen — list of الأحزاب والوظائف, opens into the ahzab reader."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import AR_FONT
from presentation.controls.nav import build_top_bar, go


def _preview(hizb: dict) -> str:
    if hizb.get("note"):
        return hizb["note"]
    if hizb.get("poem"):
        sadr, ajz = hizb["poem"][0]
        return f"{sadr} … {ajz}"
    return hizb["body"].split("\n", 1)[0]


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _open(hizb: dict, _=None):
        app.pending_hizb = hizb
        app.pending_hizb_back = "/ahzab"
        go(page, "/ahzab_reader")

    def _card(hizb: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(ft.Icons.BOOKMARK_ROUNDED, color=t.surface, size=20),
                        width=40, height=40, border_radius=20,
                        bgcolor=t.accent,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        [
                            ft.Text(hizb["title"], size=17, weight=ft.FontWeight.BOLD,
                                     color=t.text_primary, font_family=AR_FONT,
                                     text_align=ft.TextAlign.RIGHT, rtl=True),
                            ft.Text(_preview(hizb), size=13,
                                    color=ft.Colors.with_opacity(0.60, t.text_primary),
                                    font_family=AR_FONT, text_align=ft.TextAlign.RIGHT,
                                    max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, rtl=True),
                        ],
                        spacing=3, expand=True, horizontal_alignment=ft.CrossAxisAlignment.START,
                        rtl=True,
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color=t.accent, size=20),
                ],
                spacing=12, alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.Padding(16, 14, 16, 14), border_radius=28,
            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.WHITE),
            ink=True, on_click=lambda e, h=hizb: _open(h, e),
        )

    body = ft.ListView(
        [_card(h) for h in app.content.ahzab],
        spacing=16, padding=ft.Padding(14, 12, 14, 24), expand=True,
    )

    return ft.View(
        route="/ahzab",
        controls=[
            build_top_bar(page, "الأَحْزَابُ وَالْوَظَائِفُ", back_route="/home"),
            body,
        ],
        padding=0,
        bgcolor=t.surface,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
