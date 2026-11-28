"""How screens turn menu.json data into icons and navigation."""
from __future__ import annotations
import flet as ft

from presentation.controls.nav import go


def icon(name: str, fallback=ft.Icons.MENU_BOOK_ROUNDED):
    """ft.Icons member by name; content may name an icon this build lacks."""
    return getattr(ft.Icons, name, fallback) if name.isupper() else fallback


def open_section(page: ft.Page, app, section_id: str) -> None:
    app.pending_section = section_id
    go(page, "/section")


def open_item(page: ft.Page, app, section_id: str, item_id: str, back_route: str) -> None:
    """Counter items open the tap-count reader, text items the text reader."""
    item = app.content.item(section_id, item_id)
    if item is None:
        return
    if item["type"] == "counter":
        app.pending_reader = (app.session(section_id, item), item["title"], back_route,
                              (section_id, item_id))
        go(page, "/reader")
    else:
        app.pending_item = (section_id, item_id, back_route)
        go(page, "/item")
