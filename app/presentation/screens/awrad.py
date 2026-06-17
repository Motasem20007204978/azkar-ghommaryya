"""Awrad menu — navigation hub for all wird/wazifa sections."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp
from kivy.app import App

from core.constants import GOLD
from presentation.widgets.backgrounds import navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.buttons import GoldButton
from presentation.widgets.nav import NavBar, TopBar, _navigate


_SECTIONS = [
    ("الوظيفة الشاذلية",   "wazifa_reader"),
    ("الورد اليومي",        "wird_reader"),
    ("الورد العام",          "wird_am_reader"),
    ("أذكار الصباح",        "azkar_sabah"),
    ("أذكار المساء",        "azkar_masaa"),
    ("أدعية مختارة",        "adiya"),
]


class AwradMenuScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="awrad_menu", **kw)

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="الأوراد والأذكار", back_screen="home"))

        body = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(14))
        body.add_widget(ArabicLabel(
            text="﴿ وَاذْكُرِ اسْمَ رَبِّكَ بُكْرَةً وَأَصِيلًا ﴾",
            font_size=sp(16), color=GOLD, size_hint_y=None, height=dp(36),
        ))
        body.add_widget(Widget(size_hint_y=None, height=dp(6)))

        for label, target in _SECTIONS:
            btn = GoldButton(text=label, size_hint_y=None, height=dp(60))
            btn.bind(on_press=lambda _, t=target: self._go(t))
            body.add_widget(btn)

        body.add_widget(Widget())
        root.add_widget(body)
        self.add_widget(root)

    def _go(self, target: str):
        app = App.get_running_app()
        sm  = app.root

        # Pre-load wird reader screens with the right session
        if target == "wird_reader":
            sm.get_screen("wird_reader").load(
                app.daily_wird_session, "الورد اليومي", back="awrad_menu"
            )
        elif target == "wazifa_reader":
            sm.get_screen("wazifa_reader").load(
                app.wazifa_session, "الوظيفة الشاذلية", back="awrad_menu"
            )
        elif target == "wird_am_reader":
            sm.get_screen("wird_am_reader").load(
                app.wird_am_session, "الورد العام", back="awrad_menu"
            )

        _navigate(target)
