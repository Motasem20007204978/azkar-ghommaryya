"""Prayer-times location UI: the Settings status card (current location + two
actions) and the themed city-picker dialog. Styled like the rest of the app —
gold-accent medallions, rounded cards, the panel-surface dialog.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from domain.city_search import search as search_cities


def _medallion(icon, t, size: int = 46) -> ft.Control:
    return ft.Container(
        content=ft.Icon(icon, color=t.accent, size=size * 0.5),
        width=size, height=size, border_radius=size / 2,
        bgcolor=ft.Colors.with_opacity(0.14, t.accent),
        border=ft.Border.all(1.2, ft.Colors.with_opacity(0.50, t.accent)),
        alignment=ft.Alignment.CENTER,
    )


def _action_button(t, icon, label: str, on_click, *, primary: bool) -> ft.Control:
    fg = t.surface if primary else t.accent
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon, color=fg, size=18),
                ft.Text(label, size=FS.CAPTION, weight=ft.FontWeight.BOLD, color=fg,
                        font_family=AR_FONT, no_wrap=True),
            ],
            spacing=6, alignment=ft.MainAxisAlignment.CENTER,
        ),
        expand=True, padding=ft.Padding(8, 11, 8, 11), border_radius=14,
        bgcolor=t.accent if primary else ft.Colors.with_opacity(0.08, t.accent),
        border=None if primary else ft.Border.all(1, ft.Colors.with_opacity(0.45, t.accent)),
        ink=True, on_click=on_click,
    )


def location_card(t, location, on_detect, on_pick) -> ft.Control:
    """Current-location banner + [auto-detect] [choose city] buttons."""
    icon = ft.Icons.MY_LOCATION_ROUNDED if location.gps else ft.Icons.LOCATION_ON_ROUNDED
    how = "محدد تلقائيًا عبر GPS" if location.gps else "مدينة مختارة"
    banner = ft.Container(
        content=ft.Row(
            [
                _medallion(icon, t),
                ft.Column(
                    [
                        ft.Text(location.label, size=FS.BODY, weight=ft.FontWeight.BOLD,
                                color=t.text_primary, font_family=AR_FONT, rtl=True,
                                max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(how, size=FS.CAPTION, color=t.text_secondary,
                                font_family=AR_FONT, rtl=True),
                    ],
                    spacing=2, expand=True, horizontal_alignment=ft.CrossAxisAlignment.START,
                ),
            ],
            spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding(12, 10, 12, 10), border_radius=16,
        bgcolor=ft.Colors.with_opacity(0.06, ft.Colors.WHITE),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.16, t.accent)),
    )
    buttons = ft.Row(
        [
            _action_button(t, ft.Icons.MY_LOCATION_ROUNDED, "تحديد تلقائي", on_detect, primary=True),
            _action_button(t, ft.Icons.LOCATION_CITY_ROUNDED, "اختيار مدينة", on_pick, primary=False),
        ],
        spacing=10,
    )
    return ft.Column([banner, buttons], spacing=12)


def city_picker_dialog(page: ft.Page, cities, selected_id: str, on_pick) -> None:
    """Searchable city list on the panel surface; the current city is ticked."""
    t = theme.active()
    muted = t.text_muted_on_page
    border = ft.Colors.with_opacity(0.35, t.border_on_page)
    results = ft.ListView(spacing=6, height=300)

    def _row(c) -> ft.Control:
        selected = c.id == selected_id
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED if selected else ft.Icons.LOCATION_ON_OUTLINED,
                            color=t.accent_on_page if selected else muted, size=20),
                    ft.Column(
                        [
                            ft.Text(c.name, size=FS.SMALL,
                                    weight=ft.FontWeight.BOLD if selected else None,
                                    color=t.text_on_page, font_family=AR_FONT, rtl=True),
                            *([ft.Text(c.country, size=FS.CAPTION, color=muted,
                                       font_family=AR_FONT, rtl=True)] if c.country else []),
                        ],
                        spacing=0, expand=True, horizontal_alignment=ft.CrossAxisAlignment.START,
                    ),
                ],
                spacing=10,
            ),
            padding=ft.Padding(12, 11, 12, 11), border_radius=12, ink=True,
            bgcolor=ft.Colors.with_opacity(0.10, t.accent_on_page) if selected else None,
            border=ft.Border.all(1, ft.Colors.with_opacity(0.45, t.accent_on_page)) if selected
            else ft.Border.all(1, border),
            on_click=lambda _, cid=c.id: on_pick(cid),
        )

    def _fill(query: str = ""):
        rows = [_row(c) for c in search_cities(cities, query)]
        results.controls = rows or [
            ft.Container(
                content=ft.Text("لا توجد نتائج", size=FS.SMALL, color=muted, font_family=AR_FONT,
                                text_align=ft.TextAlign.CENTER),
                alignment=ft.Alignment.CENTER, padding=ft.Padding(0, 40, 0, 0),
            )
        ]

    _fill()

    def _on_search(e):
        _fill(e.control.value or "")
        results.update()

    search = ft.TextField(
        hint_text="ابحث بالمدينة أو الدولة", rtl=True, text_align=ft.TextAlign.RIGHT, dense=True,
        prefix_icon=ft.Icons.SEARCH_ROUNDED, border_radius=14,
        border_color=border, focused_border_color=t.accent_on_page,
        hint_style=ft.TextStyle(font_family=AR_FONT, color=muted),
        text_style=ft.TextStyle(font_family=AR_FONT, color=t.text_on_page, size=FS.SMALL),
        on_change=_on_search,
    )
    header = ft.Row(
        [
            ft.Container(
                content=ft.Icon(ft.Icons.LOCATION_CITY_ROUNDED, color=t.accent_on_page, size=22),
                width=44, height=44, border_radius=22,
                bgcolor=ft.Colors.with_opacity(0.14, t.accent_on_page),
                border=ft.Border.all(1, ft.Colors.with_opacity(0.30, t.accent_on_page)),
                alignment=ft.Alignment.CENTER,
            ),
            ft.Text("اختيار المدينة", size=FS.BODY, weight=ft.FontWeight.BOLD,
                    color=t.text_on_page, font_family=AR_FONT, rtl=True, expand=True),
        ],
        spacing=12,
    )
    page.show_dialog(ft.AlertDialog(
        rtl=True, bgcolor=t.panel_card, shape=ft.RoundedRectangleBorder(radius=24),
        content=ft.Container(
            width=300,
            content=ft.Column([header, search, results], spacing=12, tight=True),
        ),
        actions=[ft.TextButton(
            content=ft.Text("إلغاء", font_family=AR_FONT, size=FS.SMALL, color=t.text_on_page),
            on_click=lambda _: page.pop_dialog(),
            style=ft.ButtonStyle(side=ft.BorderSide(1, border),
                                 shape=ft.RoundedRectangleBorder(radius=12)),
        )],
        actions_alignment=ft.MainAxisAlignment.CENTER,
    ))
