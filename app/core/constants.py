"""
App-wide constants: asset paths, color palette, font registration.
Import this module early (after kivy.core.window) so fonts are registered
before any widget is constructed.
"""
import os
from kivy.core.text import LabelBase

# ── Paths ────────────────────────────────────────────────────────────
_HERE    = os.path.dirname(os.path.abspath(__file__))   # app/core/
_APP     = os.path.dirname(_HERE)                        # app/
_ROOT    = os.path.dirname(_APP)                         # project root

ASSETS_DIR  = os.path.join(_ROOT, "assets")
FONTS_DIR   = os.path.join(ASSETS_DIR, "fonts")
IMAGES_DIR  = os.path.join(ASSETS_DIR, "images")

AMIRI_REG  = os.path.join(FONTS_DIR, "Amiri-Regular.ttf")
AMIRI_BOLD = os.path.join(FONTS_DIR, "Amiri-Bold.ttf")

# Register Amiri as both 'Amiri' and as the Kivy default 'Roboto' so every
# widget renders connected Arabic letters without per-widget font overrides.
for _name in ("Amiri", "Roboto"):
    LabelBase.register(name=_name, fn_regular=AMIRI_REG, fn_bold=AMIRI_BOLD)

AR_FONT = "Amiri"


# ── Color palette — parchment page · dark green containers · gold + beige ─
#
# Page background : assets/images/background_.png  (warm cream parchment)
# Containers      : deep forest green — nav bar, top bar, all cards
# Content in containers : warm beige TEXT_LT / muted beige TEXT_DIM
# Accents         : GOLD (warm gold) on all dark backgrounds
#
NAV_BG       = (0.07, 0.22, 0.09, 1.00)   # forest green                nav / top bar
CARD_BG      = (0.07, 0.22, 0.09, 0.90)   # forest green                all cards
SAGE_CARD    = (0.07, 0.22, 0.09, 0.88)   # forest green                quick-access cards
GREEN_BG     = (0.07, 0.22, 0.09, 1.00)   # forest green                prayer card
AMBER_BG     = (0.44, 0.23, 0.04, 1.00)   # deep amber                  wird card
GOLD         = (0.78, 0.56, 0.12, 1.00)   # warm gold accent
GOLD_40      = (0.78, 0.56, 0.12, 0.40)
GOLD_13      = (0.78, 0.56, 0.12, 0.13)
TEXT_LT      = (0.94, 0.88, 0.74, 1.00)   # warm beige    main content on dark green
TEXT_DIM     = (0.70, 0.62, 0.50, 1.00)   # muted beige   secondary on dark green
DEEP_GREEN   = (0.07, 0.22, 0.09, 1.00)   # forest green accent (buttons etc.)
TEXT_ON_DARK = (0.94, 0.88, 0.74, 1.00)   # same as TEXT_LT — nav icon labels
WHITE        = (1, 1, 1, 1)

# Misbaha (tasbih) screen redesign — new names, distinct from the palette
# above (used only where this exact tone is called for).
COLOR_CREAM       = (0.969, 0.945, 0.902, 1.00)  # warm cream page background
COLOR_GOLD        = (0.663, 0.439, 0.122, 1.00)  # #a9701f — ring fill / accent
COLOR_TAN_BORDER  = (0.902, 0.863, 0.753, 1.00)  # #e6dcc0 — card border / ring track
MUTED_BROWN       = (0.55, 0.45, 0.34, 1.00)     # unselected pill / muted label text


def image_path(name: str) -> str:
    return os.path.join(IMAGES_DIR, name)
