"""App-wide theme system: font/asset paths + a small set of switchable
palettes ("Theme"s).

Every screen reads colors via `theme.active()` (or the `theme.<FIELD>`
module-level accessors below) **at build time** rather than importing
plain string constants — Flet views are rebuilt from scratch on every
route change (see main.py's route_change), and `app.rebuild()` forces one
even when the route doesn't change, so switching the active theme takes
effect immediately without restarting the app.
"""
from __future__ import annotations
import os
from dataclasses import dataclass

_HERE = os.path.dirname(os.path.abspath(__file__))       # src/core/
_SRC = os.path.dirname(_HERE)                              # src/
_ROOT = os.path.dirname(_SRC)                              # project root

ASSETS_DIR = os.path.join(_ROOT, "assets")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")

AMIRI_REG = os.path.join(FONTS_DIR, "Amiri-Regular.ttf")
AMIRI_BOLD = os.path.join(FONTS_DIR, "Amiri-Bold.ttf")

AR_FONT = "Amiri"


class FS:
    """Type scale for every ft.Text in the app. Amiri renders small for its
    point size (tall ascenders, low x-height), so the floor is generous —
    tune readability here rather than per screen. Display numerals (tasbih
    counters, prayer name) stay as literal sizes at their call sites."""
    CAPTION = 15   # hints, nav labels, chips, secondary metadata
    SMALL = 16     # supporting lines, subtitles, buttons in dense rows
    BODY = 18      # dialog messages, list text, buttons
    TITLE = 20     # card / list-item titles, dialog titles
    HEADING = 22   # screen headers, the app name, prominent card titles
    READING = 22   # long-form reader passages (adiya / ahzab / awrad / dhikr)

# Flet loads fonts via page.fonts = {"name": "path_or_url"}; served as
# assets, so paths are relative to the assets_dir passed to ft.app().
FONTS = {
    "Amiri": "fonts/Amiri-Regular.ttf",
    "Amiri-Bold": "fonts/Amiri-Bold.ttf",
}


def image_asset(name: str) -> str:
    """Path relative to the Flet assets dir, for ft.Image(src=...)."""
    return f"images/{name}"


# ── Theme model ──────────────────────────────────────────────────────────
#
# Two "surface families":
#   • `page_bg` / `panel_card` — the light-ish parchment page and the small
#     white-ish cards/pills/dialogs that sit on top of it (tasbih screen,
#     alert dialogs, quick-access chips). Text on these uses `text_on_page`
#     / `text_muted_on_page`.
#   • `surface` — the colourful brand surface used for the nav/header bar
#     and the dark content cards on Home/Favorites/Settings. Text on it
#     uses `text_primary` / `text_secondary`.
#   `amber` is the wird-card background; `accent` / `accent_on_page` are the
#   gold accent tuned separately for each surface family (a single gold
#   rarely has enough contrast on both a dark card and a cream page).

@dataclass(frozen=True)
class Theme:
    id: str
    label: str
    page_bg: str
    panel_card: str
    border_on_page: str
    text_on_page: str
    text_muted_on_page: str
    accent_on_page: str
    surface: str
    surface_opacity: float
    text_primary: str
    text_secondary: str
    accent: str
    amber: str


THEMES: dict[str, Theme] = {
    "classic": Theme(
        id="classic", label="كلاسيكي",
        page_bg="#F7F1E6", panel_card="#FFFFFF", border_on_page="#E6DCC0",
        text_on_page="#123817", text_muted_on_page="#8C7357", accent_on_page="#A9701F",
        surface="#123817", surface_opacity=0.90,
        text_primary="#F0E0BD", text_secondary="#B29E80",
        accent="#C78F1F", amber="#703B0A",
    ),
    "dark": Theme(
        id="dark", label="داكن",
        page_bg="#15140F", panel_card="#221F17", border_on_page="#3A3527",
        text_on_page="#EDE4CF", text_muted_on_page="#A89A7B", accent_on_page="#D9A93C",
        surface="#1E1E1E", surface_opacity=0.94,
        text_primary="#F0E6D2", text_secondary="#9C8F72",
        accent="#D9A93C", amber="#5A3309",
    ),
    "light": Theme(
        id="light", label="فاتح",
        page_bg="#FBF8F1", panel_card="#FFFFFF", border_on_page="#E2D9C4",
        text_on_page="#2E4A32", text_muted_on_page="#6E7E68", accent_on_page="#9C6A1A",
        surface="#3E6B45", surface_opacity=0.92,
        text_primary="#FBF8F1", text_secondary="#D6E2D2",
        accent="#E4B24A", amber="#8C4E12",
    ),
}

DEFAULT_THEME_ID = "classic"

_active_id = DEFAULT_THEME_ID


def active() -> Theme:
    return THEMES[_active_id]


def set_active_id(theme_id: str) -> None:
    global _active_id
    _active_id = theme_id if theme_id in THEMES else DEFAULT_THEME_ID


def get_active_id() -> str:
    return _active_id
