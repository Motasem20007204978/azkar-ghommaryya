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

    def _open_item(item: dict, _=None):
        session = DhikrSession([{"text": item["text"], "count": FREE_COUNT}])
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

    def _card(item: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text(item.get("label") or item.get("source") or "مفضلة",
                                    size=13, color=t.accent, weight=ft.FontWeight.BOLD,
                                    font_family=AR_FONT, text_align=ft.TextAlign.RIGHT, rtl=True),
                            ft.Text(item["text"], size=16, color=t.text_primary, font_family=AR_FONT,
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
