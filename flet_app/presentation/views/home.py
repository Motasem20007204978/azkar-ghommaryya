"""HomeScreen — Flet port of app/presentation/screens/home.py."""
from __future__ import annotations
from datetime import datetime

import flet as ft

from flet_app.core.theme import GOLD, TEXT_LT, AR_FONT, NAV_BG, image_asset
from flet_app.presentation.controls.nav import build_nav_bar, go
from flet_app.presentation.controls.cards import PrayerCard, WirdCard, HikmaCard

from data.content import HIKAM

_SAGE_CARD = ft.Colors.with_opacity(0.88, "#123817")
_GOLD_40 = ft.Colors.with_opacity(0.40, GOLD)
_PANEL_BG = "#123817"

# Ported from app/presentation/widgets/drawer.py (_MENU_ITEMS).
_DRAWER_ITEMS = [
    ("الأذكار", "/azkar_menu", ft.Icons.AUTO_STORIES_OUTLINED),
    ("الأوراد", "/awrad_menu", ft.Icons.COLLECTIONS_BOOKMARK_OUTLINED),
    ("الأدعية", "/adiya", ft.Icons.FRONT_HAND_OUTLINED),
    ("الأحزاب", "/ahzab", ft.Icons.BOOKMARKS_OUTLINED),
]


async def _safe_close_drawer(page: ft.Page):
    # page.run_task schedules this on the event loop; if the window/session
    # closes before it runs, close_drawer() raises "Session closed" from
    # Flet's Future callback. Swallow it — there's nothing left to close.
    try:
        await page.close_drawer()
    except RuntimeError:
        pass


def _build_drawer(page: ft.Page) -> ft.NavigationDrawer:
    def _on_change(e: ft.ControlEvent):
        _, route, _ = _DRAWER_ITEMS[e.control.selected_index]
        page.run_task(_safe_close_drawer, page)
        go(page, route)

    def _close(_=None):
        page.run_task(_safe_close_drawer, page)

    header = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.MOSQUE_ROUNDED, color=GOLD, size=28),
                                ft.Text("أذكار الشاذلية", size=22, weight=ft.FontWeight.BOLD,
                                        color=GOLD, font_family=AR_FONT),
                            ],
                            spacing=10,
                        ),
                        ft.IconButton(icon=ft.Icons.CLOSE_ROUNDED, icon_color=TEXT_LT,
                                      on_click=_close),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Text("اختر قسمًا للانتقال إليه", size=13,
                        color=ft.Colors.with_opacity(0.60, TEXT_LT), font_family=AR_FONT),
            ],
            spacing=8,
        ),
        padding=ft.Padding(20, 24, 12, 18),
    )

    def _destinations() -> list[ft.Control]:
        items: list[ft.Control] = []
        for i, (label, _, icon) in enumerate(_DRAWER_ITEMS):
            if i:
                items.append(
                    ft.Container(
                        padding=ft.Padding(20, 0, 20, 0),
                        content=ft.Divider(
                            color=ft.Colors.with_opacity(0.08, ft.Colors.WHITE), height=1),
                    )
                )
            items.append(
                ft.NavigationDrawerDestination(
                    icon=ft.Icon(icon, color=GOLD, size=25),
                    label=ft.Text(label, size=19, weight=ft.FontWeight.BOLD, color=TEXT_LT,
                                  font_family=AR_FONT, text_align=ft.TextAlign.RIGHT),
                )
            )
        return items

    return ft.NavigationDrawer(
        bgcolor=_PANEL_BG,
        width=272,
        elevation=8,
        selected_index=-1,
        indicator_color=ft.Colors.with_opacity(0.18, GOLD),
        indicator_shape=ft.RoundedRectangleBorder(radius=14),
        tile_padding=ft.Padding(16, 6, 16, 6),
        on_change=_on_change,
        controls=[
            header,
            ft.Container(
                padding=ft.Padding(20, 0, 20, 4),
                content=ft.Divider(color=ft.Colors.with_opacity(0.20, GOLD), height=1.4),
            ),
            *_destinations(),
        ],
    )


def _quick_card(icon, label: str, route: str, page: ft.Page) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Icon(icon, color=GOLD, size=22),
                    width=44, height=44, border_radius=22,
                    bgcolor=ft.Colors.with_opacity(0.16, GOLD),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(label, size=15, weight=ft.FontWeight.BOLD, color=TEXT_LT,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ],
            spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        expand=1, padding=ft.Padding(8, 10, 8, 10), border_radius=18,
        bgcolor=_SAGE_CARD, border=ft.Border.all(1, _GOLD_40), ink=True,
        on_click=lambda _: go(page, route),
    )


def build(page: ft.Page, app) -> ft.View:
    sched = app.prayer_schedule
    prayer_card = PrayerCard()
    wird_card = WirdCard(on_navigate=lambda: _open_wird(page, app))
    hikma_card = HikmaCard()
    lbl_date = ft.Text("", size=18, color=GOLD, font_family=AR_FONT,
                        text_align=ft.TextAlign.RIGHT)

    def _refresh(_=None):
        prayer, _mins = sched.next_prayer()
        main_prayers = [p for p in sched.PRAYERS if p.name != "الشروق"]
        next_idx = next(
            (i for i, p in enumerate(main_prayers) if p.name == prayer.name), 0
        )
        prayer_card.update(
            prayer_name=prayer.name, prayer_time=prayer.time,
            countdown=sched.countdown_sentence(),
            all_prayers=main_prayers, next_idx=next_idx,
        )

        day_idx = (datetime.now().weekday() + 1) % 7
        h_text, h_src = HIKAM[day_idx % len(HIKAM)]
        hikma_card.update(text=h_text, source=f"— {h_src}")

        session = app.daily_wird_session
        done_items = sum(1 for item in session.items if item["done"] >= item["count"])
        wird_card.update(
            wird_name=sched.day_wird(), fraction=session.overall_fraction,
            done_items=done_items, total=session.total_items,
        )

        lbl_date.value = f"{sched.today_label()} — {sched.greeting()}"
        page.update()

    _refresh()

    body = ft.ListView(
        [
            lbl_date,
            prayer_card.control,
            wird_card.control,
            hikma_card.control,
            ft.Row(
                [
                    ft.Container(expand=True, height=1,
                                 bgcolor=ft.Colors.with_opacity(0.30, GOLD)),
                    ft.Text("وصول سريع", size=15, weight=ft.FontWeight.BOLD,
                            color=GOLD, font_family=AR_FONT),
                    ft.Container(expand=True, height=1,
                                 bgcolor=ft.Colors.with_opacity(0.30, GOLD)),
                ],
                spacing=8,
            ),
            ft.Row(
                [
                    _quick_card(ft.Icons.WB_SUNNY_OUTLINED, "أذكار\nالصباح", "/azkar/azkar_sabah", page),
                    _quick_card(ft.Icons.NIGHTLIGHT_OUTLINED, "أذكار\nالمساء", "/azkar/azkar_masaa", page),
                    _quick_card(ft.Icons.VOLUNTEER_ACTIVISM_OUTLINED, "معقبات\nالصلاة", "/azkar/post_prayer", page),
                ],
                spacing=10,
            ),
        ],
        spacing=12, padding=ft.Padding(14, 10, 14, 88), expand=True,
    )

    def _open_menu(_=None):
        page.run_task(page.show_drawer)

    header = ft.Container(
        content=ft.Row(
            [
                ft.IconButton(icon=ft.Icons.MENU_ROUNDED, icon_color=GOLD, on_click=_open_menu),
                ft.Text("أذكار الشاذلية", size=20, weight=ft.FontWeight.BOLD, color=GOLD,
                        font_family=AR_FONT, expand=True, text_align=ft.TextAlign.CENTER),
                ft.Container(width=44),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        height=58, bgcolor=NAV_BG, padding=ft.Padding(8, 6, 8, 6),
    )

    return ft.View(
        route="/home",
        drawer=_build_drawer(page),
        controls=[
            header,
            body,
            build_nav_bar(page, active="/home"),
        ],
        padding=0,
        bgcolor="#F7F1E6",
        vertical_alignment=ft.MainAxisAlignment.START,
    )


def _open_wird(page: ft.Page, app):
    """Load the daily wird session into the wird reader, then navigate."""
    app.pending_wird = ("daily_wird_session", "الورد اليومي", "/home")
    go(page, "/wird/wird_reader")
