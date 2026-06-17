from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp

from core.constants import GOLD
from presentation.widgets.backgrounds import navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import NavBar, TopBar


class SettingsScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="settings", **kw)

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="الإعدادات"))

        body = BoxLayout(orientation="vertical", padding=dp(24), spacing=dp(16))
        body.add_widget(ArabicLabel(
            text="أذكار الشاذلية", font_size=sp(22), bold=True, color=GOLD,
            size_hint_y=None, height=dp(40),
        ))
        body.add_widget(ArabicLabel(
            text="تطبيق الأذكار والأوراد على الطريقة الشاذلية الصديقية.\n"
                 "نسأل الله الإخلاص والقبول.",
            font_size=sp(17), color=(GOLD[0], GOLD[1], GOLD[2], 0.65), size_hint_y=None, height=dp(80),
        ))
        body.add_widget(ArabicLabel(
            text="«مَنْ وَاظَبَ عَلَى وِرْدِنَا لَمْ يَفْتَقِرْ»",
            font_size=sp(16), color=(GOLD[0], GOLD[1], GOLD[2], 0.65),
            size_hint_y=None, height=dp(36),
        ))
        body.add_widget(ArabicLabel(
            text="— الإمام أبو الحسن الشاذلي رضي الله عنه",
            font_size=sp(15), color=(GOLD[0], GOLD[1], GOLD[2], 0.65), size_hint_y=None, height=dp(32),
        ))
        body.add_widget(Widget())
        body.add_widget(ArabicLabel(
            text="الإصدار ١٫٠", font_size=sp(15),
            color=(GOLD[0], GOLD[1], GOLD[2], 0.65), size_hint_y=None, height=dp(30),
        ))

        root.add_widget(body)
        root.add_widget(NavBar(active="settings"))
        self.add_widget(root)
