"""Checks for an update on startup and, if one exists, shows a dialog whose
only action opens a Google Drive link in the system browser — the user
downloads and installs the APK manually from there. This intentionally
drops in-app download/staging/install-intent handling (no storage
permission, no FileProvider, no install-package permission) at the cost
of one extra manual step for the user; see the module docstring in
__init__.py for the trade-off.

Wired from main.py: fired as a background task right after the first
route is pushed, same pattern as domain.content_sync.
"""
from __future__ import annotations
import asyncio

import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from domain.content_sync import CONTENT_BASE_URL
from updater._version_checker import ReleaseMetadata, VersionChecker

# Served from our own server next to the content JSON
# (domain.content_sync.CONTENT_BASE_URL), shaped like:
#   {"latest_version_code": 2003, "latest_version_name": "1.1.0",
#    "drive_url": "https://drive.google.com/file/d/<FILE_ID>/view",
#    "force_update": false, "release_notes": "..."}
UPDATE_CONFIG_URL = f"{CONTENT_BASE_URL}/update.json"

# 1.0.0 was signed with a different certificate, so Android refuses to install
# a newer APK over it.
REINSTALL_NOTE = "احذف التطبيق من هاتفك أولاً، ثم ثبّت النسخة الجديدة."


class UpdateController:
    def __init__(self, page: ft.Page, config_url: str = UPDATE_CONFIG_URL) -> None:
        self._page = page
        self._checker = VersionChecker(config_url)
        self._dismissed = asyncio.Event()

    async def check_and_prompt(self) -> None:
        """Never raises — a missing network, a bad config URL, or malformed
        JSON all just mean "no update prompt this time" (same convention as
        domain.content_sync.sync_all)."""
        try:
            local_version = self._checker.get_local_version()
            metadata = await self._checker.fetch_metadata()
        except Exception:
            return

        if not self._checker.is_update_available(local_version, metadata):
            return

        await self._show_update_dialog(local_version, metadata)
        if metadata.force_update:
            # Block the caller until the dialog is actually dismissed, so
            # main.py can await this before letting the user into the app.
            await self._dismissed.wait()

    async def _show_update_dialog(self, local_version: str, meta: ReleaseMetadata) -> None:
        t = theme.active()
        tint = t.accent_on_page
        border = ft.Colors.with_opacity(0.35, t.border_on_page)

        def _version_chip(label: str, version: str, highlight: bool) -> ft.Control:
            return ft.Container(
                content=ft.Column(
                    [
                        ft.Text(label, size=FS.CAPTION, color=t.text_muted_on_page, font_family=AR_FONT),
                        ft.Text(version, size=FS.TITLE, weight=ft.FontWeight.BOLD,
                                color=tint if highlight else t.text_on_page,
                                font_family=AR_FONT, rtl=False),
                    ],
                    spacing=0, tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding(14, 8, 14, 8), border_radius=14,
                bgcolor=ft.Colors.with_opacity(0.12 if highlight else 0.05,
                                               tint if highlight else t.text_on_page),
                border=ft.Border.all(1, ft.Colors.with_opacity(0.40, tint) if highlight else border),
            )

        content = [
            ft.Container(
                content=ft.Icon(ft.Icons.SYSTEM_UPDATE_ROUNDED, color=tint, size=28),
                width=60, height=60, border_radius=30,
                bgcolor=ft.Colors.with_opacity(0.14, tint),
                border=ft.Border.all(1, ft.Colors.with_opacity(0.30, tint)),
                alignment=ft.Alignment.CENTER,
            ),
            ft.Text("تحديث جديد متاح", size=FS.HEADING, weight=ft.FontWeight.BOLD,
                    color=t.text_on_page, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            # page.rtl lays this out right-to-left (current on the right);
            # ARROW_FORWARD is mirrored under RTL so it points at the new one.
            ft.Row(
                [
                    _version_chip("الحالي", local_version, highlight=False),
                    ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, color=t.text_muted_on_page, size=20),
                    _version_chip("الجديد", meta.latest_version_name, highlight=True),
                ],
                spacing=10, alignment=ft.MainAxisAlignment.CENTER, tight=True,
            ),
        ]
        if meta.release_notes:
            content.append(
                ft.Text(meta.release_notes, size=FS.BODY, color=t.text_on_page, font_family=AR_FONT,
                        text_align=ft.TextAlign.CENTER, style=ft.TextStyle(height=1.6))
            )
        if local_version == "1.0.0":
            content.append(
                ft.Text(REINSTALL_NOTE, size=FS.BODY, weight=ft.FontWeight.BOLD, color=tint,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER,
                        style=ft.TextStyle(height=1.6))
            )
        content.append(
            ft.Text(
                "سيتم فتح رابط التحميل في المتصفح. بعد التحميل، افتح الملف "
                "من قائمة التنزيلات لتثبيته يدويًا.",
                size=FS.SMALL, color=t.text_muted_on_page, font_family=AR_FONT,
                text_align=ft.TextAlign.CENTER, style=ft.TextStyle(height=1.5),
            )
        )

        update_btn = ft.TextButton(
            content=ft.Text("تحديث", font_family=AR_FONT, size=FS.BODY,
                             color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
            on_click=lambda e: self._page.run_task(self._open_drive, meta),
            style=ft.ButtonStyle(
                bgcolor=tint,
                shape=ft.RoundedRectangleBorder(radius=12),
                padding=ft.Padding(24, 12, 24, 12),
            ),
        )
        actions = []
        if meta.force_update:
            # Sole button goes in the body, not `actions`: when actions don't
            # fit one row (narrow phone / large font scale) Flutter stacks
            # them end-aligned, ignoring actions_alignment. The Column
            # centres it at any width.
            update_btn.width = 180
            content.append(update_btn)
        else:
            actions.append(update_btn)
            actions.append(
                ft.TextButton(
                    content=ft.Text("لاحقاً", font_family=AR_FONT, size=FS.BODY,
                                     color=t.text_on_page),
                    on_click=lambda e: self._close_dialog(),
                    style=ft.ButtonStyle(
                        side=ft.BorderSide(1, border),
                        shape=ft.RoundedRectangleBorder(radius=12),
                        padding=ft.Padding(20, 12, 20, 12),
                    ),
                )
            )

        dialog = ft.AlertDialog(
            modal=True,
            # Long release notes must scroll instead of overflowing the buttons.
            scrollable=True,
            # Dialogs render in an overlay that doesn't inherit page.rtl.
            rtl=True,
            bgcolor=t.panel_card,
            shape=ft.RoundedRectangleBorder(radius=24),
            content=ft.Container(
                width=290,
                content=ft.Column(
                    content, spacing=12, tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ),
            actions=actions,
            content_padding=ft.Padding(22, 24, 22, 20 if meta.force_update else 8),
            actions_padding=ft.Padding(22, 4, 22, 20),
            actions_alignment=ft.MainAxisAlignment.CENTER,
        )
        self._page.show_dialog(dialog)
        self._page.update()

    async def _open_drive(self, meta: ReleaseMetadata) -> None:
        # The ENTIRE "download" step from the app's point of view — Drive's
        # own share page (opened in the OS browser/Drive app) handles the
        # actual download and its own progress UI; the app never touches
        # the APK file. The dialog stays open either way (optional or
        # force) after this — only "لاحقاً" (later, optional-only) closes
        # it, so the user can come back to it after installing.
        await ft.UrlLauncher().launch_url(meta.drive_url)

    def _close_dialog(self) -> None:
        self._page.pop_dialog()
        self._dismissed.set()
