"""الأحزاب — placeholder screen."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp

from core.constants import GOLD
from core.arabic import ar
from presentation.widgets.backgrounds import navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import TopBar, NavBar


class AhzabScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="ahzab", **kw)

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="الأحزاب", back_screen="home"))

        body = BoxLayout(orientation="vertical",
                         padding=[dp(20), dp(30)], spacing=dp(16))
        body.add_widget(ArabicLabel(
            text=ar("﴿ وَاذْكُرُوا اللَّهَ كَثِيرًا لَعَلَّكُمْ تُفْلِحُونَ ﴾"),
            font_size=sp(18), color=GOLD,
            size_hint_y=None, height=dp(50),
        ))
        body.add_widget(Widget())
        root.add_widget(body)
        root.add_widget(NavBar(active="home"))
        self.add_widget(root)
