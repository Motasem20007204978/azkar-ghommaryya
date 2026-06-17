"""
Screenshot harness — captures splash.png and home.png then exits.

Usage (from project root):
    uv run python tools/screenshot.py
"""
import os
import sys

_APP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app")
sys.path.insert(0, _APP_DIR)

os.environ.setdefault("KIVY_NO_ENV_CONFIG", "1")
os.environ["KIVY_NO_CONSOLELOG"] = "1"

from kivy.core.window import Window
Window.size = (390, 844)
Window.clearcolor = (7 / 255, 17 / 255, 30 / 255, 1)

import core.constants  # noqa: F401

from kivy.clock import Clock
from kivy.uix.screenmanager import NoTransition

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

from application import ShadiliApp

app = ShadiliApp()


def _shot(name, _dt):
    """Export the current screen widget tree to PNG (works without GPU context)."""
    path = os.path.join(OUT_DIR, name)
    screen = app.root.current_screen
    # Schedule one extra frame so layout/canvas updates have been applied
    Clock.schedule_once(lambda dt: _do_export(screen, path), 0)


def _do_export(screen, path):
    screen.export_to_png(path)
    print(f"Saved: {path}")


def _go_home(_dt):
    if app.root.has_screen("home"):
        app.root.transition = NoTransition()
        app.root.current = "home"


def _stop(_dt):
    app.stop()


# Timeline
#  1.2s  — splash fully faded in               → screenshot
#  3.1s  — jump to home (screens ready by now)
#  4.5s  — home fully rendered                 → screenshot
#  5.0s  — exit
Clock.schedule_once(lambda dt: _shot("splash.png", dt), 1.2)
Clock.schedule_once(_go_home,                            3.1)
Clock.schedule_once(lambda dt: _shot("home.png",   dt), 4.5)
Clock.schedule_once(_stop,                               5.0)

app.run()
