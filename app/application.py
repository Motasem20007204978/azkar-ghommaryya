"""ShadiliApp — wires domain services, builds the ScreenManager.

Loading strategy
----------------
build()     → returns a ScreenManager with ONLY the SplashScreen so the
              window opens and the splash is visible immediately.
on_start()  → schedules _load_screens() for the very next frame.
_load_screens() → constructs every other screen while the splash is showing;
              sets a flag so SplashScreen knows it is safe to navigate.
"""
from __future__ import annotations
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from kivy.clock import Clock
from kivymd.app import MDApp

# Domain
from domain.dhikr import DhikrSession
from domain.favorites import FavoritesRepository
from domain.prayer import PrayerSchedule
from domain.tasbih_stats import TasbihStatsRepository

# Data
from data.azkar import AZKAR_MORNING, AZKAR_EVENING, POST_PRAYER
from data.wird import DAILY_WIRD, WAZIFA_SHADHILIYYA, WIRD_AM

# Only SplashScreen is imported at the top; the rest are imported inside
# _load_screens() so their module-level code also runs during splash time.
from presentation.screens.splash import SplashScreen


class ShadiliApp(MDApp):

    def build(self):
        self.theme_cls.theme_style     = "Dark"
        self.theme_cls.primary_palette = "Amber"
        self.title = "أذكار الشاذلية"

        # ── Domain services ──────────────────────────────────────────
        self.favorites          = FavoritesRepository()
        self.tasbih_stats       = TasbihStatsRepository()
        self.prayer_schedule    = PrayerSchedule()
        self.daily_wird_session = DhikrSession(DAILY_WIRD)
        self.wazifa_session     = DhikrSession(WAZIFA_SHADHILIYYA)
        self.wird_am_session    = DhikrSession(WIRD_AM)

        # ── Only splash for now — window opens, splash shows ─────────
        sm = ScreenManager(transition=SlideTransition())
        sm.add_widget(SplashScreen())
        sm.current = "splash"
        return sm

    def on_start(self):
        # Build remaining screens on the very next frame.
        # The splash is already on-screen and fading in.
        Clock.schedule_once(self._load_screens, 0)

    # ── Deferred screen construction ─────────────────────────────────

    def _load_screens(self, _dt):
        from presentation.screens.home import HomeScreen
        from presentation.screens.azkar import AzkarMenuScreen, AzkarReaderScreen
        from presentation.screens.tasbih import TasbihScreen
        from presentation.screens.favorites import FavoritesScreen
        from presentation.screens.prayer_times import PrayerTimesScreen
        from presentation.screens.wird import WirdReaderScreen
        from presentation.screens.adiya import AdiyaScreen
        from presentation.screens.awrad import AwradMenuScreen
        from presentation.screens.ahzab import AhzabScreen
        from presentation.screens.settings import SettingsScreen

        sm = self.root

        sm.add_widget(HomeScreen())
        sm.add_widget(AzkarMenuScreen())
        sm.add_widget(AzkarReaderScreen("azkar_sabah", AZKAR_MORNING, back="azkar_menu"))
        sm.add_widget(AzkarReaderScreen("azkar_masaa", AZKAR_EVENING, back="azkar_menu"))
        sm.add_widget(AzkarReaderScreen("post_prayer", POST_PRAYER,   back="azkar_menu"))
        sm.add_widget(WirdReaderScreen("wird_reader"))
        sm.add_widget(WirdReaderScreen("wazifa_reader"))
        sm.add_widget(WirdReaderScreen("wird_am_reader"))
        sm.add_widget(TasbihScreen())
        sm.add_widget(FavoritesScreen())
        sm.add_widget(PrayerTimesScreen())
        sm.add_widget(AdiyaScreen())
        sm.add_widget(AwradMenuScreen())
        sm.add_widget(AhzabScreen())
        sm.add_widget(SettingsScreen())

        # Signal the splash that all screens are ready to navigate to.
        sm.get_screen("splash").mark_ready()
