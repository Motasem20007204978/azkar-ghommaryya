from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp

from core.constants import GOLD
from core.arabic import ar, ar_num

_DHIKR_AR = [ar(d) for d in [
    "سُبْحَانَ اللَّهِ",
    "الْحَمْدُ لِلَّهِ",
    "اللَّهُ أَكْبَرُ",
    "لَا إِلَٰهَ إِلَّا اللَّهُ",
    "أَسْتَغْفِرُ اللَّهَ",
]]
from presentation.widgets.backgrounds import navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.buttons import GoldButton, TapButton
from presentation.widgets.nav import NavBar, TopBar

_DHIKR = [
    "سُبْحَانَ اللَّهِ",
    "الْحَمْدُ لِلَّهِ",
    "اللَّهُ أَكْبَرُ",
    "لَا إِلَٰهَ إِلَّا اللَّهُ",
    "أَسْتَغْفِرُ اللَّهَ",
]
_TARGETS = [33, 99, 100]


class TasbihScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="tasbih", **kw)
        self._count  = 0
        self._target = 33
        self._didx   = 0

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="المسبحة"))

        body = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(10))

        # Current dhikr name
        self._dhikr_lbl = ArabicLabel(text=_DHIKR_AR[0], font_size=sp(22),
                                      bold=True, color=GOLD,
                                      size_hint_y=None, height=dp(50))
        body.add_widget(self._dhikr_lbl)

        # Big count number
        self._count_lbl = ArabicLabel(text=ar_num(0), font_size=sp(72),
                                      bold=True, color=(0.78, 0.56, 0.12, 0.60),
                                      size_hint_y=None, height=dp(100))
        body.add_widget(self._count_lbl)

        # Target label
        self._target_lbl = ArabicLabel(
            text=f"الهدف: {ar_num(self._target)}", font_size=sp(16),
            color=(0.78, 0.56, 0.12, 0.45), size_hint_y=None, height=dp(24),
        )
        body.add_widget(self._target_lbl)

        # Circular tap button
        tap = TapButton(label="سبّح", size_hint=(None, None),
                        size=(dp(160), dp(160)), pos_hint={"center_x": 0.5},
                        font_size=sp(28))
        tap.bind(on_press=self._tap)
        body.add_widget(tap)

        # Target presets
        t_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10),
                          padding=[dp(20), dp(4)])
        for t in _TARGETS:
            b = GoldButton(text=ar_num(t), size_hint_x=1)
            b.bind(on_press=lambda _, tt=t: self._set_target(tt))
            t_row.add_widget(b)
        body.add_widget(t_row)

        # Change dhikr + reset
        c_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10),
                          padding=[dp(20), dp(4)])
        cd = GoldButton(text="تغيير الذكر", size_hint_x=1)
        cd.bind(on_press=self._cycle)
        rs = GoldButton(text="تصفير", size_hint_x=1)
        rs.bind(on_press=self._reset)
        c_row.add_widget(cd)
        c_row.add_widget(rs)
        body.add_widget(c_row)

        body.add_widget(Widget())
        root.add_widget(body)
        root.add_widget(NavBar(active="tasbih"))
        self.add_widget(root)

    def _tap(self, *_):
        self._count += 1
        self._count_lbl.text  = ar_num(self._count)
        self._count_lbl.color = GOLD if self._count >= self._target else (0.78, 0.56, 0.12, 0.60)

    def _set_target(self, t: int):
        self._target = t
        self._target_lbl.text = f"الهدف: {ar_num(t)}"
        self._count_lbl.color = GOLD if self._count >= t else (0.78, 0.56, 0.12, 0.60)

    def _cycle(self, *_):
        self._didx = (self._didx + 1) % len(_DHIKR_AR)
        self._dhikr_lbl.text = _DHIKR_AR[self._didx]

    def _reset(self, *_):
        self._count = 0
        self._count_lbl.text  = ar_num(0)
        self._count_lbl.color = (0.78, 0.56, 0.12, 0.60)
