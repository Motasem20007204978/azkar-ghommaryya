"""SectionScreen — the items of one side list section, as described by
menu.json: "cards" (icon cards, with a progress bar for tap-counted items) or
"numbered" entries.

Consumed via `app.pending_section`.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from presentation.controls.content_nav import icon, open_item
from presentation.controls.list_items import numbered_entry, section_header
from presentation.controls.nav import build_top_bar


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()
    section = app.content.sections_by_id.get(getattr(app, "pending_section", None))

    def _open(item_id: str):
        open_item(page, app, section.id, item_id, "/section")

    def _card(item: dict) -> ft.Control:
        name = item.get("icon") or section.item_icon or section.icon
        content: ft.Control = ft.Row(
            [
                ft.Container(
                    content=ft.Icon(icon(name), color=t.surface, size=20),
                    width=40, height=40, border_radius=20, bgcolor=t.accent,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(item["title"], size=FS.BODY, weight=ft.FontWeight.BOLD,
                        color=t.text_primary, font_family=AR_FONT,
                        text_align=ft.TextAlign.RIGHT, expand=True, rtl=True),
                ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color=t.accent, size=20),
            ],
            spacing=12, alignment=ft.MainAxisAlignment.START,
        )
        if item["type"] == "counter":
            content = ft.Column(
                [
                    content,
                    ft.ProgressBar(value=app.session(section.id, item).overall_fraction,
                                   color=t.accent, bgcolor=ft.Colors.with_opacity(0.15, t.accent),
                                   border_radius=6, height=6),
                ],
                spacing=12,
            )
        return ft.Container(
            content=content, ink=True, on_click=lambda e, i=item["id"]: _open(i),
            padding=ft.Padding(16, 14, 16, 14), border_radius=20,
            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.WHITE),
            border=ft.Border.all(1, ft.Colors.with_opacity(0.14, t.accent)),
            shadow=ft.BoxShadow(blur_radius=10, spread_radius=0,
                                color=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
                                offset=ft.Offset(0, 3)),
        )

    rows: list[ft.Control] = []
    if section:
        if section.header:
            rows.append(section_header(
                icon(section.icon.replace("_OUTLINED", "_ROUNDED")), section.header))
        if section.layout == "numbered":
            rows += [numbered_entry(n, item["title"], lambda e, i=item["id"]: _open(i))
                     for n, item in enumerate(section.items, 1)]
        else:
            rows += [_card(item) for item in section.items]

    body = ft.ListView(
        rows, spacing=12 if section and section.layout == "numbered" else 16,
        padding=ft.Padding(14, 10, 14, 24), expand=True,
    )

    return ft.View(
        route="/section",
        controls=[
            build_top_bar(page, section.title if section else "", back_route="/home"),
            body,
        ],
        padding=0,
        bgcolor=t.surface,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
