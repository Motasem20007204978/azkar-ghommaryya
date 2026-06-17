from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp

from core.constants import CARD_BG, GOLD, TEXT_LT
from domain.prayer import PrayerSchedule
from presentation.widgets.backgrounds import draw_card, navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import TopBar


class PrayerTimesScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="prayer_times", **kw)

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="أوقات الصلاة", back_screen="home"))

        body = BoxLayout(orientation="vertical", padding=[dp(16), dp(14)],
                         spacing=dp(10))

        for p in PrayerSchedule.PRAYERS:
            row = BoxLayout(size_hint_y=None, height=dp(60),
                            padding=[dp(20), dp(8)])
            draw_card(row, fill=CARD_BG, radius=14, border_alpha=0.25)
            row.add_widget(ArabicLabel(text=p.time, font_size=sp(19),
                                       color=TEXT_LT, halign="left"))
            row.add_widget(ArabicLabel(text=p.name, font_size=sp(20), bold=True,
                                       color=GOLD, halign="right"))
            body.add_widget(row)

        body.add_widget(Widget())
        root.add_widget(body)
        self.add_widget(root)
