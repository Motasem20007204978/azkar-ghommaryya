"""TasbihScreen — misbaha / dhikr counter, cream/gold redesign.

Widget tree, layout, styling, and canvas drawing all live in tasbih.kv,
bound reactively to the Properties defined below. This module holds only
state (Properties), event handlers, and the transient tap/press/pulse
animations kv triggers via `on_press:`.
"""
import os

from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.modalview import ModalView
from kivy.uix.popup import Popup
from kivy.properties import NumericProperty, StringProperty, BooleanProperty, ObjectProperty
from kivy.animation import Animation
from kivy.factory import Factory
from kivy.lang import Builder
from kivy.metrics import dp, sp

from kivymd.uix.behaviors import RectangularRippleBehavior, CircularRippleBehavior

from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import NavBar, _navigate

_DHIKR = [
    "سُبْحَانَ اللَّهِ",
    "الْحَمْدُ لِلَّهِ",
    "اللَّهُ أَكْبَرُ",
    "لَا إِلَٰهَ إِلَّا اللَّهُ",
    "أَسْتَغْفِرُ اللَّهَ",
]


# ── Small reusable widgets ───────────────────────────────────────────────
# Layout/styling for all of these lives entirely in tasbih.kv.

class IconBtn(CircularRippleBehavior, ButtonBehavior, AnchorLayout):
    """Small ripple icon button used in the header."""
    icon = StringProperty("")


class DhikrCard(RectangularRippleBehavior, ButtonBehavior, FloatLayout):
    """White rounded card showing the active dhikr; opens the picker."""
    dhikr_text = StringProperty("")


class TargetPill(RectangularRippleBehavior, ButtonBehavior, FloatLayout):
    """One target-count pill (٣٣ / ٦٦ / ٩٩ / حر)."""
    label_text   = StringProperty("")
    target_value = NumericProperty(0)
    active       = BooleanProperty(False)


class ProgressRing(Widget):
    """Circular progress track + gold fill arc."""
    value = NumericProperty(0.0)


class RingTapArea(ButtonBehavior, FloatLayout):
    """Wraps the ring so tapping anywhere on the circle also counts."""


class ToggleIconBtn(ButtonBehavior, FloatLayout):
    """Small toggle icon (sound / vibration / history)."""
    icon   = StringProperty("")
    active = BooleanProperty(False)


class PrimaryButton(RectangularRippleBehavior, ButtonBehavior, FloatLayout):
    """Full-width gold tap button."""


class ConfirmBtn(RectangularRippleBehavior, ButtonBehavior, FloatLayout):
    """Filled/outlined button used inside ConfirmDialog."""
    text   = StringProperty("")
    filled = BooleanProperty(False)


class DhikrOption(RectangularRippleBehavior, ButtonBehavior, BoxLayout):
    """One row inside DhikrModal's list."""
    label_text = StringProperty("")
    selected   = BooleanProperty(False)
    index      = NumericProperty(0)


class DhikrModal(ModalView):
    """Dhikr picker — built dynamically from _DHIKR in open_for()."""

    def open_for(self, screen):
        self.ids.modal_list.clear_widgets()
        for i, phrase in enumerate(_DHIKR):
            opt = Factory.DhikrOption(label_text=phrase, index=i,
                                       selected=(i == screen.dhikr_idx))

            def _pick(_inst, idx=i):
                screen.select_dhikr(idx)
                self.dismiss()

            opt.bind(on_press=_pick)
            self.ids.modal_list.add_widget(opt)
        self.open()


class ConfirmDialog(Popup):
    """Yes/No confirmation before resetting the current session count."""
    callback = ObjectProperty(None)

    def confirm(self):
        if self.callback:
            self.callback()
        self.dismiss()


class HistoryModal(ModalView):
    """Simplified session log — today's total and the best day on record."""
    today_total    = NumericProperty(0)
    best_day_total = NumericProperty(0)


for _name in ("IconBtn", "DhikrCard", "TargetPill", "ProgressRing", "RingTapArea",
              "ToggleIconBtn", "PrimaryButton", "ConfirmBtn", "DhikrOption",
              "DhikrModal", "ConfirmDialog", "HistoryModal"):
    Factory.register(_name, cls=globals()[_name])
Factory.register("ArabicLabel", cls=ArabicLabel)

Builder.load_file(os.path.join(os.path.dirname(__file__), "tasbih.kv"))


# ── Screen ─────────────────────────────────────────────────────────────────

class TasbihScreen(Screen):
    count             = NumericProperty(0)     # raw taps in the current dhikr session
    target            = NumericProperty(33)    # 0 == free/unlimited mode
    cycle_n           = NumericProperty(0)     # completed cycles this session
    ring_value        = NumericProperty(0.0)   # animated 0..1 fraction driving the ring
    pulse             = NumericProperty(1.0)   # inner-circle celebratory scale
    dhikr_idx         = NumericProperty(0)
    dhikr             = StringProperty(_DHIKR[0])
    sound_enabled     = BooleanProperty(False)
    vibration_enabled = BooleanProperty(False)
    today_total       = NumericProperty(0)
    best_day_total    = NumericProperty(0)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.ids.root_box.add_widget(NavBar(active="tasbih"))

    def on_pre_enter(self, *_):
        stats = App.get_running_app().tasbih_stats
        self.today_total    = stats.today_total
        self.best_day_total = stats.best_day_total

    # ── Counting ─────────────────────────────────────────────────────

    def tap(self):
        self.count += 1

        stats = App.get_running_app().tasbih_stats
        self.today_total, self.best_day_total = stats.add_tap(1)

        reached = self.target > 0 and self.count % self.target == 0
        fraction = 1.0 if reached else (
            (self.count % self.target) / self.target if self.target > 0 else 0.0
        )

        Animation.cancel_all(self, "ring_value")
        Animation(ring_value=fraction, duration=0.18, t="out_quad").start(self)

        if reached:
            self.cycle_n = self.count // self.target
            Animation.cancel_all(self, "pulse")

            def _reset_ring(*_a):
                Animation.cancel_all(self, "ring_value")
                Animation(ring_value=0.0, duration=0.25, t="out_quad").start(self)

            anim = (Animation(pulse=1.08, duration=0.10, t="out_quad")
                    + Animation(pulse=1.0, duration=0.16, t="out_bounce"))
            anim.bind(on_complete=_reset_ring)
            anim.start(self)

    def select_target(self, value: int):
        self.target = value
        self.cycle_n = self.count // value if value > 0 else 0
        fraction = ((self.count % value) / value) if value > 0 else 0.0
        Animation.cancel_all(self, "ring_value")
        Animation(ring_value=fraction, duration=0.18, t="out_quad").start(self)

    def select_dhikr(self, idx: int):
        self.dhikr_idx = idx
        self.dhikr = _DHIKR[idx]
        self.count = 0
        self.cycle_n = 0
        Animation.cancel_all(self, "ring_value")
        Animation(ring_value=0.0, duration=0.18, t="out_quad").start(self)

    # ── Header actions ───────────────────────────────────────────────

    def go_back(self):
        _navigate("home", direction="right")

    def confirm_reset(self):
        Factory.ConfirmDialog(callback=self._do_reset).open()

    def _do_reset(self):
        self.count = 0
        self.cycle_n = 0
        Animation.cancel_all(self, "ring_value")
        Animation(ring_value=0.0, duration=0.18, t="out_quad").start(self)

    # ── Toggles / modals ─────────────────────────────────────────────

    def open_dhikr_modal(self):
        Factory.DhikrModal().open_for(self)

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled

    def toggle_vibration(self):
        self.vibration_enabled = not self.vibration_enabled

    def open_history(self):
        Factory.HistoryModal(today_total=self.today_total,
                              best_day_total=self.best_day_total).open()
