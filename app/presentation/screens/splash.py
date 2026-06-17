"""SplashScreen — visible while the rest of the app's screens are loading."""
from kivy.uix.screenmanager import Screen
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.image import Image
from kivy.graphics import Color, Ellipse, Rectangle, Line
from kivy.metrics import dp, sp
from kivy.clock import Clock
from kivy.animation import Animation

from core.constants import GOLD, image_path
from presentation.widgets.labels import ArabicLabel

_MIDNIGHT  = (0.04, 0.10, 0.20, 1.00)
_GOLD      = GOLD
_GOLD_DIM  = (_GOLD[0], _GOLD[1], _GOLD[2], 0.55)
_GOLD_SOFT = (_GOLD[0], _GOLD[1], _GOLD[2], 0.20)
_GOLD_GLOW = (_GOLD[0], _GOLD[1], _GOLD[2], 0.08)
_CREAM     = (0.94, 0.88, 0.74, 1.00)


class _GlowRings(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        cx, cy = self.center
        r = min(self.width, self.height) / 2
        with self.canvas:
            Color(*_GOLD_GLOW)
            Ellipse(pos=(cx - r * 1.55, cy - r * 1.55), size=(r * 3.1,  r * 3.1))
            Color(*_GOLD_SOFT)
            Ellipse(pos=(cx - r * 1.18, cy - r * 1.18), size=(r * 2.36, r * 2.36))
            Color(*_GOLD_DIM)
            Line(circle=(cx, cy, r * 1.10), width=dp(0.9))
            Color(*_GOLD_SOFT)
            Line(circle=(cx, cy, r * 1.28), width=dp(0.6))


class SplashScreen(Screen):

    def __init__(self, **kw):
        super().__init__(name="splash", **kw)
        self._ready      = False
        self._timer_done = False

        root = FloatLayout()

        # Background
        def _bg(*_):
            root.canvas.before.clear()
            with root.canvas.before:
                Color(*_MIDNIGHT)
                Rectangle(pos=root.pos, size=root.size)
                Color(1, 1, 1, 0.05)
                Rectangle(source=image_path("background_.png"),
                           pos=root.pos, size=root.size)
                Color(*_GOLD_SOFT)
                c = dp(80)
                Ellipse(pos=(root.right - c * 0.6, root.top - c * 0.6), size=(c, c))
                Ellipse(pos=(root.x - c * 0.4, root.y - c * 0.4), size=(c, c))
        root.bind(pos=_bg, size=_bg)
        _bg()

        # Glow rings behind the logo
        glow = _GlowRings(
            size_hint=(0.75, None),
            pos_hint={"center_x": 0.5, "center_y": 0.55},
        )
        glow.bind(width=lambda inst, w: setattr(inst, "height", w))
        root.add_widget(glow)

        # Logo — natural aspect ratio, no distortion
        root.add_widget(Image(
            source=image_path("splash.png"),
            size_hint=(0.70, 0.40),
            pos_hint={"center_x": 0.5, "center_y": 0.55},
            allow_stretch=True,
            keep_ratio=True,
        ))

        # Verse — bottom
        root.add_widget(ArabicLabel(
            text="أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ",
            font_size=sp(18), color=_CREAM,
            size_hint=(0.88, None), height=sp(38),
            pos_hint={"center_x": 0.5, "center_y": 0.08},
        ))

        self.add_widget(root)

    def mark_ready(self):
        self._ready = True
        self._try_navigate()

    def on_enter(self, *_):
        Clock.schedule_once(self._on_timer_done, 5)

    def _on_timer_done(self, _dt):
        self._timer_done = True
        self._try_navigate()

    def _try_navigate(self):
        if not (self._timer_done and self._ready):
            return
        Animation(opacity=0, duration=0.4, t="in_quad").start(self)
        Clock.schedule_once(
            lambda *_: setattr(self.manager, "current", "home"), 0.45
        )
