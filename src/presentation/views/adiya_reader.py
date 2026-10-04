"""AdiyaReaderScreen — full-text display for a single dua (ornamental header,
optional note, then the full text). Read as continuous prose, not tap-counted.

Consumed via `app.pending_dua`, set by adiya.py right before navigating to
"/adiya_reader".
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from presentation.controls.nav import build_top_bar, go


def _header(t) -> ft.Control:
    return ft.Column(
        [
            ft.Container(
                content=ft.Icon(ft.Icons.FRONT_HAND_ROUNDED, color=t.surface, size=32),
                width=72, height=72, border_radius=36,
                bgcolor=t.accent_on_page,
                alignment=ft.Alignment.CENTER,
                shadow=ft.BoxShadow(blur_radius=16, spread_radius=1,
                                     color=ft.Colors.with_opacity(0.30, t.accent_on_page),
                                     offset=ft.Offset(0, 4)),
            ),
            ft.Row(
                [
                    ft.Container(width=28, height=1.4,
                                 bgcolor=ft.Colors.with_opacity(0.35, t.accent_on_page)),
                    ft.Container(width=5, height=5, border_radius=3, bgcolor=t.accent_on_page),
                    ft.Container(width=28, height=1.4,
                                 bgcolor=ft.Colors.with_opacity(0.35, t.accent_on_page)),
                ],
                spacing=8, alignment=ft.MainAxisAlignment.CENTER,
            ),
        ],
        spacing=14, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )


def _note_pill(t, note: str) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.INFO_OUTLINE_ROUNDED, color=t.accent_on_page, size=16),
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

    dua = getattr(app, "pending_dua", None) or app.content.adiya[0]
    back_route = getattr(app, "pending_dua_back", "/adiya")
    favorites = app.favorites

    def _fav_icon() -> str:
        return ft.Icons.FAVORITE_ROUNDED if favorites.is_favorite(dua["body"]) \
            else ft.Icons.FAVORITE_BORDER_ROUNDED

    fav_button = ft.IconButton(icon=_fav_icon(), icon_color=t.accent)

    def _toggle_favorite(_=None):
        favorites.toggle(dua["body"], "الأدعية", dua["title"], kind="adiya", ref_id=dua["id"])
        fav_button.icon = _fav_icon()
        page.update()

    fav_button.on_click = _toggle_favorite

    paragraphs = [p for p in dua["body"].split("\n\n") if p.strip()]

    body_card = ft.Container(
        content=ft.Column(
            [
                ft.Text(p, size=FS.READING, color=t.text_on_page, font_family=AR_FONT,
                         text_align=ft.TextAlign.RIGHT, style=ft.TextStyle(height=1.8))
                for p in paragraphs
            ],
            spacing=18,
        ),
        padding=ft.Padding(20, 20, 20, 20), border_radius=20,
        bgcolor=t.panel_card, border=ft.Border.all(1, t.border_on_page),
        shadow=ft.BoxShadow(blur_radius=14, spread_radius=0,
                             color=ft.Colors.with_opacity(0.10, ft.Colors.BLACK),
                             offset=ft.Offset(0, 4)),
    )

    content: list[ft.Control] = [_header(t)]
    if dua.get("note"):
        content.append(ft.Row([_note_pill(t, dua["note"])], alignment=ft.MainAxisAlignment.CENTER))
    content.append(body_card)

    body = ft.ListView(content, spacing=20, padding=ft.Padding(16, 22, 16, 28), expand=True)

    return ft.View(
        route="/adiya_reader",
        controls=[
            build_top_bar(page, dua["title"], back_route=back_route, action=fav_button),
            body,
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
