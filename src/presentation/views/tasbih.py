"""TasbihScreen — Flet port of app/presentation/screens/tasbih.py + .kv.

Kivy drove this screen with reactive Properties bound in .kv; Flet has no
such binding layer, so the same behaviour is expressed as plain closures
over a small `state` dict that mutate controls directly and call
`.update()` — the counting/target/dhikr-picker logic mirrors the Kivy
screen method-for-method.
"""
from __future__ import annotations
import asyncio

import flet as ft

from core import theme
from core.theme import AR_FONT
from presentation.controls.nav import build_nav_bar, go

_DHIKR = [
    "سُبْحَانَ اللَّهِ",
    "الْحَمْدُ لِلَّهِ",
    "اللَّهُ أَكْبَرُ",
    "لَا إِلَٰهَ إِلَّا اللَّهُ",
    "أَسْتَغْفِرُ اللَّهَ",
]

_TARGETS = [(33, "٣٣"), (66, "٦٦"), (99, "٩٩"), (0, "حر")]


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()
    stats = app.tasbih_stats

    state = {
        "count": 0,
        "target": 33,
        "cycle_n": 0,
        "dhikr_idx": 0,
    }

    # ── Header ──────────────────────────────────────────────────────
    def _confirm_reset(_=None):
        page.show_dialog(_reset_dialog)

    header = ft.Container(
        content=ft.Row(
            [
                ft.IconButton(icon=ft.Icons.ARROW_FORWARD, icon_color=t.accent,
                              on_click=lambda _: go(page, "/home")),
                ft.Text("المسبحة", size=20, weight=ft.FontWeight.BOLD,
                        color=t.accent, font_family=AR_FONT,
                        text_align=ft.TextAlign.CENTER),
                ft.IconButton(icon=ft.Icons.REFRESH, icon_color=t.accent,
                              on_click=_confirm_reset),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        height=56, bgcolor=t.surface, padding=ft.Padding(8, 6, 8, 6),
    )

    # ── Dhikr card ────────────────────────────────────────────────────
    _lbl_dhikr = ft.Text(_DHIKR[0], size=19, weight=ft.FontWeight.BOLD,
                          color=t.text_on_page, font_family=AR_FONT,
                          text_align=ft.TextAlign.RIGHT)

    def _open_dhikr_modal(_=None):
        page.show_dialog(_dhikr_dialog())

    _lbl_dhikr.text_align = ft.TextAlign.CENTER

    dhikr_card = ft.Container(
        content=ft.Stack(
            [
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.AUTO_AWESOME, color=t.accent_on_page, size=12),
                                ft.Text("الذكر الحالي", size=11, color=t.text_muted_on_page,
                                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
                            ],
                            spacing=4, alignment=ft.MainAxisAlignment.CENTER,
                        ),
                        _lbl_dhikr,
                    ],
                    spacing=4, alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(
                    content=ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN, color=t.text_muted_on_page, size=22),
                    alignment=ft.Alignment.CENTER_RIGHT,
                    expand=True,
                ),
            ],
        ),
        height=78, padding=ft.Padding(16, 10, 16, 10), border_radius=16,
        bgcolor=t.panel_card, border=ft.Border.all(1, t.border_on_page),
        ink=True, on_click=_open_dhikr_modal,
    )

    # ── Target pills ──────────────────────────────────────────────────
    _pills: dict[int, ft.Container] = {}

    def _pill_style(container: ft.Container, active: bool):
        container.bgcolor = t.surface if active else t.panel_card
        container.border = None if active else ft.Border.all(1, t.border_on_page)
        container.content.color = t.text_primary if active else t.text_muted_on_page

    def _make_pill(value: int, label: str) -> ft.Container:
        c = ft.Container(
            content=ft.Text(label, size=16, weight=ft.FontWeight.BOLD,
                             font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            expand=1, height=46, border_radius=18, alignment=ft.Alignment.CENTER,
            ink=True, on_click=lambda _, v=value: _select_target(v),
        )
        _pill_style(c, value == state["target"])
        _pills[value] = c
        return c

    pills_row = ft.Row([_make_pill(v, lbl) for v, lbl in _TARGETS], spacing=8)

    # ── Ring + counter (responsive: sized from the current page width) ──
    _ring = ft.ProgressRing(value=0.0, width=230, height=230, stroke_width=10,
                             color=t.accent_on_page, bgcolor=t.border_on_page)
    _lbl_cycle = ft.Text("", size=13, color=t.text_secondary, font_family=AR_FONT,
                          text_align=ft.TextAlign.CENTER)
    _lbl_count = ft.Text("٠", size=40, weight=ft.FontWeight.BOLD, color=t.text_primary,
                          font_family=AR_FONT, text_align=ft.TextAlign.CENTER)
    _lbl_of_target = ft.Text("", size=13, color=t.text_secondary, font_family=AR_FONT,
                              text_align=ft.TextAlign.CENTER)

    _center = ft.Container(
        width=166, height=166, border_radius=83, bgcolor=t.surface,
        alignment=ft.Alignment.CENTER,
        animate_scale=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
        scale=1.0,
        content=ft.Column(
            [_lbl_cycle, _lbl_count, _lbl_of_target],
            spacing=2, alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )
    _ring_stack_inner = ft.Container(content=_center, alignment=ft.Alignment.CENTER,
                                      width=230, height=230)

    # Fixed-height chrome around the ring: header, dhikr card, pills row,
    # primary button, stats row, their spacing/padding, and the bottom nav —
    # the ring must fit whatever vertical space is left over, or a tight
    # flex constraint on a short screen squishes it into an oval.
    _CHROME_HEIGHT = 56 + 78 + 46 + 56 + 20 + 14 * 4 + 14 + 8 + 72

    def _apply_responsive_sizes():
        width = page.width or page.window.width or 380
        height = page.height or page.window.height or 700
        # Body padding is 16px each side; keep a small margin beyond that.
        size = max(150, min(width - 40, height - _CHROME_HEIGHT, 260))
        center = round(size * 0.72)

        _ring.width = _ring.height = size
        _ring.stroke_width = round(size * 0.043)
        _ring_stack_inner.width = _ring_stack_inner.height = size
        ring_area.width = ring_area.height = size

        _center.width = _center.height = center
        _center.border_radius = center / 2

        scale = size / 230
        _lbl_cycle.size = round(13 * scale)
        _lbl_count.size = round(40 * scale)
        _lbl_of_target.size = round(13 * scale)

    async def _tap(_=None):
        state["count"] += 1
        today_total, best_day_total = stats.add_tap(1)
        _lbl_today.value = f"إجمالي اليوم: {today_total}"
        _lbl_best.value = f"أفضل يوم: {best_day_total}"

        target = state["target"]
        count = state["count"]
        reached = target > 0 and count % target == 0
        fraction = 1.0 if reached else ((count % target) / target if target > 0 else 0.0)

        _ring.value = fraction
        _lbl_count.value = str(count % target if target > 0 else count)
        page.update()

        if reached:
            state["cycle_n"] = count // target
            _lbl_cycle.value = f"الدورة {state['cycle_n']}"
            _center.scale = 1.08
            _center.update()
            await asyncio.sleep(0.10)
            _center.scale = 1.0
            _center.update()
            await asyncio.sleep(0.16)
            _ring.value = 0.0
            _ring.update()

    ring_area = ft.Container(
        content=ft.Stack([_ring, _ring_stack_inner], alignment=ft.Alignment.CENTER),
        width=230, height=230, on_click=_tap,
    )

    def _on_page_resize(_=None):
        _apply_responsive_sizes()
        page.update()

    async def _initial_size():
        # page.width is not reliably populated until after the view mounts,
        # so the fallback guess above is corrected here once it is.
        await asyncio.sleep(0.05)
        _apply_responsive_sizes()
        page.update()

    page.on_resize = _on_page_resize
    _apply_responsive_sizes()
    page.run_task(_initial_size)

    def _select_target(value: int):
        state["target"] = value
        for v, c in _pills.items():
            _pill_style(c, v == value)
        count = state["count"]
        state["cycle_n"] = count // value if value > 0 else 0
        fraction = ((count % value) / value) if value > 0 else 0.0
        _lbl_cycle.value = f"الدورة {state['cycle_n']}" if value > 0 else ""
        _lbl_of_target.value = f"من {value}" if value > 0 else ""
        _lbl_count.value = str(count % value if value > 0 else count)
        _ring.value = fraction
        page.update()

    _select_target(state["target"])  # sync initial labels

    # ── Primary tap button ────────────────────────────────────────────
    primary_btn = ft.Container(
        content=ft.Text("اضغط للعدّ", size=19, weight=ft.FontWeight.BOLD,
                         color=t.page_bg, font_family=AR_FONT,
                         text_align=ft.TextAlign.CENTER),
        height=56, border_radius=16, bgcolor=t.accent_on_page, alignment=ft.Alignment.CENTER,
        ink=True, on_click=_tap,
    )

    # ── Bottom stats ──────────────────────────────────────────────────
    _lbl_best = ft.Text(f"أفضل يوم: {stats.best_day_total}", size=12, color=t.text_muted_on_page,
                         font_family=AR_FONT, text_align=ft.TextAlign.LEFT)
    _lbl_today = ft.Text(f"إجمالي اليوم: {stats.today_total}", size=12, color=t.text_muted_on_page,
                          font_family=AR_FONT, text_align=ft.TextAlign.RIGHT)
    stats_row = ft.Row([_lbl_best, _lbl_today], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    # ── Dialogs ───────────────────────────────────────────────────────
    def _do_reset():
        state["count"] = 0
        state["cycle_n"] = 0
        target = state["target"]
        _lbl_cycle.value = f"الدورة 0" if target > 0 else ""
        _lbl_count.value = "0"
        _ring.value = 0.0
        page.pop_dialog()
        page.update()

    _reset_dialog = ft.AlertDialog(
        modal=True,
        bgcolor=t.page_bg,
        shape=ft.RoundedRectangleBorder(radius=18),
        icon=ft.Icon(ft.Icons.REFRESH_ROUNDED, color=t.accent_on_page, size=30),
        content=ft.Text("إعادة تعيين العدّ الحالي إلى صفر؟", size=16, weight=ft.FontWeight.BOLD,
                         color=t.text_on_page, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
        actions=[
            ft.TextButton("إلغاء", on_click=lambda _: page.pop_dialog()),
            ft.TextButton("إعادة تعيين", on_click=lambda _: _do_reset()),
        ],
        actions_alignment=ft.MainAxisAlignment.CENTER,
    )

    def _dhikr_dialog() -> ft.AlertDialog:
        def _pick(idx):
            def _handler(_):
                state["dhikr_idx"] = idx
                _lbl_dhikr.value = _DHIKR[idx]
                state["count"] = 0
                state["cycle_n"] = 0
                target = state["target"]
                _lbl_cycle.value = "الدورة 0" if target > 0 else ""
                _lbl_count.value = "0"
                _ring.value = 0.0
                page.pop_dialog()
                page.update()
            return _handler

        def _option(i: int, phrase: str) -> ft.Container:
            selected = i == state["dhikr_idx"]
            return ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(
                            ft.Icons.CHECK_CIRCLE_ROUNDED if selected else ft.Icons.CIRCLE_OUTLINED,
                            color=t.accent_on_page if selected else t.border_on_page, size=20,
                        ),
                        ft.Text(phrase, size=17,
                                weight=ft.FontWeight.BOLD if selected else ft.FontWeight.NORMAL,
                                color=t.text_on_page, font_family=AR_FONT,
                                text_align=ft.TextAlign.RIGHT, expand=True),
                    ],
                    spacing=10,
                ),
                padding=ft.Padding(14, 13, 14, 13), border_radius=12,
                bgcolor=ft.Colors.with_opacity(0.14, t.accent_on_page) if selected else t.panel_card,
                border=ft.Border.all(1.4 if selected else 1,
                                      t.accent_on_page if selected else t.border_on_page),
                ink=True, on_click=_pick(i),
            )

        return ft.AlertDialog(
            modal=False,
            bgcolor=t.page_bg,
            shape=ft.RoundedRectangleBorder(radius=20),
            title=ft.Text("اختر الذِّكر", size=18, weight=ft.FontWeight.BOLD,
                          color=t.text_on_page, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            title_padding=ft.Padding(24, 22, 24, 6),
            content_padding=ft.Padding(18, 6, 18, 10),
            content=ft.Column(
                [_option(i, phrase) for i, phrase in enumerate(_DHIKR)],
                spacing=8, tight=True,
            ),
            actions=[ft.TextButton("إلغاء", on_click=lambda _: page.pop_dialog())],
            actions_alignment=ft.MainAxisAlignment.CENTER,
        )

    body = ft.Column(
        [
            dhikr_card,
            pills_row,
            ft.Container(content=ring_area, alignment=ft.Alignment.CENTER, expand=True),
            primary_btn,
            stats_row,
        ],
        spacing=14, expand=True, scroll=ft.ScrollMode.AUTO,
    )

    return ft.View(
        route="/tasbih",
        controls=[
            header,
            ft.Container(content=body, padding=ft.Padding(16, 14, 16, 8), expand=True),
            build_nav_bar(page, active="/tasbih"),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
