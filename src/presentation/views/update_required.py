"""UpdateRequiredScreen — replaces every screen while a required update is
pending (see updater.forced_update). No navigation: system back closes the
app. Without a fresh server answer there is no link, only a retry button.
Install steps and an optional help link are for users who get stuck.
"""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT

INSTALL_STEPS = (
    "خطوات التثبيت:\n"
    "١. اضغط «تحديث» ونزّل الملف.\n"
    "٢. افتح الملف من «التنزيلات».\n"
    "٣. إذا طلب الهاتف الإذن، فعّل «السماح من هذا المصدر» ثم اضغط «تثبيت».\n"
    "إذا لم يكتمل التثبيت، تأكد من وجود مساحة كافية ثم أعد المحاولة."
)


def build(page: ft.Page, meta, on_retry) -> ft.View:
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
    def _button(label: str, on_click) -> ft.Control:
        return ft.TextButton(
            content=ft.Text(label, font_family=AR_FONT, size=FS.BODY,
                            color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
            on_click=on_click, width=180,
            style=ft.ButtonStyle(bgcolor=gold, shape=ft.RoundedRectangleBorder(radius=12),
                                 padding=ft.Padding(24, 12, 24, 12)),
        )

    if meta.drive_url:
        content.append(_button("تحديث", _open))
    else:
        status = _line("لتحميل التحديث يلزم الاتصال بالإنترنت.", FS.BODY, t.text_muted_on_page)

        async def _retry(_=None):
            status.value = "جارٍ التحقق..."
            page.update()
            await on_retry()
            # A successful check replaces this screen; still here means it failed.
            if page.views and page.views[-1] is view:
                status.value = "تعذّر الاتصال. تحقق من الإنترنت ثم أعد المحاولة."
                page.update()

        content += [status, _button("إعادة المحاولة", _retry)]

    content.append(_line(INSTALL_STEPS, FS.SMALL, t.text_muted_on_page))
    if meta.help_url.startswith("https://"):
        async def _help(_=None):
            await ft.UrlLauncher().launch_url(meta.help_url)

        content.append(ft.TextButton(
            content=ft.Text("تواصل معنا", font_family=AR_FONT, size=FS.BODY, color=gold,
                            weight=ft.FontWeight.BOLD),
            on_click=_help))

    view = ft.View(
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
    return view
