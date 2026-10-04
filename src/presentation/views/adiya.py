"""AdiyaScreen — list of الأدعية (everyday supplications), opens into the reader."""
from __future__ import annotations
import flet as ft

from core import theme
from presentation.controls.list_items import numbered_entry, section_header
from presentation.controls.nav import build_top_bar, go


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _open(dua: dict, _=None):
        app.pending_dua = dua
        app.pending_dua_back = "/adiya"
        go(page, "/adiya_reader")

    header = section_header(ft.Icons.FRONT_HAND_ROUNDED,
                            "أَدْعِيَةٌ مَأْثُورَةٌ لِأَحْوَالِ الْيَوْمِ وَاللَّيْلَةِ")
    body = ft.ListView(
        [header, *[numbered_entry(i, d["title"], lambda e, d=d: _open(d, e))
                   for i, d in enumerate(app.content.adiya, 1)]],
        spacing=12, padding=ft.Padding(14, 8, 14, 24), expand=True,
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
