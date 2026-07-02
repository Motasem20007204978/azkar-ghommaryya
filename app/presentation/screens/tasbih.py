"""TasbihScreen — misbaha / dhikr counter, dark green theme."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.metrics import dp, sp
from kivymd.uix.label import MDIcon

from core.constants import GOLD, GOLD_40, TEXT_LT, TEXT_DIM, CARD_BG, NAV_BG, DEEP_GREEN
from presentation.widgets.backgrounds import navy_bg
from core.arabic import ar, ar_num
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import NavBar


# ── Palette ────────────────────────────────────────────────────────────────
_BG        = DEEP_GREEN                              # page background (green)
_FLD_BG    = CARD_BG                                 # field fill (same green, 0.90 α)
_FLD_BDR   = (GOLD[0], GOLD[1], GOLD[2], 0.70)      # field border — visible gold
_RING_DARK = (GOLD[0]*0.60, GOLD[1]*0.60, GOLD[2]*0.60, 1.00)  # dark amber outer ring
_RING_MID  = (GOLD[0]*0.78, GOLD[1]*0.78, GOLD[2]*0.78, 1.00)  # medium amber depth layer
_RING_IN   = TEXT_LT                                 # cream inner fill
_COUNT_CLR = DEEP_GREEN                              # dark green text on cream
_SUB_CLR   = TEXT_DIM                                # "واصل" muted label

_DHIKR  = [
    "سُبْحَانَ اللَّهِ",
    "الْحَمْدُ لِلَّهِ",
    "اللَّهُ أَكْبَرُ",
    "لَا إِلَٰهَ إِلَّا اللَّهُ",
    "أَسْتَغْفِرُ اللَّهَ",
]
_TARGETS = [33, 99, 100]


# ── Helpers ────────────────────────────────────────────────────────────────

def _field_bg(widget):
    """Dark-green rounded field with subtle gold border."""
    def _d(*_):
        widget.canvas.before.clear()
        with widget.canvas.before:
            Color(*_FLD_BG)
            RoundedRectangle(pos=(widget.x, widget.y + dp(8)),
                             size=(widget.width, widget.height - dp(8)),
                             radius=[dp(10)])
            Color(*_FLD_BDR)
            Line(rounded_rectangle=(widget.x, widget.y + dp(8),
                                    widget.width, widget.height - dp(8),
                                    dp(10)),
                 width=dp(1))
    widget.bind(pos=_d, size=_d)
    _d()


# ── Widgets ────────────────────────────────────────────────────────────────

class _Ring(Widget):
    """3-layer ring: dark brown outer → mid-brown → cream inner."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        cx, cy = self.center
        r  = min(self.width, self.height) * 0.44
        ir = r - dp(30)
        m  = dp(9)
        with self.canvas:
            # drop shadow
            Color(0, 0, 0, 0.32)
            Ellipse(pos=(cx - r + dp(3), cy - r - dp(7)), size=(r * 2, r * 2))
            # outer ring — dark amber (GOLD × 0.60)
            Color(*_RING_DARK)
            Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
            # middle ring — medium amber for depth (GOLD × 0.78)
            Color(*_RING_MID)
            Ellipse(pos=(cx - r + m, cy - r + m),
                    size=((r - m) * 2, (r - m) * 2))
            # inner fill — warm cream (TEXT_LT)
            Color(*_RING_IN)
            Ellipse(pos=(cx - ir, cy - ir), size=(ir * 2, ir * 2))


class _DhikrPicker(ButtonBehavior, FloatLayout):
    """Outlined field cycling through dhikr on tap."""

    def __init__(self, on_change, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(66))
        super().__init__(**kw)
        self._on_change = on_change
        self._idx = 0
        _field_bg(self)

        # floating label
        self.add_widget(ArabicLabel(
            text="اختر الذكر", font_size=sp(11), color=GOLD,
            size_hint=(None, None), size=(dp(82), dp(18)),
            pos_hint={"right": 0.95, "top": 1.0},
            halign="right", valign="middle",
        ))
        self._val = ArabicLabel(
            text=_DHIKR[0], font_size=sp(17), color=TEXT_LT,
            size_hint=(0.82, None), height=dp(34),
            pos_hint={"right": 0.95, "center_y": 0.46},
            halign="right",
        )
        self.add_widget(self._val)
        self.add_widget(MDIcon(
            icon="chevron-down", font_size=sp(20),
            theme_text_color="Custom", text_color=list(GOLD),
            size_hint=(None, None), size=(dp(28), dp(28)),
            pos_hint={"x": 0.03, "center_y": 0.46},
            halign="center", valign="middle",
        ))

    def on_press(self, *_):
        self._idx = (self._idx + 1) % len(_DHIKR)
        self._val.text = ar(_DHIKR[self._idx])
        self._on_change(self._idx)


class _TargetField(ButtonBehavior, FloatLayout):
    """Outlined field cycling through preset targets on tap."""

    def __init__(self, on_change, **kw):
        super().__init__(**kw)
        self._tidx = 0
        self._on_change = on_change
        _field_bg(self)

        self.add_widget(ArabicLabel(
            text="العدد المستهدف", font_size=sp(11), color=GOLD,
            size_hint=(None, None), size=(dp(115), dp(18)),
            pos_hint={"right": 0.97, "top": 1.0},
            halign="right", valign="middle",
        ))
        self._lbl = ArabicLabel(
            text=ar_num(33), font_size=sp(22), bold=True, color=TEXT_LT,
            size_hint=(1, None), height=dp(34),
            pos_hint={"center_x": 0.5, "center_y": 0.46},
            halign="center",
        )
        self.add_widget(self._lbl)

    def set_value(self, t: int):
        self._lbl.text = ar_num(t)

    def on_press(self, *_):
        self._tidx = (self._tidx + 1) % len(_TARGETS)
        t = _TARGETS[self._tidx]
        self._lbl.text = ar_num(t)
        self._on_change(t)


class _OutlinedBtn(ButtonBehavior, FloatLayout):
    """Outlined button matching the field style."""

    def __init__(self, text, **kw):
        super().__init__(**kw)
        _field_bg(self)
        self.add_widget(ArabicLabel(
            text=text, font_size=sp(15), bold=True, color=TEXT_LT,
            size_hint=(1, None), height=dp(34),
            pos_hint={"center_x": 0.5, "center_y": 0.46},
            halign="center",
        ))


class _TasbihButton(ButtonBehavior, FloatLayout):
    """Full-width gold tap button."""

    def __init__(self, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(60))
        super().__init__(**kw)
        self.bind(pos=self._draw, size=self._draw)
        self.add_widget(ArabicLabel(
            text=ar("تسبيح"), font_size=sp(22), bold=True,
            color=_BG,
            size_hint=(1, 1), halign="center",
        ))

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*GOLD)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])


# ── Screen ─────────────────────────────────────────────────────────────────

class TasbihScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="tasbih", **kw)
        self._count  = 0
        self._target = 33

        root = BoxLayout(orientation="vertical")

        navy_bg(root)

        # title (plain label on green, no dark top bar)
        root.add_widget(ArabicLabel(
            text="المسبحة", font_size=sp(22), bold=True, color=GOLD,
            size_hint_y=None, height=dp(56), halign="center",
        ))

        # ── body ──────────────────────────────────────────────────────────
        body = BoxLayout(orientation="vertical",
                         padding=[dp(16), dp(4), dp(16), dp(8)],
                         spacing=dp(14))

        body.add_widget(_DhikrPicker(on_change=lambda _idx: None))

        # target row
        t_row = BoxLayout(size_hint_y=None, height=dp(66), spacing=dp(10))
        dflt = _OutlinedBtn("الافتراضي", size_hint=(0.42, 1))
        dflt.bind(on_press=lambda *_: self._set_target(33))
        t_row.add_widget(dflt)
        self._tgt_fld = _TargetField(on_change=self._set_target,
                                      size_hint=(0.58, 1))
        t_row.add_widget(self._tgt_fld)
        body.add_widget(t_row)

        # ring counter (fills remaining space)
        ring_wrap = FloatLayout()
        ring_wrap.add_widget(_Ring(size_hint=(1, 1), pos_hint={"x": 0, "y": 0}))
        self._count_lbl = ArabicLabel(
            text=f"{ar_num(0)} / {ar_num(self._target)}",
            font_size=sp(38), bold=True, color=_COUNT_CLR,
            size_hint=(1, None), height=dp(56),
            pos_hint={"center_x": 0.5, "center_y": 0.54},
            halign="center",
        )
        ring_wrap.add_widget(self._count_lbl)
        self._sub_lbl = ArabicLabel(
            text="واصل", font_size=sp(18), color=_SUB_CLR,
            size_hint=(1, None), height=dp(30),
            pos_hint={"center_x": 0.5, "center_y": 0.43},
            halign="center",
        )
        ring_wrap.add_widget(self._sub_lbl)
        body.add_widget(ring_wrap)

        root.add_widget(body)

        # ── tap button ────────────────────────────────────────────────────
        btn_wrap = BoxLayout(size_hint_y=None, height=dp(76),
                             padding=[dp(16), dp(8)])
        tap = _TasbihButton()
        tap.bind(on_press=self._tap)
        btn_wrap.add_widget(tap)
        root.add_widget(btn_wrap)

        root.add_widget(NavBar(active="tasbih"))
        self.add_widget(root)

    # ── state ──────────────────────────────────────────────────────────────

    def _tap(self, *_):
        self._count += 1
        self._refresh()

    def _set_target(self, t: int):
        self._target = t
        self._tgt_fld.set_value(t)
        self._refresh()

    def _refresh(self):
        done = self._count >= self._target
        self._count_lbl.text = f"{ar_num(self._count)} / {ar_num(self._target)}"
        self._sub_lbl.text   = ar("أكملت!") if done else ar("واصل")
        self._sub_lbl.color  = GOLD if done else _SUB_CLR
