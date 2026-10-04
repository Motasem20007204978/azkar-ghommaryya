"""AhzabReaderScreen — full-text display for a single hizb (muqaddima poem,
optional note, then the complete recitation). Not tap-counted like
dhikr_reader — these are read as continuous prose.

Consumed via `app.pending_hizb`, set by ahzab.py right before navigating to
"/ahzab_reader".
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from presentation.controls.nav import build_top_bar, go


def _poem_card(t, hizb: dict) -> ft.Control:
    rows = [
        ft.Text(hizb["poem_title"], size=FS.READING, weight=ft.FontWeight.BOLD, color=t.accent_on_page,
                 font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
        ft.Divider(color=ft.Colors.with_opacity(0.25, t.accent_on_page), height=1),
    ]
    # Hemistichs are stacked (sadr flush right, ajz flush left) rather than
    # side by side: at reading size two columns on a phone wrap each half
    # onto two lines and break the verse.
    for i, (sadr, ajz) in enumerate(hizb["poem"]):
        if i:
            rows.append(ft.Container(width=6, height=6, border_radius=3,
                                     bgcolor=ft.Colors.with_opacity(0.6, t.accent_on_page)))
        rows.append(
            ft.Column(
                [
                    ft.Text(sadr, size=FS.READING, color=t.text_on_page, font_family=AR_FONT,
                            text_align=ft.TextAlign.RIGHT, rtl=True),
                    ft.Text(ajz, size=FS.READING, color=t.text_on_page, font_family=AR_FONT,
                            text_align=ft.TextAlign.LEFT, rtl=True),
                ],
                spacing=6, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            )
        )
    return ft.Container(
        content=ft.Column(rows, spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        padding=ft.Padding(18, 16, 18, 16), border_radius=18,
        bgcolor=t.panel_card, border=ft.Border.all(1, t.border_on_page),
    )


def _note_pill(t, note: str) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.SCHEDULE_ROUNDED, color=t.accent_on_page, size=20),
                ft.Text(note, size=FS.TITLE, color=t.accent_on_page, font_family=AR_FONT,
                         text_align=ft.TextAlign.CENTER),
            ],
            spacing=6, alignment=ft.MainAxisAlignment.CENTER,
        ),
        padding=ft.Padding(12, 6, 12, 6), border_radius=20,
        bgcolor=ft.Colors.with_opacity(0.12, t.accent_on_page),
        alignment=ft.Alignment.CENTER,
    )


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    hizb = getattr(app, "pending_hizb", None) or app.content.ahzab[0]
    back_route = getattr(app, "pending_hizb_back", "/ahzab")
    favorites = app.favorites

    def _fav_icon() -> str:
        return ft.Icons.FAVORITE_ROUNDED if favorites.is_favorite(hizb["body"]) \
            else ft.Icons.FAVORITE_BORDER_ROUNDED

    fav_button = ft.IconButton(icon=_fav_icon(), icon_color=t.accent)

    def _toggle_favorite(_=None):
        favorites.toggle(hizb["body"], "الأحزاب والوظائف", hizb["title"], kind="ahzab", ref_id=hizb["id"])
        fav_button.icon = _fav_icon()
        page.update()

    fav_button.on_click = _toggle_favorite

    paragraphs = [p for p in hizb["body"].split("\n\n") if p.strip()]

    body_card = ft.Container(
        content=ft.Column(
            [
                ft.Text(p, size=FS.READING, color=t.text_on_page, font_family=AR_FONT,
                         text_align=ft.TextAlign.RIGHT, style=ft.TextStyle(height=1.8))
                for p in paragraphs
            ],
            spacing=16,
        ),
        padding=ft.Padding(18, 18, 18, 18), border_radius=18,
        bgcolor=t.panel_card, border=ft.Border.all(1, t.border_on_page),
    )

    content: list[ft.Control] = []
    if hizb.get("poem"):
        content.append(_poem_card(t, hizb))
    if hizb.get("note"):
        content.append(ft.Row([_note_pill(t, hizb["note"])], alignment=ft.MainAxisAlignment.CENTER))
    content.append(body_card)

    body = ft.ListView(content, spacing=14, padding=ft.Padding(14, 14, 14, 28), expand=True)

    return ft.View(
        route="/ahzab_reader",
        controls=[
            build_top_bar(page, hizb["title"], back_route=back_route, action=fav_button),
            body,
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
