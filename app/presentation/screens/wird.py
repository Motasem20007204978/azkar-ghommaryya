"""WirdReaderScreen — reusable counter for daily wird, wazifa, wird_am."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp
from kivy.app import App

from core.constants import GREEN_BG, GOLD
from core.arabic import ar, ar_num
from domain.dhikr import DhikrSession
from presentation.widgets.backgrounds import draw_card, navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.buttons import GoldButton, TapButton
from presentation.widgets.cards import GreenBar
from presentation.widgets.nav import TopBar, _navigate


class WirdReaderScreen(Screen):
    """Configure via load() before navigating to this screen."""

    def __init__(self, screen_name: str, **kw):
        super().__init__(name=screen_name, **kw)

        root = BoxLayout(orientation="vertical")
        navy_bg(root)

        self._topbar = TopBar(title="")
        root.add_widget(self._topbar)

        # Overall progress bar
        bar_wrap = BoxLayout(size_hint_y=None, height=dp(30),
                             padding=[dp(16), dp(8)])
        self._bar = GreenBar(size_hint_y=None, height=dp(14))
        bar_wrap.add_widget(self._bar)
        root.add_widget(bar_wrap)

        # Item index label
        self._prog = ArabicLabel(text="", font_size=sp(15), color=GOLD,
                                 size_hint_y=None, height=dp(24))
        root.add_widget(self._prog)

        # Dhikr text card
        card = BoxLayout(padding=dp(20), size_hint=(0.92, 1),
                         pos_hint={"center_x": 0.5})
        draw_card(card, fill=GREEN_BG, radius=16)
        self._text_lbl = ArabicLabel(text="", font_size=sp(22),
                                     color=(1, 1, 1, 1))
        card.add_widget(self._text_lbl)
        card_wrap = BoxLayout(padding=[dp(12), dp(6)])
        card_wrap.add_widget(card)
        root.add_widget(card_wrap)

        # Counter display
        self._count_lbl = ArabicLabel(text="", font_size=sp(38), bold=True,
                                      color=(0.78, 0.56, 0.12, 0.60),
                                      size_hint_y=None, height=dp(55))
        root.add_widget(self._count_lbl)

        # Tap button
        tap = TapButton(label="سبّح", size_hint=(0.65, None), height=dp(78),
                        pos_hint={"center_x": 0.5})
        tap.bind(on_press=self._tap)
        root.add_widget(tap)

        # Prev / Next / Reset row
        nav_row = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(10),
                            padding=[dp(16), dp(4)])
        pb = GoldButton(text="السابق", size_hint_x=0.33)
        pb.bind(on_press=self._prev)
        nb = GoldButton(text="التالي", size_hint_x=0.33)
        nb.bind(on_press=self._next)
        rb = GoldButton(text="إعادة", size_hint_x=0.34)
        rb.bind(on_press=self._reset)
        for b in (pb, nb, rb):
            nav_row.add_widget(b)
        root.add_widget(nav_row)

        root.add_widget(Widget(size_hint_y=None, height=dp(8)))
        self.add_widget(root)

        self._session: DhikrSession | None = None
        self._back = "home"

    # ── Public ──────────────────────────────────────────────────────

    def load(self, session: DhikrSession, title: str, back: str = "home"):
        self._session = session
        self._back    = back
        # Update TopBar title via its label child
        for child in self._topbar.children:
            if hasattr(child, "text"):
                child.text = title
                break
        self._refresh()

    # ── Lifecycle ────────────────────────────────────────────────────

    def on_pre_enter(self, *_):
        if self._session:
            self._refresh()

    # ── Handlers ─────────────────────────────────────────────────────

    def _tap(self, *_):
        if not self._session:
            return
        done = self._session.tap()
        z    = self._session.current
        self._count_lbl.text = f"{ar_num(done)} / {ar_num(z['count'])}"
        self._bar.value = self._session.overall_fraction
        self._count_lbl.color = (
            GOLD if self._session.is_current_complete else (0.78, 0.56, 0.12, 0.60)
        )

    def _next(self, *_):
        if self._session:
            self._session.next()
            self._refresh()

    def _prev(self, *_):
        if self._session:
            self._session.prev()
            self._refresh()

    def _reset(self, *_):
        if self._session:
            self._session.reset_current()
            self._refresh()

    def _refresh(self):
        if not self._session:
            return
        z = self._session.current
        self._text_lbl.text  = ar(z["text"])
        self._count_lbl.text = (
            f"{ar_num(z['done'])} / {ar_num(z['count'])}"
        )
        self._count_lbl.color = (
            GOLD if self._session.is_current_complete else (0.78, 0.56, 0.12, 0.60)
        )
        self._bar.value = self._session.overall_fraction
        self._prog.text = (
            f"{ar_num(self._session.idx + 1)} / "
            f"{ar_num(self._session.total_items)}"
        )
