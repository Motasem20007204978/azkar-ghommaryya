"""ShadiliApp — wires domain services, builds the ScreenManager."""
from __future__ import annotations
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from kivy.app import App
from kivymd.app import MDApp

# Domain
from domain.dhikr import DhikrSession
from domain.favorites import FavoritesRepository
from domain.prayer import PrayerSchedule

# Data
from data.azkar import AZKAR_MORNING, AZKAR_EVENING, POST_PRAYER
from data.wird import DAILY_WIRD, WAZIFA_SHADHILIYYA, WIRD_AM

# Screens
from presentation.screens.splash import SplashScreen
from presentation.screens.home import HomeScreen
from presentation.screens.azkar import AzkarMenuScreen, AzkarReaderScreen
from presentation.screens.tasbih import TasbihScreen
from presentation.screens.favorites import FavoritesScreen
from presentation.screens.prayer_times import PrayerTimesScreen
from presentation.screens.wird import WirdReaderScreen
from presentation.screens.adiya import AdiyaScreen
from presentation.screens.awrad import AwradMenuScreen
from presentation.screens.settings import SettingsScreen


class ShadiliApp(MDApp):

    def build(self):
        self.theme_cls.theme_style    = "Dark"
        self.theme_cls.primary_palette = "Amber"
        self.title = "أذكار الشاذلية"

        # ── Domain services (shared state across screens) ────────────
        self.favorites         = FavoritesRepository()
        self.prayer_schedule   = PrayerSchedule()
        self.daily_wird_session = DhikrSession(DAILY_WIRD)
        self.wazifa_session    = DhikrSession(WAZIFA_SHADHILIYYA)
        self.wird_am_session   = DhikrSession(WIRD_AM)

        # ── Screen manager ───────────────────────────────────────────
        sm = ScreenManager(transition=SlideTransition())

        sm.add_widget(SplashScreen())
        sm.add_widget(HomeScreen())

        # Azkar
        sm.add_widget(AzkarMenuScreen())
        sm.add_widget(AzkarReaderScreen("azkar_sabah", AZKAR_MORNING, back="azkar_menu"))
        sm.add_widget(AzkarReaderScreen("azkar_masaa", AZKAR_EVENING, back="azkar_menu"))
        sm.add_widget(AzkarReaderScreen("post_prayer", POST_PRAYER,   back="azkar_menu"))

        # Wird readers (reusable screen, loaded before navigating)
        sm.add_widget(WirdReaderScreen("wird_reader"))
        sm.add_widget(WirdReaderScreen("wazifa_reader"))
        sm.add_widget(WirdReaderScreen("wird_am_reader"))

        # Other screens
        sm.add_widget(TasbihScreen())
        sm.add_widget(FavoritesScreen())
        sm.add_widget(PrayerTimesScreen())
        sm.add_widget(AdiyaScreen())
        sm.add_widget(AwradMenuScreen())
        sm.add_widget(SettingsScreen())

        sm.current = "splash"
        return sm
