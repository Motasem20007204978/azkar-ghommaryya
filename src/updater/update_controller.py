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
from core.theme import AR_FONT
from updater._version_checker import ReleaseMetadata, VersionChecker

# Fill in after creating the gist: raw URL with no commit SHA (same
# convention as domain.content_sync.GIST_URLS), serving JSON shaped like:
#   {"latest_version_code": 2, "latest_version_name": "1.0.1",
#    "drive_url": "https://drive.google.com/file/d/<FILE_ID>/view",
#    "force_update": false, "release_notes": "..."}
UPDATE_CONFIG_URL = "https://gist.githubusercontent.com/Motasem20007204978/7a6dbab383dae018742d73880447831f/raw/"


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
        actions = []
        if not meta.force_update:
            actions.append(
                ft.TextButton(
                    content=ft.Text("لاحقاً", font_family=AR_FONT, size=14,
                                     color=t.text_on_page),
                    on_click=lambda e: self._close_dialog(),
                )
            )
        actions.append(
            ft.TextButton(
                content=ft.Text("تحميل من Google Drive", font_family=AR_FONT, size=14,
                                 color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                on_click=lambda e: self._page.run_task(self._open_drive, meta),
                style=ft.ButtonStyle(
                    bgcolor=t.accent_on_page,
                    shape=ft.RoundedRectangleBorder(radius=12),
                    padding=ft.Padding(18, 12, 18, 12),
                ),
            )
        )

        dialog = ft.AlertDialog(
            modal=True,
            bgcolor=t.panel_card,
            shape=ft.RoundedRectangleBorder(radius=24),
            title=ft.Text("تحديث متاح", font_family=AR_FONT, weight=ft.FontWeight.BOLD,
                           color=t.text_on_page, text_align=ft.TextAlign.CENTER),
            content=ft.Column(
                [
                    ft.Text(f"{local_version} → {meta.latest_version_name}",
                             font_family=AR_FONT, size=14, color=t.text_on_page,
                             text_align=ft.TextAlign.CENTER),
                    ft.Text(meta.release_notes, font_family=AR_FONT, size=13,
                             color=t.text_muted_on_page, text_align=ft.TextAlign.CENTER),
                    ft.Text(
                        "سيتم فتح رابط التحميل في المتصفح. بعد التحميل، افتح الملف "
                        "من قائمة التنزيلات لتثبيته يدويًا.",
                        font_family=AR_FONT, size=12, color=t.text_muted_on_page,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True,
            ),
            actions=actions,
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
