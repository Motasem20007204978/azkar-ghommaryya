"""FavoritesScreen — lists saved dhikr/dua items, opens into the reader."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import AR_FONT
from domain.dhikr import DhikrSession
from presentation.controls.nav import build_nav_bar, build_top_bar, go
from presentation.controls.dialogs import confirm_dialog
from presentation.views.dhikr_reader import FREE_COUNT


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()
    favorites = app.favorites
    list_view = ft.ListView(spacing=16, padding=ft.Padding(14, 12, 14, 88), expand=True)

    _KIND_ROUTES = {
        "awrad": ("awrad_by_id", "pending_awrad", "pending_awrad_back", "/awrad_reader"),
        "adiya": ("adiya_by_id", "pending_dua", "pending_dua_back", "/adiya_reader"),
        "ahzab": ("ahzab_by_id", "pending_hizb", "pending_hizb_back", "/ahzab_reader"),
    }

    def _open_item(item: dict, _=None):
        route_info = _KIND_ROUTES.get(item.get("kind"))
        if route_info:
            by_id_attr, pending_attr, back_attr, route = route_info
            content_item = getattr(app.content, by_id_attr).get(item.get("ref_id"))
            if content_item is not None:
                setattr(app, pending_attr, content_item)
                setattr(app, back_attr, "/favorites")
                go(page, route)
                return
        # Whole-session favorite (dhikr_reader.py's fav button): reopen with
        # every sentence and its original repeat count intact, not a
        # synthetic single free-tally item.
        stored_items = item.get("items")
        session = DhikrSession(stored_items) if stored_items else \
            DhikrSession([{"text": item["text"], "count": FREE_COUNT}])
        app.pending_reader = (session, item.get("label") or "المفضلة", "/favorites")
        go(page, "/reader")

    def _do_remove(item: dict):
        favorites.remove(item["key"])
        _refresh()

    def _confirm_remove(item: dict, _=None):
        confirm_dialog(
            page,
            icon=ft.Icons.FAVORITE_ROUNDED,
            title="إزالة من المفضلة",
            message="إزالة هذا العنصر من المفضلة؟",
            confirm_label="إزالة",
            on_confirm=lambda: _do_remove(item),
        )

    def _preview_text(item: dict) -> str:
        stored_items = item.get("items")
        if stored_items:
            first = stored_items[0]["text"]
            return f"{first} (+{len(stored_items) - 1})" if len(stored_items) > 1 else first
        return item["text"]

    def _card(item: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text(item.get("label") or item.get("source") or "مفضلة",
                                    size=13, color=t.accent, weight=ft.FontWeight.BOLD,
                                    font_family=AR_FONT, text_align=ft.TextAlign.RIGHT, rtl=True),
                            ft.Text(_preview_text(item), size=16, color=t.text_primary, font_family=AR_FONT,
                                    text_align=ft.TextAlign.RIGHT, max_lines=2,
                                    overflow=ft.TextOverflow.ELLIPSIS, rtl=True),
                        ],
                        spacing=4, expand=True, horizontal_alignment=ft.CrossAxisAlignment.START,
                        rtl=True,
                    ),
                    ft.IconButton(icon=ft.Icons.FAVORITE_ROUNDED, icon_color=t.accent,
                                  on_click=lambda e, it=item: _confirm_remove(it, e)),
                ],
                spacing=8, alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.Padding(14, 12, 14, 12), border_radius=16,
            bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface),
            border=ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent)),
            ink=True, on_click=lambda e, it=item: _open_item(it, e),
        )

    _empty_state = ft.Container(
        content=ft.Column(
            [
                ft.Icon(ft.Icons.FAVORITE_BORDER_ROUNDED, color=t.text_muted_on_page, size=48),
                ft.Text("لا توجد عناصر مفضلة بعد", size=16, color=t.text_muted_on_page,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
                ft.Text("اضغط على أيقونة القلب عند أي ذكر أو دعاء لإضافته هنا", size=13,
                        color=ft.Colors.with_opacity(0.7, t.text_muted_on_page), font_family=AR_FONT,
                        text_align=ft.TextAlign.CENTER),
            ],
            spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        alignment=ft.Alignment.CENTER, expand=True, padding=ft.Padding(24, 60, 24, 60),
    )

    body = ft.Container(content=list_view, expand=True)

    def _refresh():
        items = favorites.all()
        if items:
            list_view.controls = [_card(item) for item in items]
            body.content = list_view
        else:
            body.content = _empty_state
        page.update()

    _refresh()

    return ft.View(
        route="/favorites",
        controls=[
            build_top_bar(page, "المفضلة", back_route="/home"),
            body,
            build_nav_bar(page, active="/favorites"),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
