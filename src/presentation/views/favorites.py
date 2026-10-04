"""FavoritesScreen — lists saved dhikr/dua items, opens into the reader."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from domain.dhikr import DhikrSession
from presentation.controls.nav import build_nav_bar, build_top_bar, go
from presentation.controls.dialogs import confirm_dialog
from presentation.controls.list_items import ar_number
from presentation.views.dhikr_reader import FREE_COUNT


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()
    favorites = app.favorites
    list_view = ft.ListView(spacing=22, padding=ft.Padding(16, 18, 16, 88), expand=True)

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

    # Section heading per favorite kind; whole-session favorites (kind None)
    # come from the tap-counted adhkar reader.
    _SECTIONS = {
        "adiya": ("الأدعية", ft.Icons.FRONT_HAND_ROUNDED),
        "ahzab": ("الأحزاب والوظائف", ft.Icons.AUTO_STORIES_ROUNDED),
        "awrad": ("الأوراد", ft.Icons.MENU_BOOK_ROUNDED),
        None: ("الأذكار", ft.Icons.FORMAT_LIST_NUMBERED_RTL_ROUNDED),
    }
    gold = t.accent_on_page

    def _row(item: dict) -> ft.Control:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Text(item.get("label") or item.get("source") or "مفضلة",
                            size=FS.TITLE, color=t.text_on_page, font_family=AR_FONT,
                            text_align=ft.TextAlign.RIGHT, rtl=True, max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS, expand=True),
                    ft.IconButton(icon=ft.Icons.FAVORITE_ROUNDED, icon_color=gold, icon_size=18,
                                  tooltip="إزالة من المفضلة",
                                  on_click=lambda e, it=item: _confirm_remove(it, e)),
                ],
                spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            # Physical sides: right clears the 5px ribbon on the start edge.
            padding=ft.Padding(6, 8, 22, 8),
            ink=True, on_click=lambda e, it=item: _open_item(it, e),
        )

    def _section(kind, items: list[dict]) -> ft.Control:
        name, icon = _SECTIONS.get(kind, _SECTIONS[None])
        rows: list[ft.Control] = []
        for i, item in enumerate(items):
            if i:
                rows.append(ft.Divider(height=1, thickness=1,
                                       color=ft.Colors.with_opacity(0.7, t.border_on_page)))
            rows.append(_row(item))
        return ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(icon, color=gold, size=20),
                        ft.Text(name, size=FS.BODY, weight=ft.FontWeight.BOLD, color=gold,
                                font_family=AR_FONT, rtl=True),
                        ft.Text(ar_number(len(items)), size=FS.SMALL, color=t.text_muted_on_page,
                                font_family=AR_FONT),
                    ],
                    spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                # Panel with a gold ribbon strip on its start edge (right,
                # under RTL); the outer clip rounds the ribbon with the panel.
                ft.Container(
                    content=ft.Stack(
                        [
                            ft.Column(rows, spacing=0, tight=True),
                            ft.Container(width=5, bgcolor=gold, right=0, top=0, bottom=0),
                        ],
                    ),
                    bgcolor=t.panel_card, border_radius=14,
                    border=ft.Border.all(1, t.border_on_page),
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    shadow=ft.BoxShadow(blur_radius=8, spread_radius=0,
                                        color=ft.Colors.with_opacity(0.06, ft.Colors.BLACK),
                                        offset=ft.Offset(0, 2)),
                ),
            ],
            spacing=8, tight=True,
        )

    def _grouped(items: list[dict]) -> list[ft.Control]:
        groups: dict = {}
        for item in items:
            kind = item.get("kind") if item.get("kind") in _SECTIONS else None
            groups.setdefault(kind, []).append(item)
        return [_section(kind, group) for kind, group in groups.items()]

    _empty_state = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Icon(ft.Icons.FAVORITE_BORDER_ROUNDED, color=t.accent_on_page, size=36),
                    width=76, height=76, border_radius=38,
                    bgcolor=ft.Colors.with_opacity(0.10, t.accent_on_page),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.30, t.accent_on_page)),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text("لا توجد عناصر مفضلة بعد", size=FS.TITLE, weight=ft.FontWeight.BOLD,
                        color=t.text_on_page, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
                ft.Text("اضغط على أيقونة القلب عند أي ذكر أو دعاء لإضافته هنا", size=FS.SMALL,
                        color=ft.Colors.with_opacity(0.7, t.text_muted_on_page), font_family=AR_FONT,
                        text_align=ft.TextAlign.CENTER),
            ],
            spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        alignment=ft.Alignment.CENTER, expand=True, padding=ft.Padding(24, 60, 24, 60),
    )

    body = ft.Container(content=list_view, expand=True)

    def _refresh():
        items = favorites.all()
        if items:
            list_view.controls = _grouped(items)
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
