"""Shared building blocks for the title-only content lists (الأدعية,
الأحزاب): a centred section header and a numbered entry card, so both
screens share one design instead of each rolling its own card.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT

_AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def ar_number(n: int) -> str:
    return str(n).translate(_AR_DIGITS)


def section_header(icon, subtitle: str) -> ft.Control:
    """Icon badge + one-line description shown above the list."""
    t = theme.active()
    return ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Icon(icon, color=t.accent, size=28),
                    width=60, height=60, border_radius=30,
                    bgcolor=ft.Colors.with_opacity(0.12, t.accent),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.35, t.accent)),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(subtitle, size=FS.SMALL, color=t.text_secondary, font_family=AR_FONT,
                        text_align=ft.TextAlign.CENTER, rtl=True),
            ],
            spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        alignment=ft.Alignment.CENTER, padding=ft.Padding(0, 8, 0, 6),
    )


def numbered_entry(index: int, title: str, on_click) -> ft.Control:
    """Card: gold number medallion · title (wraps to two lines) · chevron."""
    t = theme.active()
    return ft.Container(
        content=ft.Row(
            [
                ft.Container(
                    content=ft.Text(ar_number(index), size=FS.BODY, weight=ft.FontWeight.BOLD,
                                    color=t.accent, font_family=AR_FONT),
                    width=40, height=40, border_radius=20,
                    bgcolor=ft.Colors.with_opacity(0.12, t.accent),
                    border=ft.Border.all(1.2, ft.Colors.with_opacity(0.55, t.accent)),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(title, size=FS.TITLE, weight=ft.FontWeight.BOLD, color=t.text_primary,
                        font_family=AR_FONT, text_align=ft.TextAlign.RIGHT, rtl=True,
                        max_lines=2, overflow=ft.TextOverflow.ELLIPSIS, expand=True),
                ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED,
                        color=ft.Colors.with_opacity(0.75, t.accent), size=22),
            ],
            spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding(14, 14, 14, 14), border_radius=18,
        bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.16, t.accent)),
        shadow=ft.BoxShadow(blur_radius=10, spread_radius=0,
                            color=ft.Colors.with_opacity(0.18, ft.Colors.BLACK),
                            offset=ft.Offset(0, 3)),
        ink=True, on_click=on_click,
    )
