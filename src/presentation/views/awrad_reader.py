"""AwradReaderScreen — full-text display for a single long-form wird (الورد
العام / وِرد الجمعة / الورد الخاص): instructions, poems, hadith, and dhikr
read as continuous prose. Not tap-counted.

Consumed via `app.pending_awrad`, set by awrad_menu.py right before
navigating to "/awrad_reader".
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from presentation.controls.nav import build_top_bar, go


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

    item = getattr(app, "pending_awrad", None) or app.content.awrad[0]
    back_route = getattr(app, "pending_awrad_back", "/awrad_menu")
    favorites = app.favorites

    def _fav_icon() -> str:
        return ft.Icons.FAVORITE_ROUNDED if favorites.is_favorite(item["body"]) \
            else ft.Icons.FAVORITE_BORDER_ROUNDED

    fav_button = ft.IconButton(icon=_fav_icon(), icon_color=t.accent)

    def _toggle_favorite(_=None):
        favorites.toggle(item["body"], "الأوراد", item["title"], kind="awrad", ref_id=item["id"])
        fav_button.icon = _fav_icon()
        page.update()

    fav_button.on_click = _toggle_favorite

    paragraphs = [p for p in item["body"].split("\n\n") if p.strip()]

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
        shadow=ft.BoxShadow(blur_radius=14, spread_radius=0,
                             color=ft.Colors.with_opacity(0.10, ft.Colors.BLACK),
                             offset=ft.Offset(0, 4)),
    )

    content: list[ft.Control] = []
    if item.get("note"):
        content.append(ft.Row([_note_pill(t, item["note"])], alignment=ft.MainAxisAlignment.CENTER))
    content.append(body_card)

    body = ft.ListView(content, spacing=14, padding=ft.Padding(14, 14, 14, 28), expand=True)

    return ft.View(
        route="/awrad_reader",
        controls=[
            build_top_bar(page, item["title"], back_route=back_route, action=fav_button),
            body,
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
