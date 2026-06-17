"""Azkar screens: menu (sabah/masaa) + counter reader."""
from kivy.uix.screenmanager import Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp
from kivy.app import App

from core.constants import GOLD, GREEN_BG
from core.arabic import ar, ar_num
from data.azkar import AZKAR_MORNING, AZKAR_EVENING, POST_PRAYER
from domain.dhikr import DhikrSession
from presentation.widgets.backgrounds import make_bg, draw_card, navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.buttons import GoldButton, TapButton
from presentation.widgets.nav import NavBar, TopBar, _navigate


# ── Menu ────────────────────────────────────────────────────────────

class AzkarMenuScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="azkar_menu", **kw)
        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="أذكار الصباح والمساء", back_screen="home"))

        body = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(16))
        body.add_widget(ArabicLabel(
            text="﴿ وَاذْكُرِ اسْمَ رَبِّكَ بُكْرَةً وَأَصِيلًا ﴾",
            font_size=sp(18), color=GOLD, size_hint_y=None, height=dp(40),
        ))
        body.add_widget(Widget(size_hint_y=None, height=dp(6)))

        for label, target in [
            ("🌅  أذكار الصباح", "azkar_sabah"),
            ("🌙  أذكار المساء", "azkar_masaa"),
            ("🤲  معقبات الصلاة", "post_prayer"),
        ]:
            btn = GoldButton(text=label, size_hint_y=None, height=dp(72))
            btn.bind(on_press=lambda _, t=target: _navigate(t))
            body.add_widget(btn)

        body.add_widget(Widget())
        root.add_widget(body)
        self.add_widget(root)


# ── Counter reader ───────────────────────────────────────────────────

class AzkarReaderScreen(Screen):
    """Generic azkar counter; configured with (name, items_list, back_screen)."""

    def __init__(self, name: str, items: list, back: str, **kw):
        super().__init__(name=name, **kw)
        self._session = DhikrSession(items)
        self._back    = back

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title=self._title_for(name), back_screen=back))

        # Progress label
        self._prog = ArabicLabel(text="", font_size=sp(15), color=GOLD,
                                 size_hint_y=None, height=dp(26))
        root.add_widget(self._prog)

        # Dhikr text card
        card = BoxLayout(padding=dp(20), size_hint=(0.92, None), height=dp(190),
                         pos_hint={"center_x": 0.5})
        draw_card(card, fill=GREEN_BG, radius=16)
        self._text_lbl = ArabicLabel(text="", font_size=sp(20), color=(1, 1, 1, 1))
        card.add_widget(self._text_lbl)
        root.add_widget(card)

        # Counter display
        self._count_lbl = ArabicLabel(text="", font_size=sp(38), bold=True,
                                      color=(0.78, 0.56, 0.12, 0.60),
                                      size_hint_y=None, height=dp(55))
        root.add_widget(self._count_lbl)

        # Tap button
        tap = TapButton(label="اضغط للتسبيح",
                        size_hint=(0.7, None), height=dp(72),
                        pos_hint={"center_x": 0.5}, font_size=sp(18))
        tap.bind(on_press=self._tap)
        root.add_widget(tap)

        # Prev / Next row
        nav_row = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(10),
                            padding=[dp(16), dp(4)])
        prev_btn = GoldButton(text="السابق", size_hint_x=0.5)
        prev_btn.bind(on_press=self._prev)
        next_btn = GoldButton(text="التالي", size_hint_x=0.5)
        next_btn.bind(on_press=self._next)
        nav_row.add_widget(prev_btn)
        nav_row.add_widget(next_btn)
        root.add_widget(nav_row)

        root.add_widget(Widget())
        self.add_widget(root)

    @staticmethod
    def _title_for(name: str) -> str:
        return {"azkar_sabah": "أذكار الصباح",
                "azkar_masaa": "أذكار المساء",
                "post_prayer": "معقبات الصلاة"}.get(name, "أذكار")

    def on_pre_enter(self, *_):
        self._refresh()

    def _tap(self, *_):
        done = self._session.tap()
        z    = self._session.current
        self._count_lbl.text = f"{ar_num(done)} / {ar_num(z['count'])}"
        if self._session.is_current_complete:
            self._count_lbl.color = GOLD
        else:
            self._count_lbl.color = (0.78, 0.56, 0.12, 0.60)

    def _next(self, *_):
        self._session.next()
        self._refresh()

    def _prev(self, *_):
        self._session.prev()
        self._refresh()

    def _refresh(self):
        z = self._session.current
        self._text_lbl.text  = ar(z["text"])
        self._count_lbl.text = (
            f"{ar_num(z['done'])} / {ar_num(z['count'])}"
        )
        self._count_lbl.color = (
            GOLD if self._session.is_current_complete else (0.78, 0.56, 0.12, 0.60)
        )
        self._prog.text = (
            f"{ar_num(self._session.idx + 1)} / "
            f"{ar_num(self._session.total_items)}"
        )
