"""
أذكار الشاذلية — entry point
=============================
Run:
    cd app
    python main.py

Or from the project root:
    python -m app.main
"""
import sys
import os

# Make app/ importable as the root package (core, data, domain, presentation)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ.setdefault("KIVY_NO_ENV_CONFIG", "1")

# ── Kivy window config (must happen before any kivy widget import) ──
from kivy.core.window import Window

Window.size = (350, 550)
Window.clearcolor = (0.03, 0.13, 0.06, 1)   # deep forest green

# ── core.constants registers Amiri fonts as a side-effect of import ─
import core.constants  # noqa: F401

# ── Launch ──────────────────────────────────────────────────────────
from application import ShadiliApp

if __name__ == "__main__":
    ShadiliApp().run()
