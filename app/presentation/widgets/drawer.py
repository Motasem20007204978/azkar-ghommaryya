"""Right-side navigation drawer overlay."""
from kivy.uix.modalview import ModalView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, Rectangle, Line
from kivy.metrics import dp, sp
from kivymd.uix.label import MDIcon

from core.constants import GOLD, TEXT_LT
from core.arabic import ar
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import _navigate


_MENU_ITEMS = [
    ("الأذكار",  "azkar_menu"),
    ("الأوراد",  "awrad_menu"),
    ("الأدعية",  "adiya"),
    ("الأحزاب",  "ahzab"),
]

_PANEL_COLOR = (0.07, 0.22, 0.09, 1.0)
_PANEL_W     = dp(260)


class _CloseBtn(ButtonBehavior, AnchorLayout):
    def __init__(self, on_close, **kw):
        kw.setdefault("size_hint", (None, None))
        kw.setdefault("size", (dp(44), dp(44)))
        kw.setdefault("anchor_x", "center")
        kw.setdefault("anchor_y", "center")
        super().__init__(**kw)
        self._cb = on_close
        self.add_widget(MDIcon(
            icon="close", font_size=sp(24),
            theme_text_color="Custom", text_color=(1, 1, 1, 0.75),
            halign="center", valign="middle",
        ))
        self.bind(on_press=lambda _: self._cb())


class _MenuItem(ButtonBehavior, BoxLayout):
    def __init__(self, label, target, drawer, **kw):
        super().__init__(orientation="horizontal",
                         size_hint_y=None, height=dp(68),
                         padding=[dp(20), 0], **kw)
        self._target = target
        self._drawer = drawer
        # Right-aligned label (RTL: text starts from right)
        self.add_widget(ArabicLabel(
            text=label, font_size=sp(20), bold=True,
            color=TEXT_LT, halign="right"))
        self.bind(on_press=self._tap)

    def _tap(self, *_):
        self._drawer.dismiss()
        _navigate(self._target)


class _DimOverlay(ButtonBehavior, Widget):
    """Transparent left area — tap to close drawer."""
    def __init__(self, on_close, **kw):
        super().__init__(**kw)
        self._cb = on_close
        with self.canvas:
            Color(0, 0, 0, 0.50)
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(
            pos=lambda w, *_: setattr(self._rect, "pos", w.pos),
            size=lambda w, *_: setattr(self._rect, "size", w.size),
        )
        self.bind(on_press=lambda _: self._cb())


class SideDrawer(ModalView):
    """Right-side navigation panel with dim overlay on the left."""

    def __init__(self, **kw):
        kw["background_color"] = (0, 0, 0, 0)
        kw["background"]       = ""
        kw["auto_dismiss"]     = True
        super().__init__(**kw)

        # Horizontal split: dim overlay (left) | dark panel (right)
        row = BoxLayout(orientation="horizontal")

        # Left: dim tap-to-close area
        row.add_widget(_DimOverlay(on_close=self.dismiss))

        # Right: dark panel (fixed width)
        panel = BoxLayout(orientation="vertical",
                          size_hint=(None, 1), width=_PANEL_W)
        with panel.canvas.before:
            Color(*_PANEL_COLOR)
            self._panel_bg = Rectangle(pos=panel.pos, size=panel.size)
        panel.bind(
            pos=lambda w, *_: setattr(self._panel_bg, "pos", w.pos),
            size=lambda w, *_: setattr(self._panel_bg, "size", w.size),
        )

        # ── X close button (left-aligned inside panel = near the edge) ─
        top = BoxLayout(size_hint_y=None, height=dp(64),
                        padding=[dp(8), dp(10)])
        top.add_widget(_CloseBtn(on_close=self.dismiss))
        top.add_widget(Widget())
        panel.add_widget(top)

        panel.add_widget(self._make_divider())

        # ── Menu items ────────────────────────────────────────────────
        for label, target in _MENU_ITEMS:
            panel.add_widget(_MenuItem(label, target, self))
            panel.add_widget(self._make_divider())

        panel.add_widget(Widget())  # push items up
        row.add_widget(panel)
        self.add_widget(row)

    @staticmethod
    def _make_divider():
        div = Widget(size_hint_y=None, height=dp(1))

        def _draw(w, *_):
            w.canvas.clear()
            with w.canvas:
                Color(1, 1, 1, 0.10)
                Line(points=[w.x + dp(8), w.center_y,
                             w.right - dp(8), w.center_y],
                     width=dp(0.8))

        div.bind(pos=_draw, size=_draw)
        return div
