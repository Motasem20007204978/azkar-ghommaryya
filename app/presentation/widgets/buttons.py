"""Reusable button widgets."""
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.metrics import dp, sp
from core.constants import AR_FONT, CARD_BG, GOLD, NAV_BG
from core.arabic import ar


class GoldButton(Button):
    """Dark card button with a gold border — matches the nav-dark palette."""

    _reshaping = False

    def __init__(self, **kw):
        kw.setdefault("font_name",        AR_FONT)
        kw.setdefault("background_color", (0, 0, 0, 0))
        kw.setdefault("color",            GOLD)
        kw.setdefault("font_size",        sp(16))
        kw.setdefault("bold",             True)
        kw.setdefault("halign",           "center")
        super().__init__(**kw)
        self.bind(pos=self._draw, size=self._draw)

    def on_text(self, _, value):
        if self._reshaping:
            return
        self._reshaping = True
        self.text = ar(value)
        self._reshaping = False

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*CARD_BG)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])
            Color(GOLD[0], GOLD[1], GOLD[2], 0.55)
            Line(rounded_rectangle=(self.x, self.y, self.width, self.height,
                                    dp(12)),
                 width=dp(1.2))


class TapButton(Button):
    """Large circular gold button for tasbih / counter screens."""

    def __init__(self, label: str = "سبّح", **kw):
        kw.setdefault("background_color", (0, 0, 0, 0))
        kw.setdefault("color",            NAV_BG)
        kw.setdefault("bold",             True)
        kw.setdefault("font_size",        sp(26))
        kw.setdefault("font_name",        AR_FONT)
        kw.setdefault("text",             ar(label))
        super().__init__(**kw)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        r = min(self.width, self.height) / 2
        with self.canvas.before:
            Color(*GOLD)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
