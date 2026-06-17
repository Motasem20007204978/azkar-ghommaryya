"""ArabicLabel — auto-reshapes text and applies bidi ordering."""
from kivy.uix.label import Label
from kivy.core.window import Window
from kivy.metrics import sp
from core.constants import AR_FONT, TEXT_LT
from core.arabic import ar


class ArabicLabel(Label):
    """Label that reshapes Arabic on every text assignment.

    Defaults:  Amiri font · right-aligned · warm off-white colour.
    Callers can override any default via keyword arguments.
    """

    _reshaping = False   # guard against infinite recursion in on_text

    def __init__(self, **kw):
        kw.setdefault("font_name",  AR_FONT)
        kw.setdefault("font_size",  sp(16))
        kw.setdefault("color",      TEXT_LT)
        kw.setdefault("halign",     "center")
        kw.setdefault("valign",     "middle")
        kw.setdefault("text_size",  (Window.width * 0.9, None))
        super().__init__(**kw)
        self.bind(size=lambda *_: setattr(self, "text_size", (self.width, None)))

    def on_text(self, _, value):
        if self._reshaping:
            return
        self._reshaping = True
        self.text = ar(value)
        self._reshaping = False
