"""Composite card controls for the Home screen — Flet port of
app/presentation/widgets/cards.py.

Each card is a small class wrapping an ft.Container; call `.control` to get
the Flet control to add to the page, and `.update(...)` to refresh its
displayed values (mirrors the Kivy widgets' `update()` methods so screen
code reads the same way).
"""
from __future__ import annotations
import flet as ft

from flet_app.core.theme import GOLD, TEXT_LT, TEXT_DIM, AMBER_BG, AR_FONT

_GOLD_40 = ft.Colors.with_opacity(0.40, GOLD)
_GREEN_BG = "#123817"


class PrayerCard:
    """Green card: time badge · prayer name · countdown · all-prayers strip."""

    def __init__(self):
        self._lbl_time = ft.Text("", size=15, weight=ft.FontWeight.BOLD,
                                  color=ft.Colors.with_opacity(0.95, ft.Colors.WHITE),
                                  font_family=AR_FONT)
        self._lbl_name = ft.Text("", size=40, weight=ft.FontWeight.BOLD,
                                  color=ft.Colors.WHITE, font_family=AR_FONT,
                                  text_align=ft.TextAlign.CENTER)
        self._lbl_cd = ft.Text("", size=15, color="#38E080", font_family=AR_FONT,
                                text_align=ft.TextAlign.CENTER)
        self._prayers_row = ft.Row(spacing=2)

        self.control = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text("الصلاة القادمة", size=16,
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
                    self._prayers_row,
                ],
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=ft.Padding(14, 12, 14, 10), border_radius=22,
            bgcolor=_GREEN_BG, border=ft.Border.all(1, _GOLD_40),
        )

    def update(self, prayer_name: str, prayer_time: str, countdown: str,
               all_prayers=None, next_idx: int = 0):
        self._lbl_name.value = prayer_name
        self._lbl_time.value = prayer_time
        self._lbl_cd.value = countdown
        if all_prayers is not None:
            n = len(all_prayers)
            self._prayers_row.controls = [
                self._prayer_item(p.name, p.time, i == next_idx)
                for i, p in enumerate(all_prayers)
            ]

    @staticmethod
    def _prayer_item(name: str, time: str, active: bool) -> ft.Control:
        alpha = 1.0 if active else 0.46
        col = ft.Colors.with_opacity(alpha, ft.Colors.WHITE)
        item = ft.Column(
            [
                ft.Text(name, size=14, weight=ft.FontWeight.BOLD if active else ft.FontWeight.NORMAL,
                        color=col, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
                ft.Text(time, size=14, weight=ft.FontWeight.BOLD if active else ft.FontWeight.NORMAL,
                        color=col, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ],
            spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        return ft.Container(
            content=item, padding=ft.Padding(2, 5, 2, 5), expand=1,
            bgcolor=ft.Colors.with_opacity(0.90, "#003318") if active else None,
            border_radius=10,
        )


class WirdCard:
    """Amber card: play button + wird name + gold progress bar + stats."""

    def __init__(self, on_navigate=None):
        self._nav_cb = on_navigate
        self._lbl = ft.Text("", size=20, weight=ft.FontWeight.BOLD,
                             color=ft.Colors.WHITE, font_family=AR_FONT, expand=True,
                             text_align=ft.TextAlign.RIGHT)
        self._bar = ft.ProgressBar(value=0.0, bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.WHITE),
                                    color=GOLD, bar_height=5, border_radius=3)
        self._lbl_pct = ft.Text("مكتمل 0٪", size=14, color=GOLD, font_family=AR_FONT)
        self._lbl_items = ft.Text("0 / 0 أجزاء", size=14,
                                   color=ft.Colors.with_opacity(0.60, ft.Colors.WHITE),
                                   font_family=AR_FONT)

        self.control = ft.Container(
            content=ft.Column(
                [
                    ft.Row([ft.Text("ورد اليوم", size=16,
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
                    ft.Container(content=self._bar, scale=ft.Scale(scale_x=-1, scale_y=1)),
                    ft.Row([self._lbl_pct, ft.Container(expand=True), self._lbl_items]),
                ],
                spacing=8,
            ),
            padding=ft.Padding(16, 12, 16, 12), border_radius=22,
            bgcolor=AMBER_BG, border=ft.Border.all(1, _GOLD_40),
        )

    def update(self, wird_name: str, fraction: float, done_items: int = 0, total: int = 0):
        self._lbl.value = wird_name
        self._bar.value = fraction
        self._lbl_pct.value = f"مكتمل {int(fraction * 100)}٪"
        self._lbl_items.value = f"{done_items} / {total} أجزاء"

    def _on_nav(self, _):
        if self._nav_cb:
            self._nav_cb()


class HikmaCard:
    """Dark card: gold heading + wisdom text + attribution."""

    def __init__(self):
        self._lbl_text = ft.Text("", size=16, color=TEXT_LT, font_family=AR_FONT,
                                  text_align=ft.TextAlign.RIGHT)
        self._lbl_src = ft.Text("", size=14, color=TEXT_DIM, font_family=AR_FONT,
                                 text_align=ft.TextAlign.LEFT)

        self.control = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Container(width=3, height=20, bgcolor=GOLD),
                            ft.Text("حكمة اليوم", size=16, weight=ft.FontWeight.BOLD,
                                    color=GOLD, font_family=AR_FONT),
                        ],
                        alignment=ft.MainAxisAlignment.START, spacing=8,
                    ),
                    ft.Divider(color=ft.Colors.with_opacity(0.22, GOLD), height=1),
                    self._lbl_text,
                    ft.Row([self._lbl_src], alignment=ft.MainAxisAlignment.END),
                ],
                spacing=8,
            ),
            padding=ft.Padding(18, 14, 18, 14), border_radius=18,
            bgcolor=ft.Colors.with_opacity(0.90, "#123817"), border=ft.Border.all(1, _GOLD_40),
        )

    def update(self, text: str, source: str):
        self._lbl_text.value = text
        self._lbl_src.value = source
