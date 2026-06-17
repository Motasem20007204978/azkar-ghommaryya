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
ICONS_DIR   = os.path.join(ASSETS_DIR, "icons")
IMAGES_DIR  = os.path.join(ASSETS_DIR, "images")
BUTTONS_DIR = os.path.join(ASSETS_DIR, "buttons")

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
NAV_BG       = (0.03, 0.13, 0.06, 0.96)   # deep forest green           nav / top bar
CARD_BG      = (0.03, 0.13, 0.06, 0.90)   # deep forest green           all cards
SAGE_CARD    = (0.03, 0.13, 0.06, 0.88)   # deep forest green           quick-access cards
GREEN_BG     = (0.05, 0.22, 0.11, 1.00)   # medium forest green         prayer card
AMBER_BG     = (0.44, 0.23, 0.04, 1.00)   # deep amber                  wird card
GOLD         = (0.78, 0.56, 0.12, 1.00)   # warm gold accent
GOLD_40      = (0.78, 0.56, 0.12, 0.40)
GOLD_13      = (0.78, 0.56, 0.12, 0.13)
TEXT_LT      = (0.94, 0.88, 0.74, 1.00)   # warm beige    main content on dark green
TEXT_DIM     = (0.70, 0.62, 0.50, 1.00)   # muted beige   secondary on dark green
DEEP_GREEN   = (0.04, 0.18, 0.08, 1.00)   # deep green accent (buttons etc.)
TEXT_ON_DARK = (0.94, 0.88, 0.74, 1.00)   # same as TEXT_LT — nav icon labels
WHITE        = (1, 1, 1, 1)


def icon_path(name: str) -> str:
    return os.path.join(ICONS_DIR, name)


def image_path(name: str) -> str:
    return os.path.join(IMAGES_DIR, name)
