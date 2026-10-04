"""AzkarMenuScreen — list of الأذكار sections: morning/evening and each
obligatory prayer's مُعَقِّبَات wird — all tap-counted DhikrSession cards with
a progress bar.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from presentation.controls.nav import build_top_bar, go

_ITEMS = [
    ("أَذْكَارُ الصَّبَاحِ", "azkar_sabah_session", ft.Icons.WB_SUNNY_ROUNDED),
    ("أَذْكَارُ الْمَسَاءِ", "azkar_masaa_session", ft.Icons.NIGHTLIGHT_ROUND),
    ("مُعَقِّبَاتُ صَلَاةِ الصُّبْحِ", "muaqqibat_fajr_session", ft.Icons.WB_TWILIGHT_ROUNDED),
    ("مُعَقِّبَاتُ صَلَاةِ الظُّهْرِ", "muaqqibat_dhuhr_session", ft.Icons.LIGHT_MODE_ROUNDED),
    ("مُعَقِّبَاتُ صَلَاةِ العَصْرِ", "muaqqibat_asr_session", ft.Icons.WB_CLOUDY_ROUNDED),
    ("مُعَقِّبَاتُ صَلَاةِ المَغْرِبِ", "muaqqibat_maghrib_session", ft.Icons.NIGHTS_STAY_ROUNDED),
    ("مُعَقِّبَاتُ صَلَاةِ الْعِشَاءِ", "muaqqibat_isha_session", ft.Icons.BEDTIME_ROUNDED),
]


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _open(title: str, session_attr: str, _=None):
        app.pending_reader = (getattr(app, session_attr), title, "/azkar_menu")
        go(page, "/reader")

    def _row(icon, title: str) -> ft.Control:
        return ft.Row(
            [
                ft.Container(
                    content=ft.Icon(icon, color=t.surface, size=20),
                    width=40, height=40, border_radius=20, bgcolor=t.accent,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(title, size=FS.BODY, weight=ft.FontWeight.BOLD,
                         color=t.text_primary, font_family=AR_FONT,
                         text_align=ft.TextAlign.RIGHT, expand=True, rtl=True),
                ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color=t.accent, size=20),
            ],
            spacing=12, alignment=ft.MainAxisAlignment.START,
        )

    _CARD_STYLE = dict(
        padding=ft.Padding(16, 14, 16, 14), border_radius=20,
        bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.WHITE),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.14, t.accent)),
        shadow=ft.BoxShadow(blur_radius=10, spread_radius=0,
                             color=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
                             offset=ft.Offset(0, 3)),
    )

    def _card(title: str, session_attr: str, icon) -> ft.Control:
        session = getattr(app, session_attr)
        return ft.Container(
            content=ft.Column(
                [
                    _row(icon, title),
                    ft.ProgressBar(value=session.overall_fraction, color=t.accent,
                                    bgcolor=ft.Colors.with_opacity(0.15, t.accent),
                                    border_radius=6, height=6),
                ],
                spacing=12,
            ),
            ink=True, on_click=lambda e, ti=title, sa=session_attr: _open(ti, sa, e),
            **_CARD_STYLE,
        )

    body = ft.ListView(
        [_card(title, attr, icon) for title, attr, icon in _ITEMS],
        spacing=16, padding=ft.Padding(14, 12, 14, 24), expand=True,
    )

    return ft.View(
        route="/azkar_menu",
        controls=[
            build_top_bar(page, "الأَذْكَارُ", back_route="/home"),
            body,
        ],
        padding=0,
        bgcolor=t.surface,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
