from kivy.uix.screenmanager import Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp
from kivy.app import App
from kivymd.uix.label import MDIcon
from kivymd.uix.card import MDCard

from core.constants import SAGE_CARD, GOLD, GOLD_40, TEXT_LT
from core.arabic import ar
from presentation.widgets.backgrounds import navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.cards import PrayerCard, WirdCard, HikmaCard
from presentation.widgets.nav import NavBar, TopBar, _navigate
from presentation.widgets.drawer import SideDrawer


class _QuickCard(MDCard):
    """Small card: midnight background, circular gold icon bg, cream label."""
    def __init__(self, icon, label, target, **kw):
        super().__init__(orientation="vertical",
                         padding=[dp(8), dp(10)], spacing=dp(6),
                         radius=[dp(18)], elevation=1, ripple_behavior=True,
                         md_bg_color=list(SAGE_CARD), line_color=list(GOLD_40),
                         **kw)
        self._target = target

        # Icon inside circular gold-tinted background
        from kivy.uix.anchorlayout import AnchorLayout
        from kivy.graphics import Color, Ellipse
        icon_area = AnchorLayout(size_hint_y=None, height=dp(48),
                                  anchor_x="center", anchor_y="center")

        def _upd_circle(w, *_):
            w.canvas.before.clear()
            with w.canvas.before:
                Color(GOLD[0], GOLD[1], GOLD[2], 0.16)
                Ellipse(pos=(w.center_x - dp(22), w.center_y - dp(22)),
                        size=(dp(44), dp(44)))
        icon_area.bind(pos=_upd_circle, size=_upd_circle)
        icon_area.add_widget(MDIcon(icon=icon, font_size=sp(22),
                                    theme_text_color="Custom",
                                    text_color=list(GOLD), halign="center"))
        self.add_widget(icon_area)
        self.add_widget(ArabicLabel(text=label, font_size=sp(15), bold=True,
                                    color=TEXT_LT, halign="center"))

    def on_touch_down(self, touch):
        # MDCard has no ButtonBehavior (mixing it in creates an MRO
        # conflict with MDCard's own behavior chain), so fire navigation
        # manually — mirrors the old ButtonBehavior on_press semantics.
        handled = super().on_touch_down(touch)
        if not touch.is_mouse_scrolling and self.collide_point(*touch.pos):
            _navigate(self._target)
        return handled


class HomeScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="home", **kw)
        self._drawer = SideDrawer()

        root = BoxLayout(orientation="vertical")
        navy_bg(root)

        # ── Top app bar ─────────────────────────────────────────────
        root.add_widget(TopBar(title="أذكار الشاذلية",
                               on_menu=self._open_drawer))

        # ── Scrollable body ─────────────────────────────────────────
        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False, bar_width=0)
        body = BoxLayout(orientation="vertical", size_hint_y=None,
                         spacing=dp(12), padding=[dp(14), dp(10), dp(14), dp(88)])
        body.bind(minimum_height=body.setter("height"))

        # Date / greeting row
        self._lbl_date = ArabicLabel(text="", font_size=sp(19), color=GOLD,
                                     halign="right", size_hint_y=None, height=dp(32))
        body.add_widget(self._lbl_date)

        # Prayer card
        self._prayer_card = PrayerCard()
        body.add_widget(self._prayer_card)

        # Daily wird card (play/down buttons navigate to wird reader)
        self._wird_card = WirdCard(on_navigate=self._on_wird_nav)
        body.add_widget(self._wird_card)

        # Hikma card
        self._hikma_card = HikmaCard()
        body.add_widget(self._hikma_card)

        # Quick access section header: ─── وصول سريع ───
        qa_hdr = BoxLayout(size_hint_y=None, height=dp(28), spacing=dp(8))
        def _make_line():
            w = Widget()
            def _upd(ww, *_):
                ww.canvas.clear()
                with ww.canvas:
                    from kivy.graphics import Color, Line
                    Color(GOLD[0], GOLD[1], GOLD[2], 0.30)
                    Line(points=[ww.x, ww.center_y, ww.right, ww.center_y],
                         width=dp(0.8))
            w.bind(pos=_upd, size=_upd)
            return w
        qa_hdr.add_widget(_make_line())
        qa_hdr.add_widget(ArabicLabel(text="وصول سريع", font_size=sp(15), bold=True,
                                      color=GOLD, halign="center",
                                      size_hint_x=None, width=dp(110)))
        qa_hdr.add_widget(_make_line())
        body.add_widget(qa_hdr)

        # Quick-access 3-column row
        qa = BoxLayout(orientation="horizontal", spacing=dp(10),
                       size_hint_y=None, height=dp(100))
        qa.add_widget(_QuickCard("weather-sunny",      "أذكار\nالصباح",  "azkar_sabah"))
        qa.add_widget(_QuickCard("weather-night",      "أذكار\nالمساء",  "azkar_masaa"))
        qa.add_widget(_QuickCard("hand-heart-outline", "معقبات\nالصلاة", "post_prayer"))
        body.add_widget(qa)

        scroll.add_widget(body)
        root.add_widget(scroll)
        root.add_widget(NavBar(active="home"))
        self.add_widget(root)

    # ── Lifecycle ────────────────────────────────────────────────────

    def on_pre_enter(self, *_):
        app   = App.get_running_app()
        sched = app.prayer_schedule

        prayer, _ = sched.next_prayer()

        # Filter to 5 main prayers (exclude الشروق for the bottom strip)
        main_prayers = [p for p in sched.PRAYERS if p.name != "الشروق"]
        next_idx = next(
            (i for i, p in enumerate(main_prayers) if p.name == prayer.name), 0
        )

        self._prayer_card.update(
            prayer_name=ar(prayer.name),
            prayer_time=prayer.time,
            countdown=ar(sched.countdown_sentence()),
            all_prayers=main_prayers,
            next_idx=next_idx,
        )

        from data.content import HIKAM
        from datetime import datetime
        day_idx = (datetime.now().weekday() + 1) % 7
        h_text, h_src = HIKAM[day_idx % len(HIKAM)]
        self._hikma_card.update(text=h_text, source=f"— {h_src}")

        session    = app.daily_wird_session
        done_items = sum(
            1 for item in session.items if item["done"] >= item["count"]
        )
        self._wird_card.update(
            wird_name=sched.day_wird(),
            fraction=session.overall_fraction,
            done_items=done_items,
            total=session.total_items,
        )

        today = sched.today_label()
        greet = sched.greeting()
        self._lbl_date.text = ar(f"{today} — {greet}")

    # ── Navigation ───────────────────────────────────────────────────

    def _open_drawer(self):
        self._drawer.open()

    def _on_wird_nav(self):
        """Load the daily wird session into wird_reader, then navigate."""
        app = App.get_running_app()
        app.root.get_screen("wird_reader").load(
            app.daily_wird_session, "الورد اليومي", back="home"
        )
        _navigate("wird_reader")
