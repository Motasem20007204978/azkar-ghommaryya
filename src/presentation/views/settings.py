"""SettingsScreen — appearance, data management, and about sections."""
from __future__ import annotations
import asyncio
from urllib.parse import quote

import flet as ft

from core import theme
from core.theme import FS, THEMES, AR_FONT
from core.app_info import APP_NAME, APP_VERSION, APP_TAGLINE
from presentation.controls.nav import build_nav_bar, build_top_bar
from presentation.controls.dialogs import confirm_dialog
from presentation.controls.location_picker import city_picker_dialog, location_card


def _section(t, title: str, children: list[ft.Control]) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(width=3, height=20, bgcolor=t.accent),
                        ft.Text(title, size=FS.BODY, weight=ft.FontWeight.BOLD, color=t.accent,
                                font_family=AR_FONT),
                    ],
                    alignment=ft.MainAxisAlignment.START, spacing=8,
                ),
                ft.Divider(color=ft.Colors.with_opacity(0.22, t.accent), height=1),
                *children,
            ],
            spacing=10,
        ),
        padding=ft.Padding(18, 14, 18, 14), border_radius=18,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent)),
    )


def _theme_swatch(t, entry, selected: bool, on_click) -> ft.Control:
    return ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    width=48, height=48, border_radius=24, bgcolor=entry.surface,
                    border=ft.Border.all(3 if selected else 1,
                                          t.accent if selected else ft.Colors.with_opacity(0.30, t.text_primary)),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(ft.Icons.CHECK_ROUNDED, color=entry.text_primary, size=20)
                    if selected else None,
                ),
                ft.Text(entry.label, size=FS.CAPTION, color=t.text_primary if selected else t.text_secondary,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ],
            spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        ink=True, on_click=on_click, padding=ft.Padding(4, 4, 4, 4), border_radius=12,
    )


def _row(t, icon, label: str, on_click=None) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon, color=t.accent, size=20),
                ft.Text(label, size=FS.SMALL, color=t.text_primary, font_family=AR_FONT, expand=True,
                        text_align=ft.TextAlign.RIGHT),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        padding=ft.Padding(4, 8, 4, 8), border_radius=10, ink=on_click is not None,
        on_click=on_click,
    )



def _contact_url(number: str) -> str:
    """A WhatsApp chat with a first line the user can edit; it names the
    version so a report can be traced to a build."""
    message = f"السلام عليكم، لدي ملاحظة على تطبيق {APP_NAME} (الإصدار {APP_VERSION}):\n"
    return f"https://wa.me/{number}?text={quote(message)}"


def _info_dialog(page: ft.Page, title: str, message: str) -> None:
    t = theme.active()
    page.show_dialog(ft.AlertDialog(
        rtl=True, bgcolor=t.panel_card,
        title=ft.Text(title, font_family=AR_FONT, color=t.text_on_page, size=FS.BODY),
        content=ft.Text(message, font_family=AR_FONT, color=t.text_muted_on_page, size=FS.SMALL),
        actions=[ft.TextButton(
            content=ft.Text("حسنًا", font_family=AR_FONT, color=t.text_on_page),
            on_click=lambda _: page.pop_dialog())],
    ))


def _permission_blocked_dialog(page: ft.Page, geo) -> None:
    """Android won't show the system prompt again after 'don't ask again' —
    the only way back is the app's settings page."""
    t = theme.active()

    async def _open(_=None):
        page.pop_dialog()
        await geo.open_app_settings()

    page.show_dialog(ft.AlertDialog(
        rtl=True, bgcolor=t.panel_card,
        title=ft.Text("الإذن مرفوض", font_family=AR_FONT, color=t.text_on_page, size=FS.BODY),
        content=ft.Text("تم منع الوصول إلى الموقع. فعّله من إعدادات التطبيق، أو اختر مدينتك يدويًا.",
                        font_family=AR_FONT, color=t.text_muted_on_page, size=FS.SMALL),
        actions=[
            ft.TextButton(content=ft.Text("إلغاء", font_family=AR_FONT, color=t.text_on_page),
                          on_click=lambda _: page.pop_dialog()),
            ft.TextButton(content=ft.Text("فتح الإعدادات", font_family=AR_FONT, color=t.text_on_page),
                          on_click=_open),
        ],
    ))


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()

    def _select_theme(theme_id: str, _=None):
        if theme_id == theme.get_active_id():
            return
        theme.set_active_id(theme_id)
        app.theme_repo.set_active_id(theme_id)
        app.rebuild()

    def _clear_favorites():
        app.favorites.clear_all()
        app.rebuild()

    def _confirm_clear_favorites(_=None):
        confirm_dialog(
            page,
            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
            title="مسح المفضلة",
            message="سيتم حذف جميع عناصر المفضلة نهائيًا، هل تريد المتابعة؟",
            confirm_label="مسح الكل",
            on_confirm=_clear_favorites,
        )


    def _apply_location():
        """Location changed: drop the cached day and rebuild (after the
        dialog's dismiss animation, as confirm_dialog does)."""
        app.prayer_schedule.invalidate()

        async def _later():
            await asyncio.sleep(0.1)
            app.rebuild()
        page.run_task(_later)

    def _pick_city(city_id: str):
        page.pop_dialog()
        app.location.set_city(city_id)
        _apply_location()

    def _open_city_picker(_=None):
        city_picker_dialog(page, app.content.cities, app.location.get().city.id, _pick_city)

    detecting = False

    async def _wait_until_enabled(geo, timeout_s: int = 120) -> bool:
        """After the user is sent to the device's location settings, poll
        until the service is switched on, so detection continues by itself."""
        for _ in range(timeout_s):
            await asyncio.sleep(1)
            try:
                if await geo.is_location_service_enabled():
                    return True
            except Exception:
                return False
        return False

    def _enable_location_dialog(geo):
        async def _go(_=None):
            page.pop_dialog()
            await geo.open_location_settings()
            if await _wait_until_enabled(geo):
                await _detect_location()

        page.show_dialog(ft.AlertDialog(
            rtl=True, bgcolor=t.panel_card, shape=ft.RoundedRectangleBorder(radius=24),
            title=ft.Text("فعّل الموقع", font_family=AR_FONT, color=t.text_on_page, size=FS.BODY),
            content=ft.Text("خدمة الموقع (GPS) متوقفة. فعّلها وسيتم تحديد موقعك تلقائيًا فور تشغيلها.",
                            font_family=AR_FONT, color=t.text_muted_on_page, size=FS.SMALL),
            actions=[
                ft.TextButton(content=ft.Text("إلغاء", font_family=AR_FONT, color=t.text_on_page),
                              on_click=lambda _: page.pop_dialog()),
                ft.TextButton(content=ft.Text("تفعيل الموقع", font_family=AR_FONT,
                                              color=t.text_on_page, weight=ft.FontWeight.BOLD),
                              on_click=_go),
            ],
        ))

    async def _detect_location(_=None):
        """Every press: make sure permission is granted (asking if it isn't)
        and the location service is on (sending the user to enable it if not),
        then pick the location automatically."""
        nonlocal detecting
        if detecting:
            return
        detecting = True
        try:
            import flet_geolocator as fg
            geo = next((s for s in page.services if isinstance(s, fg.Geolocator)), None)
            if geo is None:
                geo = fg.Geolocator()
                page.services.append(geo)
                page.update()
            granted = (fg.GeolocatorPermissionStatus.WHILE_IN_USE,
                       fg.GeolocatorPermissionStatus.ALWAYS)
            status = await geo.get_permission_status()
            if status not in granted:
                status = await geo.request_permission()
            if status == fg.GeolocatorPermissionStatus.DENIED_FOREVER:
                _permission_blocked_dialog(page, geo)
                return
            if status not in granted:
                _info_dialog(page, "الإذن مطلوب",
                             "اسمح للتطبيق بالوصول إلى الموقع لتحديد موقعك تلقائيًا، أو اختر مدينتك يدويًا.")
                return
            if not await geo.is_location_service_enabled():
                _enable_location_dialog(geo)
                return
            pos = await geo.get_current_position()
            if pos.latitude is None or pos.longitude is None:
                raise ValueError("no position")
            app.location.set_gps(float(pos.latitude), float(pos.longitude))
            _apply_location()
        except Exception:
            _info_dialog(page, "تعذّر تحديد الموقع",
                         "لم نتمكن من تحديد موقعك. يمكنك اختيار مدينتك يدويًا.")
        finally:
            detecting = False

    prayer_section = _section(t, "موقع مواقيت الصلاة", [
        location_card(t, app.location.get(), _detect_location, _open_city_picker),
    ])

    appearance_section = _section(t, "المظهر", [
        ft.Text("اختر المظهر الذي يناسبك، يتم تطبيقه فورًا", size=FS.CAPTION, color=t.text_secondary,
                font_family=AR_FONT, text_align=ft.TextAlign.RIGHT),
        ft.Row(
            [
                _theme_swatch(t, entry, entry.id == t.id,
                              on_click=(lambda e, tid=entry.id: _select_theme(tid, e)))
                for entry in THEMES.values()
            ],
            spacing=18, alignment=ft.MainAxisAlignment.CENTER,
        ),
    ])

    data_section = _section(t, "البيانات", [
        _row(t, ft.Icons.DELETE_OUTLINE_ROUNDED, "مسح المفضلة", on_click=_confirm_clear_favorites),
    ])

    _icon_glow = ft.Stack(
        [
            ft.Container(width=108, height=108, border_radius=54,
                         bgcolor=ft.Colors.with_opacity(0.07, t.accent),
                         alignment=ft.Alignment.CENTER),
            ft.Container(width=88, height=88, border_radius=44,
                         bgcolor=ft.Colors.with_opacity(0.10, t.accent),
                         alignment=ft.Alignment.CENTER),
            ft.Container(
                content=ft.Icon(ft.Icons.MOSQUE_ROUNDED, color=t.accent, size=34),
                width=72, height=72, border_radius=36,
                bgcolor=ft.Colors.with_opacity(0.16, t.accent),
                border=ft.Border.all(1.4, ft.Colors.with_opacity(0.45, t.accent)),
                alignment=ft.Alignment.CENTER,
            ),
        ],
        width=108, height=108, alignment=ft.Alignment.CENTER,
    )

    about_section = ft.Container(
        content=ft.Column(
            [
                ft.Column(
                    [
                        _icon_glow,
                        ft.Row(
                            [
                                ft.Text(APP_NAME, size=FS.TITLE, weight=ft.FontWeight.BOLD,
                                        color=t.text_primary, font_family=AR_FONT),
                                ft.Container(
                                    content=ft.Text(f"الإصدار {APP_VERSION}", size=FS.CAPTION,
                                                     weight=ft.FontWeight.BOLD, color=t.accent,
                                                     font_family=AR_FONT),
                                    padding=ft.Padding(10, 2, 10, 2), border_radius=20,
                                    bgcolor=ft.Colors.with_opacity(0.14, t.accent),
                                ),
                            ],
                            spacing=8, alignment=ft.MainAxisAlignment.CENTER,
                        ),
                        ft.Text(APP_TAGLINE, size=FS.CAPTION, color=t.text_secondary, font_family=AR_FONT,
                                text_align=ft.TextAlign.CENTER),
                    ],
                    spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Divider(color=ft.Colors.with_opacity(0.14, ft.Colors.WHITE), height=1),
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.FORMAT_QUOTE_ROUNDED, size=22,
                                    color=ft.Colors.with_opacity(0.55, t.accent)),
                            ft.Text("أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ", size=FS.SMALL,
                                    weight=ft.FontWeight.BOLD, color=t.text_primary,
                                    font_family=AR_FONT, text_align=ft.TextAlign.RIGHT,
                                    expand=True),
                        ],
                        spacing=10,
                    ),
                    padding=ft.Padding(14, 12, 14, 12), border_radius=14,
                    bgcolor=ft.Colors.with_opacity(0.06, ft.Colors.WHITE),
                    border=ft.Border.all(1, ft.Colors.with_opacity(0.16, t.accent)),
                ),
            ],
            spacing=18,
        ),
        padding=ft.Padding(20, 22, 20, 20), border_radius=18,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent)),
    )

    async def _contact(_=None):
        await ft.UrlLauncher().launch_url(_contact_url(app.content.whatsapp))

    contact_section = _section(t, "تواصل معنا", [
        ft.Text("لاقتراح تعديل أو الإبلاغ عن مشكلة", size=FS.CAPTION, color=t.text_secondary,
                font_family=AR_FONT, text_align=ft.TextAlign.RIGHT),
        _row(t, ft.Icons.CHAT_ROUNDED, "راسل المطوّر عبر واتساب", on_click=_contact),
    ])

    # Personalization first (most-used), identity/about in the middle,
    # the destructive data-clearing action last so it isn't the first
    # thing competing for attention on the screen.
    sections = [appearance_section, about_section, prayer_section]
    if app.content.whatsapp:
        sections.append(contact_section)
    body = ft.ListView(
        [*sections, data_section],
        spacing=14, padding=ft.Padding(14, 12, 14, 24), expand=True,
    )

    return ft.View(
        route="/settings",
        controls=[
            build_top_bar(page, "الإعدادات", back_route="/home"),
            body,
            build_nav_bar(page, active="/settings"),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
