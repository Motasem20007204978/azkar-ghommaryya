"""AhzabScreen — list of الأحزاب والوظائف, opens into the ahzab reader."""
from __future__ import annotations
import flet as ft

from core import theme
from presentation.controls.list_items import numbered_entry, section_header
from presentation.controls.nav import build_top_bar, go


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _open(hizb: dict, _=None):
        app.pending_hizb = hizb
        app.pending_hizb_back = "/ahzab"
        go(page, "/ahzab_reader")

    header = section_header(ft.Icons.AUTO_STORIES_ROUNDED,
                            "أَحْزَابٌ وَوَظَائِفُ مَأْثُورَةٌ لِلْمُدَاوَمَةِ")
    body = ft.ListView(
        [header, *[numbered_entry(i, h["title"], lambda e, h=h: _open(h, e))
                   for i, h in enumerate(app.content.ahzab, 1)]],
        spacing=12, padding=ft.Padding(14, 8, 14, 24), expand=True,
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
