"""Generic dhikr/wird reader — tap-to-count screen for any DhikrSession.

Consumed via `app.pending_reader = (session, title, back_route)`, set by the
caller right before navigating to "/reader" — used by Home's wird play
button and by Favorites (see home.py / favorites.py). A single-item session
with a very large count (>= FREE_COUNT) is treated as an open/free tally,
same idea as the tasbih screen's "حر" pill, since favorited items don't
carry an original repeat count.
"""
from __future__ import annotations
import asyncio

import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from domain.dhikr import DhikrSession
from presentation.controls.nav import build_top_bar, go

FREE_COUNT = 999_999


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    pending = getattr(app, "pending_reader", None)
    if pending is not None:
        session, title, back_route = pending
    else:
        session, title, back_route = DhikrSession([{"text": "لا يوجد محتوى لعرضه", "count": 1}]), "القارئ", "/home"

    favorites = app.favorites

    # Favorites the WHOLE session (every sentence, each keeping its own
    # repeat count) as one unit, not just whichever sentence happens to be
    # on screen — an azkar-menu session is a list of many separately-
    # counted sentences, not a single text like ahzab/adiya/awrad.
    def _fav_icon() -> str:
        return ft.Icons.FAVORITE_ROUNDED if favorites.is_favorite_items(session.items) \
            else ft.Icons.FAVORITE_BORDER_ROUNDED

    fav_button = ft.IconButton(icon=_fav_icon(), icon_color=t.accent)

    def _toggle_favorite(_=None):
        favorites.toggle_items(session.items, title, title)
        fav_button.icon = _fav_icon()
        page.update()

    fav_button.on_click = _toggle_favorite

    header = build_top_bar(page, title, back_route=back_route, action=fav_button)

    _lbl_progress = ft.Text("", size=FS.CAPTION, color=t.text_muted_on_page, font_family=AR_FONT,
                             text_align=ft.TextAlign.CENTER)
    _lbl_text = ft.Text("", size=FS.READING, weight=ft.FontWeight.BOLD, color=t.text_on_page,
                         font_family=AR_FONT, text_align=ft.TextAlign.CENTER)

    text_card = ft.Container(
        content=ft.Column([_lbl_progress, _lbl_text], spacing=8,
                           horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        padding=ft.Padding(18, 16, 18, 16), border_radius=16,
        bgcolor=t.panel_card, border=ft.Border.all(1, t.border_on_page),
    )

    _ring = ft.ProgressRing(value=0.0, width=200, height=200, stroke_width=10,
                             color=t.accent_on_page, bgcolor=t.border_on_page)
    _lbl_count = ft.Text("٠", size=38, weight=ft.FontWeight.BOLD, color=t.text_primary,
                          font_family=AR_FONT, text_align=ft.TextAlign.CENTER)
    _lbl_of_target = ft.Text("", size=FS.CAPTION, color=t.text_secondary, font_family=AR_FONT,
                              text_align=ft.TextAlign.CENTER)
    _center = ft.Container(
        width=144, height=144, border_radius=72, bgcolor=t.surface,
        alignment=ft.Alignment.CENTER,
        animate_scale=ft.Animation(150, ft.AnimationCurve.EASE_OUT), scale=1.0,
        content=ft.Column([_lbl_count, _lbl_of_target], spacing=2,
                           alignment=ft.MainAxisAlignment.CENTER,
                           horizontal_alignment=ft.CrossAxisAlignment.CENTER),
    )
    _ring_stack_inner = ft.Container(content=_center, alignment=ft.Alignment.CENTER,
                                      width=200, height=200)

    # Fixed-height chrome around the ring: header, text card, nav row, hint
    # text, their spacing/padding — the ring fills whatever is left over, or
    # a tight flex constraint on a short screen squishes it into an oval.
    _CHROME_HEIGHT = 58 + 90 + 46 + 20 + 16 * 3 + 32

    def _apply_responsive_sizes():
        width = page.width or page.window.width or 380
        height = page.height or page.window.height or 700
        size = max(150, min(width - 40, height - _CHROME_HEIGHT, 260))
        center = round(size * 0.72)

        _ring.width = _ring.height = size
        _ring_stack_inner.width = _ring_stack_inner.height = size
        ring_area.width = ring_area.height = size

        _center.width = _center.height = center
        _center.border_radius = center / 2

        scale = size / 200
        _lbl_count.size = round(38 * scale)
        _lbl_of_target.size = round(13 * scale)

    ring_stack = ft.Stack([_ring, _ring_stack_inner], alignment=ft.Alignment.CENTER)

    def _on_page_resize(_=None):
        _apply_responsive_sizes()
        page.update()

    async def _initial_size():
        await asyncio.sleep(0.05)
        _apply_responsive_sizes()
        page.update()

    page.on_resize = _on_page_resize

    def _complete_dialog():
        return ft.AlertDialog(
            modal=True,
            bgcolor=t.page_bg,
            shape=ft.RoundedRectangleBorder(radius=18),
            icon=ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, color=t.accent_on_page, size=32),
            content=ft.Text("تم الانتهاء من هذا الورد، تقبّل الله منكم", size=FS.BODY,
                             weight=ft.FontWeight.BOLD, color=t.text_on_page, font_family=AR_FONT,
                             text_align=ft.TextAlign.CENTER),
            actions=[ft.TextButton("رجوع", on_click=lambda _: (page.pop_dialog(), go(page, back_route)))],
            actions_alignment=ft.MainAxisAlignment.CENTER,
        )

    def _refresh():
        item = session.current
        free = item["count"] >= FREE_COUNT
        _lbl_progress.value = f"{session.idx + 1} / {session.total_items}"
        _lbl_text.value = item["text"]
        fraction = 0.0 if free or item["count"] == 0 else item["done"] / item["count"]
        _ring.value = fraction
        _lbl_count.value = str(item["done"])
        _lbl_of_target.value = "" if free else f"من {item['count']}"
        left_btn.disabled = session.idx == 0
        right_btn.disabled = session.idx == session.total_items - 1
        fav_button.icon = _fav_icon()

    async def _tap(_=None):
        item = session.current
        if item["done"] >= item["count"]:
            return
        session.tap()
        _refresh()
        page.update()

        if item["done"] >= item["count"]:
            _center.scale = 1.08
            _center.update()
            await asyncio.sleep(0.10)
            _center.scale = 1.0
            _center.update()
            await asyncio.sleep(0.15)
            if session.next():
                _refresh()
                page.update()
            else:
                page.show_dialog(_complete_dialog())

    def _go_prev(_=None):
        if session.prev():
            _refresh()
            page.update()

    def _go_next(_=None):
        if session.next():
            _refresh()
            page.update()
        else:
            page.show_dialog(_complete_dialog())

    left_btn = ft.IconButton(icon=ft.Icons.CHEVRON_LEFT_ROUNDED, icon_color=t.text_on_page,
                              on_click=_go_prev)
    right_btn = ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT_ROUNDED, icon_color=t.text_on_page,
                               on_click=_go_next)

    nav_row = ft.Row([left_btn, ft.Container(expand=True), right_btn],
                      alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    ring_area = ft.Container(content=ring_stack, on_click=_tap, alignment=ft.Alignment.CENTER,
                              width=200, height=200)

    _apply_responsive_sizes()
    page.run_task(_initial_size)
    _refresh()

    body = ft.Column(
        [
            text_card,
            ft.Container(content=ring_area, alignment=ft.Alignment.CENTER, expand=True),
            nav_row,
            ft.Text("اضغط داخل الدائرة للعدّ", size=FS.CAPTION, color=t.text_muted_on_page, font_family=AR_FONT,
                    text_align=ft.TextAlign.CENTER),
        ],
        spacing=16, expand=True, scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return ft.View(
        route="/reader",
        controls=[
            header,
            ft.Container(content=body, padding=ft.Padding(16, 16, 16, 16), expand=True),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
