"""UpdateRequiredScreen — replaces every screen while a required update is
pending (see updater.forced_update). No navigation: system back closes the
app.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT


def build(page: ft.Page, meta) -> ft.View:
    t = theme.active()
    gold = t.accent_on_page

    async def _open(_=None):
        await ft.UrlLauncher().launch_url(meta.drive_url)

    def _line(value: str, size: int, color: str, bold: bool = False) -> ft.Control:
        return ft.Text(value, size=size, color=color, font_family=AR_FONT,
                       weight=ft.FontWeight.BOLD if bold else None,
                       text_align=ft.TextAlign.CENTER, style=ft.TextStyle(height=1.6))

    content: list[ft.Control] = [
        ft.Icon(ft.Icons.SYSTEM_UPDATE_ROUNDED, color=gold, size=56),
        _line("يلزم تحديث التطبيق", FS.HEADING, t.text_on_page, bold=True),
        _line(f"الإصدار {meta.latest_version_name}", FS.TITLE, gold, bold=True),
    ]
    if meta.release_notes:
        content.append(_line(meta.release_notes, FS.BODY, t.text_on_page))
    content += [
        ft.TextButton(
            content=ft.Text("تحديث", font_family=AR_FONT, size=FS.BODY,
                            color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
            on_click=_open, width=180,
            style=ft.ButtonStyle(bgcolor=gold, shape=ft.RoundedRectangleBorder(radius=12),
                                 padding=ft.Padding(24, 12, 24, 12)),
        ),
        _line("سيتم فتح رابط التحميل في المتصفح. بعد التحميل، افتح الملف "
              "من قائمة التنزيلات لتثبيته يدويًا.", FS.SMALL, t.text_muted_on_page),
    ]

    return ft.View(
        route=page.route,
        controls=[
            ft.Container(
                content=ft.Column(content, spacing=16, scroll=ft.ScrollMode.AUTO,
                                  alignment=ft.MainAxisAlignment.CENTER,
                                  horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=ft.Padding(28, 24, 28, 24), alignment=ft.Alignment.CENTER, expand=True,
            )
        ],
        padding=0,
        bgcolor=t.page_bg,
    )
