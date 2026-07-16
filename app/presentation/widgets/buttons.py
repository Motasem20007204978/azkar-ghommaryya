"""Reusable button widgets."""
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivymd.uix.button import MDFlatButton
from kivymd.uix.behaviors import CircularRippleBehavior
from core.constants import AR_FONT, CARD_BG, GOLD, NAV_BG
from core.arabic import ar


class GoldButton(MDFlatButton):
    """Dark card button with a gold border — matches the nav-dark palette."""

    _reshaping = False

    def __init__(self, **kw):
        kw.setdefault("font_name",        AR_FONT)
        kw.setdefault("md_bg_color",      CARD_BG)
        kw.setdefault("line_color",       GOLD)
        kw.setdefault("theme_text_color", "Custom")
        kw.setdefault("text_color",       GOLD)
        kw.setdefault("font_size",        sp(16))
        kw.setdefault("halign",           "center")
        super().__init__(**kw)

    def on_text(self, _, value):
        if self._reshaping:
            return
        self._reshaping = True
        self.text = ar(value)
        self._reshaping = False


class TapButton(CircularRippleBehavior, Button):
    """Large circular gold button for tasbih / counter screens."""

    def __init__(self, label: str = "سبّح", **kw):
        kw.setdefault("background_color", (0, 0, 0, 0))
        kw.setdefault("color",            NAV_BG)
        kw.setdefault("bold",             True)
        kw.setdefault("font_size",        sp(26))
        kw.setdefault("font_name",        AR_FONT)
        kw.setdefault("text",             ar(label))
        super().__init__(**kw)
        self.ripple_color = (1, 1, 1, 0.25)
        # Draw the ripple on canvas.after so our own canvas.before.clear()
        # in _draw() (triggered on every resize) can never wipe a
        # mid-animation ripple.
        self.ripple_canvas_after = True
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        r = min(self.width, self.height) / 2
        with self.canvas.before:
            Color(*GOLD)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
