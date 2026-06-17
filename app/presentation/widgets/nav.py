"""NavBar and TopBar widgets."""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, Line
from kivy.metrics import dp, sp
from kivy.app import App
from kivy.uix.screenmanager import SlideTransition
from kivymd.uix.label import MDIcon

from core.constants import NAV_BG, GOLD, TEXT_ON_DARK
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.buttons import GoldButton

# RTL order: rightmost tab first in visual reading direction.
# BoxLayout adds left→right, so reverse the list to place Home on the right.
_TABS = [
    ("الإعدادات", "settings",  "cog-outline"),
    ("المفضلة",   "favorites", "heart-outline"),
    ("المسبحة",   "tasbih",    "circle-multiple-outline"),
    ("الرئيسية",  "home",      "home-variant"),
]


class _NavItem(ButtonBehavior, BoxLayout):
    def __init__(self, icon_name, label, active=False, **kw):
        super().__init__(orientation="vertical",
                         padding=[dp(2), dp(7)], spacing=dp(2), **kw)
        col = GOLD if active else TEXT_ON_DARK
        wrap = AnchorLayout(size_hint=(1, 0.6))
        wrap.add_widget(MDIcon(icon=icon_name, font_size=sp(22),
                               theme_text_color="Custom",
                               text_color=list(col)))
        self.add_widget(wrap)
        self.add_widget(ArabicLabel(text=label, font_size=sp(15),
                                    bold=active, color=col,
                                    size_hint=(1, 0.4)))


class NavBar(BoxLayout):
    """Bottom navigation bar — 4 tabs, gold top-separator."""

    def __init__(self, active: str = "home", **kw):
        super().__init__(orientation="horizontal",
                         size_hint_y=None, height=dp(72), **kw)
        with self.canvas.before:
            Color(*NAV_BG)
            self._bg   = Rectangle(pos=self.pos, size=self.size)
            Color(GOLD[0], GOLD[1], GOLD[2], 0.30)
            self._sep  = Line(points=[], width=dp(0.9))
        self.bind(pos=self._upd, size=self._upd)

        for label, screen, icon in _TABS:
            item = _NavItem(icon, label, active=(screen == active))
            item.bind(on_press=lambda _, s=screen: _navigate(s))
            self.add_widget(item)

    def _upd(self, *_):
        self._bg.pos   = self.pos
        self._bg.size  = self.size
        self._sep.points = [self.x, self.top, self.right, self.top]


class _IconBtn(ButtonBehavior, AnchorLayout):
    """Small icon button for TopBar."""
    def __init__(self, icon, callback, **kw):
        kw.setdefault("size_hint", (None, None))
        kw.setdefault("size", (dp(44), dp(44)))
        kw.setdefault("anchor_x", "center")
        kw.setdefault("anchor_y", "center")
        super().__init__(**kw)
        self.add_widget(MDIcon(
            icon=icon, font_size=sp(22),
            theme_text_color="Custom", text_color=list(GOLD),
            halign="center", valign="middle",
        ))
        self.bind(on_press=lambda _: callback())


class TopBar(BoxLayout):
    """Screen header bar: back button (optional) + centred Arabic title + optional menu."""

    def __init__(self, title: str, back_screen: str | None = None,
                 on_menu=None, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(58))
        super().__init__(padding=[dp(8), dp(6)], spacing=dp(4), **kw)
        with self.canvas.before:
            Color(*NAV_BG)
            self._bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._upd, size=self._upd)

        # Left side: hamburger menu button
        if on_menu:
            self.add_widget(_IconBtn("menu", on_menu))
        elif back_screen:
            btn = GoldButton(text="→", size_hint=(None, 1), width=dp(44),
                             font_size=sp(20))
            btn.bind(on_press=lambda _: _navigate(back_screen, direction="right"))
            self.add_widget(btn)

        self.add_widget(ArabicLabel(text=title, font_size=sp(20), bold=True,
                                    color=GOLD))

        # Right side: back button when menu is also shown
        if on_menu and back_screen:
            btn = GoldButton(text="→", size_hint=(None, 1), width=dp(44),
                             font_size=sp(20))
            btn.bind(on_press=lambda _: _navigate(back_screen, direction="right"))
            self.add_widget(btn)

    def _upd(self, *_):
        self._bg.pos  = self.pos
        self._bg.size = self.size


def _navigate(screen: str, direction: str = "left"):
    sm = App.get_running_app().root
    if sm and sm.current != screen:
        sm.transition = SlideTransition(direction=direction)
        try:
            sm.current = screen
        except Exception:
            pass
