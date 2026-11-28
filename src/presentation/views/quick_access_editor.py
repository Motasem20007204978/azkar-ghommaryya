"""QuickAccessEditorScreen — pick up to 6 Home quick-access destinations."""
from __future__ import annotations
import flet as ft

from core import theme
from core.theme import FS, AR_FONT
from data.quick_access import build_catalog
from presentation.controls.content_nav import icon
from presentation.controls.nav import build_top_bar, go

_MAX = 6
_ON_ACCENT_TEXT = "#1B1608"  # reliably dark against every theme's (light/mid) accent gold
_ARABIC_INDIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def _n(x: int) -> str:
    return str(x).translate(_ARABIC_INDIC_DIGITS)


def build(page: ft.Page, app) -> ft.View:
    t = theme.active()
    gold_40 = ft.Colors.with_opacity(0.40, t.accent)
    catalog = build_catalog(app.content)
    catalog_ids = {entry["id"] for entry in catalog}
    selected: list[str] = [i for i in app.quick_access.get_ids() if i in catalog_ids]

    counter_badge = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.CHECKLIST_ROUNDED, color=t.accent, size=17),
                ft.Text("", size=FS.SMALL, color=t.accent, weight=ft.FontWeight.BOLD, font_family=AR_FONT),
            ],
            spacing=6, alignment=ft.MainAxisAlignment.CENTER, tight=True,
        ),
        padding=ft.Padding(14, 7, 14, 7), border_radius=16,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface), border=ft.Border.all(1, gold_40),
        alignment=ft.Alignment.CENTER,
    )
    _lbl_counter = counter_badge.content.controls[1]

    chips: dict[str, dict] = {}

    def _chip_refs(entry: dict) -> dict:
        icon_ctrl = ft.Icon(icon(entry["icon"]), size=22)
        icon_badge = ft.Container(
            content=icon_ctrl, width=46, height=46, border_radius=23,
            alignment=ft.Alignment.CENTER,
        )
        check_ctrl = ft.Container(
            content=ft.Icon(ft.Icons.CHECK_ROUNDED, size=12, color=_ON_ACCENT_TEXT),
            width=18, height=18, border_radius=9, bgcolor=t.accent,
            alignment=ft.Alignment.CENTER, border=ft.Border.all(1.4, t.page_bg),
            visible=False,
        )
        label_ctrl = ft.Text(entry["label"].replace("\n", " "), size=FS.CAPTION, weight=ft.FontWeight.BOLD,
                              font_family=AR_FONT, text_align=ft.TextAlign.CENTER)
        badge_stack = ft.Stack(
            [icon_badge, ft.Container(content=check_ctrl, top=-2, left=-2)],
            width=46, height=46,
        )
        col = ft.Column([badge_stack, label_ctrl], spacing=8, tight=True,
                         horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        container = ft.Container(
            content=col, width=104, padding=ft.Padding(12, 16, 12, 14), border_radius=18,
            alignment=ft.Alignment.CENTER, ink=True,
            on_click=lambda e, iid=entry["id"]: _toggle(iid, e),
            animate=ft.Animation(140, ft.AnimationCurve.EASE_OUT),
        )
        return {
            "container": container, "icon_badge": icon_badge, "icon": icon_ctrl,
            "check": check_ctrl, "label": label_ctrl,
        }

    def _chip_style(item_id: str):
        # Never dim the whole container via `opacity=` for the "max reached"
        # blocked state — it stacks with icon_badge's own low-alpha tint and
        # t.surface's opacity, and in the dark theme (surface is near-black)
        # that compounding crushes the icon to near-invisible. Blocked state
        # is expressed with the theme's own dedicated muted tokens instead
        # (panel_card + text_muted_on_page — the same pairing dialogs.py
        # already uses for de-emphasized-but-legible text), never opacity.
        r = chips[item_id]
        is_selected = item_id in selected
        blocked = (not is_selected) and len(selected) >= _MAX
        c = r["container"]
        if is_selected:
            c.bgcolor = t.accent
            c.border = ft.Border.all(1.4, t.accent)
            c.shadow = ft.BoxShadow(blur_radius=12, spread_radius=0, offset=ft.Offset(0, 3),
                                     color=ft.Colors.with_opacity(0.28, t.accent))
        elif blocked:
            c.bgcolor = t.panel_card
            c.border = ft.Border.all(1, t.border_on_page)
            c.shadow = None  # flat/muted — deliberately doesn't float like an actionable chip
        else:
            c.bgcolor = ft.Colors.with_opacity(t.surface_opacity, t.surface)
            c.border = ft.Border.all(1, gold_40)
            c.shadow = ft.BoxShadow(blur_radius=8, spread_radius=0, offset=ft.Offset(0, 2),
                                     color=ft.Colors.with_opacity(0.16, ft.Colors.BLACK))

        if is_selected:
            r["icon_badge"].bgcolor = ft.Colors.with_opacity(0.22, _ON_ACCENT_TEXT)
            r["icon"].color = _ON_ACCENT_TEXT
            r["label"].color = _ON_ACCENT_TEXT
        elif blocked:
            r["icon_badge"].bgcolor = ft.Colors.with_opacity(0.12, t.text_muted_on_page)
            r["icon"].color = t.text_muted_on_page
            r["label"].color = t.text_muted_on_page
        else:
            r["icon_badge"].bgcolor = ft.Colors.with_opacity(0.16, t.accent)
            r["icon"].color = t.accent
            r["label"].color = t.text_primary
        r["check"].visible = is_selected

    def _toggle(item_id: str, _=None):
        if item_id in selected:
            selected.remove(item_id)
        elif len(selected) < _MAX:
            selected.append(item_id)
        else:
            return
        _lbl_counter.value = f"{_n(len(selected))} / {_n(_MAX)}"
        for iid in chips:
            _chip_style(iid)
        page.update()

    def _make_chip(entry: dict) -> ft.Container:
        chips[entry["id"]] = _chip_refs(entry)
        _chip_style(entry["id"])
        return chips[entry["id"]]["container"]

    grid = ft.Row(
        [_make_chip(entry) for entry in catalog],
        wrap=True, spacing=12, run_spacing=12,
        alignment=ft.MainAxisAlignment.CENTER, vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    def _save(_=None):
        app.quick_access.set_ids(selected)
        go(page, "/home")

    _lbl_counter.value = f"{_n(len(selected))} / {_n(_MAX)}"

    # Icon-only; "حفظ" stays as the tooltip / accessible name. The page_bg
    # ring and elevation keep it distinct from the gold selected chips.
    save_btn = ft.FloatingActionButton(
        icon=ft.Icons.CHECK_ROUNDED, tooltip="حفظ", on_click=_save,
        bgcolor=t.accent, foreground_color=_ON_ACCENT_TEXT, elevation=8,
        shape=ft.CircleBorder(side=ft.BorderSide(2, t.page_bg)),
    )

    intro_card = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.INFO_OUTLINE_ROUNDED, color=t.accent, size=20),
                # t.surface is the bg here, so text must pair with it via
                # text_secondary — text_muted_on_page pairs with page_bg/
                # panel_card instead and reads low-contrast against surface
                # in themes like "classic" (muted brown-tan on dark green).
                ft.Text("اختر حتى ٦ عناصر لعرضها في الوصول السريع بالرئيسية", size=FS.CAPTION,
                        color=t.text_secondary, font_family=AR_FONT,
                        text_align=ft.TextAlign.RIGHT, expand=True),
            ],
            spacing=10,
        ),
        padding=ft.Padding(14, 12, 14, 12), border_radius=16,
        bgcolor=ft.Colors.with_opacity(t.surface_opacity, t.surface), border=ft.Border.all(1, gold_40),
    )

    body = ft.Column(
        [
            intro_card,
            ft.Row([counter_badge], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(content=grid, padding=ft.Padding(0, 8, 0, 8),
                         alignment=ft.Alignment.CENTER, expand=False),
            # Scroll clearance so the last chip row can move above the
            # floating save button (56 high + 16 off the bottom).
            ft.Container(height=72),
        ],
        spacing=16, scroll=ft.ScrollMode.AUTO,
        # STRETCH (not CENTER): intro_card needs the full column width to
        # read as a full-width bar; the grid's own Row(wrap=True,
        # alignment=CENTER) then centers the chips within that full width.
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    layout = ft.Stack(
        [
            ft.Container(content=body, left=0, right=0, top=0, bottom=0),
            ft.Container(content=save_btn, left=0, bottom=16),
        ],
        expand=True,
    )

    return ft.View(
        route="/quick_access_editor",
        controls=[
            build_top_bar(page, "تعديل الوصول السريع", back_route="/home"),
            ft.Container(content=layout, padding=ft.Padding(16, 16, 16, 0), expand=True),
        ],
        padding=0,
        bgcolor=t.page_bg,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
