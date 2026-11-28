"""TextReaderScreen — full-text display for one "text" content item (an
optional ornament, poem and note, then the body). Read as continuous prose,
not tap-counted.

Consumed via `app.pending_item = (section_id, item_id, back_route)`. Looked up
by id on every build, so synced content shows as soon as it arrives.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from presentation.controls.nav import build_top_bar


def _ornament(t) -> ft.Control:
    def _bar(width, height, radius=0, opacity=0.35):
        return ft.Container(width=width, height=height, border_radius=radius,
                            bgcolor=ft.Colors.with_opacity(opacity, t.accent_on_page))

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
            ft.Row([_bar(28, 1.4), _bar(5, 5, 3, 1.0), _bar(28, 1.4)],
                   spacing=8, alignment=ft.MainAxisAlignment.CENTER),
        ],
        spacing=14, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )


def _poem_card(t, item: dict) -> ft.Control:
    rows: list[ft.Control] = []
    if item.get("poem_title"):
        rows += [
            ft.Text(item["poem_title"], size=FS.READING, weight=ft.FontWeight.BOLD,
                    color=t.accent_on_page, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ft.Divider(color=ft.Colors.with_opacity(0.25, t.accent_on_page), height=1),
        ]
    # Hemistichs are stacked (sadr flush right, ajz flush left) rather than
    # side by side: at reading size two columns on a phone wrap each half
    # onto two lines and break the verse.
    for i, (sadr, ajz) in enumerate(item["poem"]):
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


def _note_pill(t, icon, note: str) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon, color=t.accent_on_page, size=20),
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
    section_id, item_id, back_route = getattr(app, "pending_item", None) or ("", "", "/home")
    section = app.content.sections_by_id.get(section_id)
    item = app.content.item(section_id, item_id)

    if item is None:  # removed by a content update while open
        return ft.View(
            route="/item",
            controls=[build_top_bar(page, "", back_route=back_route)],
            padding=0, bgcolor=t.page_bg,
        )

    favorites = app.favorites

    def _fav_icon() -> str:
        return ft.Icons.FAVORITE_ROUNDED if favorites.is_favorite(section.id, item["id"]) \
            else ft.Icons.FAVORITE_BORDER_ROUNDED

    fav_button = ft.IconButton(icon=_fav_icon(), icon_color=t.accent)

    def _toggle_favorite(_=None):
        favorites.toggle(section.id, item["id"])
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
    if section.ornament:
        content.append(_ornament(t))
    if item.get("poem"):
        content.append(_poem_card(t, item))
    if item.get("note"):
        note_icon = ft.Icons.INFO_OUTLINE_ROUNDED if section.ornament else ft.Icons.SCHEDULE_ROUNDED
        content.append(ft.Row([_note_pill(t, note_icon, item["note"])],
                              alignment=ft.MainAxisAlignment.CENTER))
    content.append(body_card)

    top = 22 if section.ornament else 14
    return ft.View(
        route="/item",
        controls=[
            build_top_bar(page, item["title"], back_route=back_route, action=fav_button),
            ft.ListView(content, spacing=16, padding=ft.Padding(14, top, 14, 28), expand=True),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
