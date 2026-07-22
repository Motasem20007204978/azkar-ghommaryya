"""App-wide palette and font constants for the Flet port.

Mirrors app/core/constants.py's colors (same source values, converted to
hex + a separate opacity, since Flet colors are "#RRGGBBAA" strings or
ft.Colors.with_opacity(alpha, hex)).
"""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))       # flet_app/core/
_FLET_APP = os.path.dirname(_HERE)                         # flet_app/
_ROOT = os.path.dirname(_FLET_APP)                         # project root

ASSETS_DIR = os.path.join(_ROOT, "assets")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")

AMIRI_REG = os.path.join(FONTS_DIR, "Amiri-Regular.ttf")
AMIRI_BOLD = os.path.join(FONTS_DIR, "Amiri-Bold.ttf")

AR_FONT = "Amiri"

# Flet loads fonts via page.fonts = {"name": "path_or_url"}; served as
# assets, so paths are relative to the assets_dir passed to ft.app().
FONTS = {
    "Amiri": "fonts/Amiri-Regular.ttf",
    "Amiri-Bold": "fonts/Amiri-Bold.ttf",
}


def image_asset(name: str) -> str:
    """Path relative to the Flet assets dir, for ft.Image(src=...)."""
    return f"images/{name}"


# ── Color palette — parchment page · dark green containers · gold + beige ──
NAV_BG = "#123817"      # forest green — nav / top bar
CARD_BG = "#123817"     # forest green — all cards (use with CARD_BG_OPACITY)
CARD_BG_OPACITY = 0.90
SAGE_CARD = "#123817"
SAGE_CARD_OPACITY = 0.88
AMBER_BG = "#703B0A"    # deep amber — wird card
GOLD = "#C78F1F"        # warm gold accent
TEXT_LT = "#F0E0BD"     # warm beige — main content on dark green
TEXT_DIM = "#B29E80"    # muted beige — secondary on dark green
DEEP_GREEN = "#123817"
WHITE = "#FFFFFF"

# Tasbih screen palette
COLOR_CREAM = "#F7F1E6"
COLOR_GOLD = "#A9701F"
COLOR_TAN_BORDER = "#E6DCC0"
MUTED_BROWN = "#8C7357"
