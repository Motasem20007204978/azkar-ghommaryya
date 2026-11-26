"""Composite card controls for the Home screen — Flet port of
app/presentation/widgets/cards.py.

Each card is a small class wrapping an ft.Container; call `.control` to get
the Flet control to add to the page, and `.update(...)` to refresh its
displayed values (mirrors the Kivy widgets' `update()` methods so screen
code reads the same way).
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT


class PrayerCard:
    """Green card: time badge · prayer name · countdown · all-prayers strip."""

    def __init__(self, on_change_location=None):
        t = theme.active()
        gold_40 = ft.Colors.with_opacity(0.40, t.accent)

        self._lbl_city = ft.Text("", size=FS.CAPTION, color=ft.Colors.with_opacity(0.85, ft.Colors.WHITE),
                                  font_family=AR_FONT, no_wrap=True, max_lines=1,
                                  overflow=ft.TextOverflow.ELLIPSIS)
        # Tappable footer: current location + "change" link to Settings.
        location_chip = ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.LOCATION_ON_ROUNDED, color=t.accent, size=15),
                    self._lbl_city,
                    ft.Text("·", size=FS.CAPTION, color=ft.Colors.with_opacity(0.4, ft.Colors.WHITE)),
                    ft.Text("تغيير", size=FS.CAPTION, weight=ft.FontWeight.BOLD, color=t.accent,
                            font_family=AR_FONT),
                    ft.Icon(ft.Icons.EDIT_LOCATION_ALT_ROUNDED, color=t.accent, size=15),
                ],
                spacing=5, alignment=ft.MainAxisAlignment.CENTER, tight=True,
            ),
            padding=ft.Padding(12, 5, 12, 5), border_radius=14, ink=True,
            bgcolor=ft.Colors.with_opacity(0.22, ft.Colors.BLACK),
            border=ft.Border.all(1, ft.Colors.with_opacity(0.30, t.accent)),
            on_click=on_change_location,
        )

        self._lbl_time = ft.Text("", size=FS.SMALL, weight=ft.FontWeight.BOLD,
                                  color=ft.Colors.with_opacity(0.95, ft.Colors.WHITE),
                                  font_family=AR_FONT)
        self._lbl_name = ft.Text("", size=40, weight=ft.FontWeight.BOLD,
                                  color=ft.Colors.WHITE, font_family=AR_FONT,
                                  text_align=ft.TextAlign.CENTER)
        self._lbl_cd = ft.Text("", size=FS.SMALL, color="#38E080", font_family=AR_FONT,
                                text_align=ft.TextAlign.CENTER)
        # 2 rows × 3 columns: with 6 entries (5 prayers + sunrise), a single
        # row of equal-flex columns leaves too little width per item on a
        # narrow phone and wraps every label/time onto 2-3 lines. Splitting
        # into two rows gives each cell 3x the width instead.
        self._prayers_area = ft.Column(spacing=6)

        self.control = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text("الصلاة القادمة", size=FS.BODY,
                                    color=ft.Colors.with_opacity(0.45, ft.Colors.WHITE),
                                    font_family=AR_FONT),
                            ft.Container(
                                content=self._lbl_time,
                                bgcolor=ft.Colors.with_opacity(0.32, ft.Colors.BLACK),
                                padding=ft.Padding(10, 3, 10, 3), border_radius=9,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    self._lbl_name,
                    self._lbl_cd,
                    ft.Divider(color=ft.Colors.with_opacity(0.12, ft.Colors.WHITE), height=1),
                    self._prayers_area,
                    ft.Row([location_chip], alignment=ft.MainAxisAlignment.CENTER),
                ],
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=ft.Padding(14, 12, 14, 10), border_radius=22,
            bgcolor=t.surface, border=ft.Border.all(1, gold_40),
        )

    def update(self, prayer_name: str, prayer_time: str, countdown: str,
               all_prayers=None, next_idx: int = 0, location_label: str = ""):
        self._lbl_city.value = location_label
        self._lbl_name.value = prayer_name
        self._lbl_time.value = prayer_time
        self._lbl_cd.value = countdown
        if all_prayers is not None:
            items = [self._prayer_item(p.name, p.time, i == next_idx)
                     for i, p in enumerate(all_prayers)]
            cols = 3
            self._prayers_area.controls = [
                ft.Row(items[i:i + cols], spacing=6)
                for i in range(0, len(items), cols)
            ]

    @staticmethod
    def _prayer_item(name: str, time: str, active: bool) -> ft.Control:
        alpha = 1.0 if active else 0.46
        col = ft.Colors.with_opacity(alpha, ft.Colors.WHITE)
        item = ft.Column(
            [
                ft.Text(name, size=FS.CAPTION, weight=ft.FontWeight.BOLD if active else ft.FontWeight.NORMAL,
                        color=col, font_family=AR_FONT, text_align=ft.TextAlign.CENTER,
                        no_wrap=True),
                ft.Text(time, size=FS.CAPTION, weight=ft.FontWeight.BOLD if active else ft.FontWeight.NORMAL,
                        color=col, font_family=AR_FONT, text_align=ft.TextAlign.CENTER,
                        no_wrap=True),
            ],
            spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        return ft.Container(
            content=item, padding=ft.Padding(4, 6, 4, 6), expand=1,
            bgcolor=ft.Colors.with_opacity(0.35, ft.Colors.BLACK) if active else None,
            border_radius=10,
        )


class WirdCard:
    """Amber card: play button + wird name + gold progress bar + stats."""

    def __init__(self, on_navigate=None):
        t = theme.active()
        gold_40 = ft.Colors.with_opacity(0.40, t.accent)

        self._nav_cb = on_navigate
        self._lbl = ft.Text("", size=FS.HEADING, weight=ft.FontWeight.BOLD,
                             color=ft.Colors.WHITE, font_family=AR_FONT, expand=True,
                             text_align=ft.TextAlign.RIGHT)

        self.control = ft.Container(
            content=ft.Column(
                [
                    ft.Row([ft.Text("ورد اليوم", size=FS.BODY,
                                    color=ft.Colors.with_opacity(0.50, ft.Colors.WHITE),
                                    font_family=AR_FONT)],
                           alignment=ft.MainAxisAlignment.START),
                    ft.Row(
                        [
                            self._lbl,
                            ft.Container(
                                content=ft.IconButton(icon=ft.Icons.PLAY_ARROW,
                                                       icon_color=ft.Colors.WHITE,
                                                       on_click=self._on_nav),
                                bgcolor=ft.Colors.with_opacity(0.35, ft.Colors.BLACK),
                                border_radius=21, width=42, height=42,
                            ),
                        ],
                        spacing=12,
                    ),
                ],
                spacing=8,
            ),
            padding=ft.Padding(16, 12, 16, 12), border_radius=22,
            bgcolor=t.amber, border=ft.Border.all(1, gold_40),
        )

    def update(self, wird_name: str):
        self._lbl.value = wird_name

    def _on_nav(self, _):
        if self._nav_cb:
            self._nav_cb()


class HikmaCard:
    """Dark card: gold heading + wisdom text + attribution."""

    def __init__(self):
        t = theme.active()
        gold_40 = ft.Colors.with_opacity(0.40, t.accent)

        self._lbl_text = ft.Text("", size=FS.BODY, color=t.text_primary, font_family=AR_FONT,
                                  text_align=ft.TextAlign.RIGHT)
        self._lbl_src = ft.Text("", size=FS.SMALL, color=t.text_secondary, font_family=AR_FONT,
                                 text_align=ft.TextAlign.LEFT)

        self.control = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Container(width=3, height=20, bgcolor=t.accent),
                            ft.Text("حكمة اليوم", size=FS.BODY, weight=ft.FontWeight.BOLD,
                                    color=t.accent, font_family=AR_FONT),
                        ],
                        alignment=ft.MainAxisAlignment.START, spacing=8,
                    ),
                    ft.Divider(color=ft.Colors.with_opacity(0.22, t.accent), height=1),
                    self._lbl_text,
                    ft.Row([self._lbl_src], alignment=ft.MainAxisAlignment.END),
                ],
                spacing=8,
            ),
            padding=ft.Padding(18, 14, 18, 14), border_radius=18,
            bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface), border=ft.Border.all(1, gold_40),
        )

    def update(self, text: str, source: str):
        self._lbl_text.value = text
        self._lbl_src.value = source
