"""QuickAccessEditorScreen — pick up to 6 Home quick-access destinations."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import AR_FONT
from data.quick_access import QUICK_ACCESS_CATALOG
from presentation.controls.nav import build_top_bar, go

_MAX = 6
_ON_ACCENT_TEXT = "#1B1608"  # reliably dark against every theme's (light/mid) accent gold


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()
    selected: list[str] = list(app.quick_access.get_ids())

    _lbl_counter = ft.Text("", size=14, color=t.accent, weight=ft.FontWeight.BOLD,
                            font_family=AR_FONT, text_align=ft.TextAlign.CENTER)
    chips: dict[str, ft.Container] = {}

    def _chip_style(container: ft.Container, item_id: str):
        is_selected = item_id in selected
        blocked = (not is_selected) and len(selected) >= _MAX
        container.bgcolor = t.accent if is_selected else ft.Colors.with_opacity(t.surface_opacity, t.surface)
        container.border = None if is_selected else ft.Border.all(1, ft.Colors.with_opacity(0.40, t.accent))
        container.opacity = 0.4 if blocked else 1.0
        col = container.content
        icon_ctrl, label_ctrl = col.controls
        icon_ctrl.color = _ON_ACCENT_TEXT if is_selected else t.accent
        label_ctrl.color = _ON_ACCENT_TEXT if is_selected else t.text_primary

    def _toggle(item_id: str, _=None):
        if item_id in selected:
            selected.remove(item_id)
        elif len(selected) < _MAX:
            selected.append(item_id)
        else:
            return
        _lbl_counter.value = f"{len(selected)} / {_MAX}"
        for iid, c in chips.items():
            _chip_style(c, iid)
        page.update()

    def _make_chip(entry: dict) -> ft.Container:
        col = ft.Column(
            [
                ft.Icon(entry["icon"], size=24),
                ft.Text(entry["label"].replace("\n", " "), size=13, weight=ft.FontWeight.BOLD,
                        font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            ],
            spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        c = ft.Container(
            content=col, width=100, padding=ft.Padding(10, 14, 10, 14), border_radius=16,
            alignment=ft.Alignment.CENTER, ink=True,
            on_click=lambda e, iid=entry["id"]: _toggle(iid, e),
        )
        chips[entry["id"]] = c
        _chip_style(c, entry["id"])
        return c

    grid = ft.Row(
        [_make_chip(entry) for entry in QUICK_ACCESS_CATALOG],
        wrap=True, spacing=12, run_spacing=12, alignment=ft.MainAxisAlignment.CENTER,
    )

    def _save(_=None):
        app.quick_access.set_ids(selected)
        go(page, "/home")

    _lbl_counter.value = f"{len(selected)} / {_MAX}"

    save_btn = ft.Container(
        content=ft.Text("حفظ", size=18, weight=ft.FontWeight.BOLD, color=t.page_bg,
                         font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
        height=52, border_radius=14, bgcolor=t.accent, alignment=ft.Alignment.CENTER,
        ink=True, on_click=_save,
    )

    body = ft.Column(
        [
            ft.Text("اختر حتى ٦ عناصر لعرضها في الوصول السريع بالرئيسية", size=14,
                    color=t.text_muted_on_page, font_family=AR_FONT, text_align=ft.TextAlign.CENTER),
            _lbl_counter,
            ft.Container(content=grid, padding=ft.Padding(0, 8, 0, 8)),
            ft.Container(expand=True),
            save_btn,
        ],
        spacing=16, expand=True, scroll=ft.ScrollMode.AUTO,
    )

    return ft.View(
        route="/quick_access_editor",
        controls=[
            build_top_bar(page, "تعديل الوصول السريع", back_route="/home"),
            ft.Container(content=body, padding=ft.Padding(16, 16, 16, 16), expand=True),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
