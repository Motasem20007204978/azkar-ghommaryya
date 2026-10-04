"""Shared, theme-aware confirmation dialog — used anywhere the app needs to
ask "are you sure?" (clearing favorites, removing a single favorite, etc.)
so all such prompts share one polished, per-theme design instead of each
screen rolling its own plain AlertDialog.
"""
from __future__ import annotations
import asyncio
import flet as ft

from core import theme
from core.theme import FS, AR_FONT

_DANGER = "#C0392B"


def confirm_dialog(page: ft.Page, *, icon, title: str, message: str,
                    confirm_label: str, on_confirm, cancel_label: str = "إلغاء",
                    danger: bool = True) -> None:
    """Show a centered icon-badge confirmation dialog styled with the
    active theme's *panel* surface (the raised-card family), so it reads as
    a distinct object floating above the page rather than a plain box in
    the page's own background color.
    """
    t = theme.active()
    tint = _DANGER if danger else t.accent_on_page
    border = ft.Colors.with_opacity(0.35, t.border_on_page)

    def _cancel(_=None):
        page.pop_dialog()

    def _confirm(_=None):
        page.pop_dialog()

        async def _run_after_close():
            # Give Flutter's dialog-dismiss animation/navigation a tick to
            # finish before on_confirm() (which may fully rebuild the view,
            # e.g. Settings' theme-clear -> app.rebuild()) tears down the
            # page underneath it — doing that in the same synchronous tick
            # as pop_dialog() left the modal barrier stuck on screen.
            await asyncio.sleep(0.1)
            on_confirm()

        page.run_task(_run_after_close)

    dialog = ft.AlertDialog(
        modal=True,
        bgcolor=t.panel_card,
        shape=ft.RoundedRectangleBorder(radius=24),
        content=ft.Container(
            width=272,
            padding=ft.Padding(2, 6, 2, 0),
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Icon(icon, color=tint, size=26),
                        width=58, height=58, border_radius=29,
                        bgcolor=ft.Colors.with_opacity(0.14, tint),
                        border=ft.Border.all(1, ft.Colors.with_opacity(0.30, tint)),
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Text(title, size=FS.BODY, weight=ft.FontWeight.BOLD, color=t.text_on_page,
                            font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
                    ft.Text(message, size=FS.CAPTION, color=t.text_muted_on_page, font_family=AR_FONT,
                            text_align=ft.TextAlign.CENTER),
                ],
                spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True,
            ),
        ),
        actions=[
            # Plain TextButtons, laid out by AlertDialog's own actions row —
            # not a manually-nested Row/Container of expand=True buttons.
            # That layout (tried in an earlier revision) left the dialog
            # unresponsive; letting Flet size the actions itself is the
            # pattern already proven to work in this app's other dialogs.
            ft.TextButton(
                content=ft.Text(cancel_label, font_family=AR_FONT, size=FS.SMALL,
                                 color=t.text_on_page),
                on_click=_cancel,
                style=ft.ButtonStyle(
                    side=ft.BorderSide(1, border),
                    shape=ft.RoundedRectangleBorder(radius=12),
                    padding=ft.Padding(18, 12, 18, 12),
                ),
            ),
            ft.TextButton(
                content=ft.Text(confirm_label, font_family=AR_FONT, size=FS.SMALL,
                                 color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                on_click=_confirm,
                style=ft.ButtonStyle(
                    bgcolor=tint,
                    shape=ft.RoundedRectangleBorder(radius=12),
                    padding=ft.Padding(18, 12, 18, 12),
                ),
            ),
        ],
        content_padding=ft.Padding(22, 24, 22, 6),
        actions_padding=ft.Padding(22, 0, 22, 20),
        actions_alignment=ft.MainAxisAlignment.CENTER,
    )
    page.show_dialog(dialog)
