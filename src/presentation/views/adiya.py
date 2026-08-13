"""AdiyaScreen — list of الأدعية (everyday supplications), opens into the reader."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import AR_FONT
from presentation.controls.nav import build_top_bar, go


def _preview(dua: dict) -> str:
    if dua.get("note"):
        return dua["note"]
    return dua["body"].split("\n\n", 1)[0].split("\n", 1)[0]


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _open(dua: dict, _=None):
        app.pending_dua = dua
        app.pending_dua_back = "/adiya"
        go(page, "/adiya_reader")

    def _card(dua: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(width=4, height=44, border_radius=2, bgcolor=t.accent),
                    ft.Column(
                        [
                            ft.Text(dua["title"], size=17, weight=ft.FontWeight.BOLD,
                                     color=t.text_primary, font_family=AR_FONT,
                                     text_align=ft.TextAlign.RIGHT, rtl=True),
                            ft.Text(_preview(dua), size=13,
                                    color=ft.Colors.with_opacity(0.60, t.text_primary),
                                    font_family=AR_FONT, text_align=ft.TextAlign.RIGHT,
                                    max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, rtl=True),
                        ],
                        spacing=4, expand=True, horizontal_alignment=ft.CrossAxisAlignment.START,
                        rtl=True,
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color=t.accent, size=20),
                ],
                spacing=14, alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.Padding(5, 5, 5, 5), border_radius=20,
            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.WHITE),
            border=ft.Border.all(1, ft.Colors.with_opacity(0.14, t.accent)),
            shadow=ft.BoxShadow(blur_radius=10, spread_radius=0,
                                 color=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
                                 offset=ft.Offset(0, 3)),
            ink=True, on_click=lambda e, d=dua: _open(d, e),
            animate=ft.Animation(120, ft.AnimationCurve.EASE_OUT),
        )

    header = ft.Container(
        content=ft.Column(
            [
                ft.Icon(ft.Icons.FRONT_HAND_ROUNDED, color=t.accent, size=30),
                ft.Text("أَدْعِيَةٌ مَأْثُورَةٌ لِأَحْوَالِ الْيَوْمِ وَاللَّيْلَةِ", size=12,
                        color=ft.Colors.with_opacity(0.55, t.text_primary),
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ],
            spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        alignment=ft.Alignment.CENTER, padding=ft.Padding(0, 4, 0, 16),
    )

    body = ft.ListView(
        [header, *[_card(d) for d in app.content.adiya]],
        spacing=16, padding=ft.Padding(4, 5, 4, 10), expand=True,
    )

    return ft.View(
        route="/adiya",
        controls=[
            build_top_bar(page, "الأَدْعِيَةُ", back_route="/home"),
            body,
        ],
        padding=0,
        bgcolor=t.surface,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
