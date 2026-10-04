"""SettingsScreen — appearance, data management, and about sections."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, THEMES, AR_FONT
from core.app_info import APP_NAME, APP_VERSION, APP_TAGLINE
from presentation.controls.nav import build_nav_bar, build_top_bar
from presentation.controls.dialogs import confirm_dialog


def _section(t, title: str, children: list[ft.Control]) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(width=3, height=20, bgcolor=t.accent),
                        ft.Text(title, size=FS.BODY, weight=ft.FontWeight.BOLD, color=t.accent,
                                font_family=AR_FONT),
                    ],
                    alignment=ft.MainAxisAlignment.START, spacing=8,
                ),
                ft.Divider(color=ft.Colors.with_opacity(0.22, t.accent), height=1),
                *children,
            ],
            spacing=10,
        ),
        padding=ft.Padding(18, 14, 18, 14), border_radius=18,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent)),
    )


def _theme_swatch(t, entry, selected: bool, on_click) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    width=48, height=48, border_radius=24, bgcolor=entry.surface,
                    border=ft.Border.all(3 if selected else 1,
                                          t.accent if selected else ft.Colors.with_opacity(0.30, t.text_primary)),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(ft.Icons.CHECK_ROUNDED, color=entry.text_primary, size=20)
                    if selected else None,
                ),
                ft.Text(entry.label, size=FS.CAPTION, color=t.text_primary if selected else t.text_secondary,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ],
            spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        ink=True, on_click=on_click, padding=ft.Padding(4, 4, 4, 4), border_radius=12,
    )


def _row(t, icon, label: str, on_click=None) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon, color=t.accent, size=20),
                ft.Text(label, size=FS.SMALL, color=t.text_primary, font_family=AR_FONT, expand=True,
                        text_align=ft.TextAlign.RIGHT),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        padding=ft.Padding(4, 8, 4, 8), border_radius=10, ink=on_click is not None,
        on_click=on_click,
    )


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _select_theme(theme_id: str, _=None):
        if theme_id == theme.get_active_id():
            return
        theme.set_active_id(theme_id)
        app.theme_repo.set_active_id(theme_id)
        app.rebuild()

    def _clear_favorites():
        app.favorites.clear_all()
        app.rebuild()

    def _confirm_clear_favorites(_=None):
        confirm_dialog(
            page,
            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
            title="مسح المفضلة",
            message="سيتم حذف جميع عناصر المفضلة نهائيًا، هل تريد المتابعة؟",
            confirm_label="مسح الكل",
            on_confirm=_clear_favorites,
        )

    appearance_section = _section(t, "المظهر", [
        ft.Text("اختر المظهر الذي يناسبك، يتم تطبيقه فورًا", size=FS.CAPTION, color=t.text_secondary,
                font_family=AR_FONT, text_align=ft.TextAlign.RIGHT),
        ft.Row(
            [
                _theme_swatch(t, entry, entry.id == t.id,
                              on_click=(lambda e, tid=entry.id: _select_theme(tid, e)))
                for entry in THEMES.values()
            ],
            spacing=18, alignment=ft.MainAxisAlignment.CENTER,
        ),
    ])

    data_section = _section(t, "البيانات", [
        _row(t, ft.Icons.DELETE_OUTLINE_ROUNDED, "مسح المفضلة", on_click=_confirm_clear_favorites),
    ])

    _icon_glow = ft.Stack(
        [
            ft.Container(width=108, height=108, border_radius=54,
                         bgcolor=ft.Colors.with_opacity(0.07, t.accent),
                         alignment=ft.Alignment.CENTER),
            ft.Container(width=88, height=88, border_radius=44,
                         bgcolor=ft.Colors.with_opacity(0.10, t.accent),
                         alignment=ft.Alignment.CENTER),
            ft.Container(
                content=ft.Icon(ft.Icons.MOSQUE_ROUNDED, color=t.accent, size=34),
                width=72, height=72, border_radius=36,
                bgcolor=ft.Colors.with_opacity(0.16, t.accent),
                border=ft.Border.all(1.4, ft.Colors.with_opacity(0.45, t.accent)),
                alignment=ft.Alignment.CENTER,
            ),
        ],
        width=108, height=108, alignment=ft.Alignment.CENTER,
    )

    about_section = ft.Container(
        content=ft.Column(
            [
                ft.Column(
                    [
                        _icon_glow,
                        ft.Row(
                            [
                                ft.Text(APP_NAME, size=FS.TITLE, weight=ft.FontWeight.BOLD,
                                        color=t.text_primary, font_family=AR_FONT),
                                ft.Container(
                                    content=ft.Text(f"الإصدار {APP_VERSION}", size=FS.CAPTION,
                                                     weight=ft.FontWeight.BOLD, color=t.accent,
                                                     font_family=AR_FONT),
                                    padding=ft.Padding(10, 2, 10, 2), border_radius=20,
                                    bgcolor=ft.Colors.with_opacity(0.14, t.accent),
                                ),
                            ],
                            spacing=8, alignment=ft.MainAxisAlignment.CENTER,
                        ),
                        ft.Text(APP_TAGLINE, size=FS.CAPTION, color=t.text_secondary, font_family=AR_FONT,
                                text_align=ft.TextAlign.CENTER),
                    ],
                    spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Divider(color=ft.Colors.with_opacity(0.14, ft.Colors.WHITE), height=1),
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.FORMAT_QUOTE_ROUNDED, size=22,
                                    color=ft.Colors.with_opacity(0.55, t.accent)),
                            ft.Text("أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ", size=FS.SMALL,
                                    weight=ft.FontWeight.BOLD, color=t.text_primary,
                                    font_family=AR_FONT, text_align=ft.TextAlign.RIGHT,
                                    expand=True),
                        ],
                        spacing=10,
                    ),
                    padding=ft.Padding(14, 12, 14, 12), border_radius=14,
                    bgcolor=ft.Colors.with_opacity(0.06, ft.Colors.WHITE),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.16, t.accent)),
                ),
            ],
            spacing=18,
        ),
        padding=ft.Padding(20, 22, 20, 20), border_radius=18,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent)),
    )

    # Personalization first (most-used), identity/about in the middle,
    # the destructive data-clearing action last so it isn't the first
    # thing competing for attention on the screen.
    body = ft.ListView(
        [appearance_section, about_section, data_section],
        spacing=14, padding=ft.Padding(14, 12, 14, 24), expand=True,
    )

    return ft.View(
        route="/settings",
        controls=[
            build_top_bar(page, "الإعدادات", back_route="/home"),
            body,
            build_nav_bar(page, active="/settings"),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
