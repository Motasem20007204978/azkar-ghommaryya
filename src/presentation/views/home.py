"""HomeScreen — Flet port of app/presentation/screens/home.py."""
from __future__ import annotations
import asyncio
from datetime import datetime

import flet as ft

from core import theme
from core.app_info import APP_NAME
from core.theme import FS, AR_FONT, image_asset
from presentation.controls.nav import build_nav_bar, go
from presentation.controls.cards import PrayerCard, WirdCard, HikmaCard

from data.quick_access import build_catalog, catalog_by_id

# Ported from app/presentation/widgets/drawer.py (_MENU_ITEMS).
_DRAWER_ITEMS = [
    ("الأذكار", "/azkar_menu", ft.Icons.AUTO_STORIES_OUTLINED),
    ("الأوراد", "/awrad_menu", ft.Icons.COLLECTIONS_BOOKMARK_OUTLINED),
    ("الأدعية", "/adiya", ft.Icons.FRONT_HAND_OUTLINED),
    ("الأحزاب", "/ahzab", ft.Icons.BOOKMARKS_OUTLINED),
]

# Sunday=0 .. Saturday=6, matching prayer.py's day-index convention.
_DAY_AWRAD_ID = {
    0: "wird_wazifa_shadhiliyya",  # Sunday
    1: "wird_ithnayn",             # Monday
    2: "wird_wazifa_shadhiliyya",  # Tuesday
    3: "wird_wazifa_shadhiliyya",  # Wednesday
    4: "wird_khamis",              # Thursday
    5: "wird_jumua",               # Friday
    6: "wird_sabt",                # Saturday
}


def _today_wird_item(app):
    day_idx = (datetime.now().weekday() + 1) % 7
    return app.content.awrad_by_id[_DAY_AWRAD_ID[day_idx]]


async def _safe_close_drawer(page: ft.Page):
    # page.run_task schedules this on the event loop; if the window/session
    # closes before it runs, close_drawer() raises "Session closed" from
    # Flet's Future callback. Swallow it — there's nothing left to close.
    try:
        await page.close_drawer()
    except RuntimeError:
        pass


def _build_drawer(page: ft.Page) -> ft.NavigationDrawer:
    t = theme.active()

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
                                ft.Icon(ft.Icons.MOSQUE_ROUNDED, color=t.accent, size=28),
                                ft.Text(APP_NAME, size=FS.HEADING, weight=ft.FontWeight.BOLD,
                                        color=t.accent, font_family=AR_FONT),
                            ],
                            spacing=10,
                        ),
                        ft.IconButton(icon=ft.Icons.CLOSE_ROUNDED, icon_color=t.text_primary,
                                      on_click=_close),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Text("اختر قسمًا للانتقال إليه", size=FS.CAPTION,
                        color=ft.Colors.with_opacity(0.60, t.text_primary), font_family=AR_FONT),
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
                    icon=ft.Icon(icon, color=t.accent, size=25),
                    label=ft.Text(label, size=FS.TITLE, weight=ft.FontWeight.BOLD, color=t.text_primary,
                                  font_family=AR_FONT, text_align=ft.TextAlign.RIGHT),
                )
            )
        return items

    return ft.NavigationDrawer(
        bgcolor=t.surface,
        width=232,
        elevation=8,
        selected_index=-1,
        indicator_color=ft.Colors.with_opacity(0.18, t.accent),
        indicator_shape=ft.RoundedRectangleBorder(radius=14),
        tile_padding=ft.Padding(16, 6, 16, 6),
        on_change=_on_change,
        controls=[
            header,
            ft.Container(
                padding=ft.Padding(20, 0, 20, 4),
                content=ft.Divider(color=ft.Colors.with_opacity(0.20, t.accent), height=1.4),
            ),
            *_destinations(),
        ],
    )


def _quick_card(entry: dict, page: ft.Page, app) -> ft.Control:
    t = theme.active()

    def _on_click(_=None):
        if "session_attr" in entry:
            session = getattr(app, entry["session_attr"])
            app.pending_reader = (session, entry["title"], "/home")
            go(page, "/reader")
        elif "awrad_id" in entry:
            app.pending_awrad = app.content.awrad_by_id[entry["awrad_id"]]
            app.pending_awrad_back = "/home"
            go(page, "/awrad_reader")
        elif "ahzab_id" in entry:
            app.pending_hizb = app.content.ahzab_by_id[entry["ahzab_id"]]
            app.pending_hizb_back = "/home"
            go(page, "/ahzab_reader")
        else:
            go(page, entry["route"])

    return ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Icon(entry["icon"], color=t.accent, size=22),
                    width=44, height=44, border_radius=22,
                    bgcolor=ft.Colors.with_opacity(0.16, t.accent),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(entry["label"], size=FS.SMALL, weight=ft.FontWeight.BOLD, color=t.text_primary,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER,
                        max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
            ],
            spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        expand=1, padding=ft.Padding(8, 10, 8, 10), border_radius=18,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent)), ink=True,
        on_click=_on_click,
    )


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()
    sched = app.prayer_schedule
    prayer_card = PrayerCard(
        on_change_location=lambda _: page.run_task(page.push_route, "/settings"))
    wird_card = WirdCard(on_navigate=lambda: _open_wird(page, app))
    hikma_card = HikmaCard()
    lbl_date = ft.Text("", size=FS.SMALL, weight=ft.FontWeight.BOLD, color=t.accent,
                        font_family=AR_FONT, text_align=ft.TextAlign.RIGHT)
    date_badge = ft.Container(
        content=ft.Row(
            [
                ft.Container(
                    content=ft.Icon(ft.Icons.CALENDAR_MONTH_ROUNDED, color=t.accent, size=18),
                    width=34, height=34, border_radius=17,
                    bgcolor=ft.Colors.with_opacity(0.16, t.accent),
                    alignment=ft.Alignment.CENTER,
                ),
                lbl_date,
            ],
            spacing=10, alignment=ft.MainAxisAlignment.START,
        ),
        padding=ft.Padding(14, 10, 14, 10), border_radius=16,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent)),
    )

    def _set_prayer_card():
        prayer, _mins = sched.next_prayer()
        all_prayers = sched.PRAYERS
        next_idx = next(
            (i for i, p in enumerate(all_prayers) if p.name == prayer.name), 0
        )
        prayer_card.update(
            prayer_name=prayer.name, prayer_time=prayer.time,
            countdown=sched.countdown_sentence(),
            all_prayers=all_prayers, next_idx=next_idx,
            location_label=sched.location.label,
        )

    def _set_daily_cards():
        hikam = app.content.hikam
        day_idx = (datetime.now().weekday() + 1) % 7
        h_text, h_chapter = hikam[day_idx % len(hikam)]
        hikma_card.update(text=h_text, source=h_chapter)

        wird_card.update(wird_name=_today_wird_item(app)["title"])

        lbl_date.value = sched.today_full_label()

    def _refresh(_=None):
        _set_prayer_card()
        _set_daily_cards()
        page.update()

    _refresh()

    def _edit_quick_access(_=None):
        go(page, "/quick_access_editor")

    quick_catalog_by_id = catalog_by_id(build_catalog(app.content))
    quick_ids = [i for i in app.quick_access.get_ids() if i in quick_catalog_by_id]
    quick_entries = [quick_catalog_by_id[i] for i in quick_ids]
    quick_rows = [
        ft.Row([_quick_card(entry, page, app) for entry in quick_entries[i:i + 3]], spacing=10)
        for i in range(0, len(quick_entries), 3)
    ]

    body = ft.ListView(
        [
            date_badge,
            prayer_card.control,
            wird_card.control,
            hikma_card.control,
            ft.Row(
                [
                    ft.Container(expand=True, height=1,
                                 bgcolor=ft.Colors.with_opacity(0.30, t.accent)),
                    ft.Text("وصول سريع", size=FS.SMALL, weight=ft.FontWeight.BOLD,
                            color=t.accent, font_family=AR_FONT),
                    ft.IconButton(icon=ft.Icons.EDIT_OUTLINED, icon_color=t.accent, icon_size=17,
                                  tooltip="تعديل الوصول السريع", on_click=_edit_quick_access),
                    ft.Container(expand=True, height=1,
                                 bgcolor=ft.Colors.with_opacity(0.30, t.accent)),
                ],
                spacing=8,
            ),
            *quick_rows,
        ],
        spacing=12, padding=ft.Padding(14, 10, 14, 24), expand=True,
    )

    def _open_menu(_=None):
        page.run_task(page.show_drawer)

    header = ft.Container(
        content=ft.Row(
            [
                ft.Container(width=44),
                ft.Text(APP_NAME, size=FS.HEADING, weight=ft.FontWeight.BOLD, color=t.accent,
                        font_family=AR_FONT, expand=True, text_align=ft.TextAlign.CENTER),
                ft.IconButton(icon=ft.Icons.MENU_ROUNDED, icon_color=t.accent, on_click=_open_menu),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        height=58, bgcolor=t.surface, padding=ft.Padding(8, 6, 8, 6),
    )

    view = ft.View(
        route="/home",
        drawer=_build_drawer(page),
        controls=[
            header,
            body,
            build_nav_bar(page, active="/home"),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )

    # _refresh() above only runs at build time, so without these the
    # countdown, next prayer and date freeze while Home stays open — and on
    # Android, resuming from the background doesn't rebuild the view.
    def _is_current() -> bool:
        return bool(page.views) and page.views[-1] is view

    async def _tick():
        # Just after each minute boundary, re-send only the prayer card (the
        # countdown / next prayer); the rest of Home changes only with the
        # day, so it's refreshed in full only when the date rolls over.
        # Ends once this view is replaced (navigation or app.rebuild()
        # creates a new Home + ticker).
        while True:
            await asyncio.sleep(60.5 - datetime.now().second)
            if not _is_current():
                return
            try:
                if lbl_date.value != sched.today_full_label():
                    _refresh()
                else:
                    _set_prayer_card()
                    prayer_card.control.update()
            except RuntimeError:  # session closed mid-sleep (see _safe_close_drawer)
                return

    def _on_lifecycle(e: ft.AppLifecycleStateChangeEvent):
        if e.state == ft.AppLifecycleState.RESUME and _is_current():
            _refresh()

    page.on_app_lifecycle_state_change = _on_lifecycle
    page.run_task(_tick)
    return view


def _open_wird(page: ft.Page, app):
    """Open today's assigned awrad item as full-text prose, back arrow to home."""
    app.pending_awrad = _today_wird_item(app)
    app.pending_awrad_back = "/home"
    go(page, "/awrad_reader")
