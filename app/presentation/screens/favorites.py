from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.button import Button
from kivy.metrics import dp, sp
from kivy.app import App
from kivymd.uix.label import MDIcon

from core.constants import CARD_BG, GOLD, TEXT_LT
from core.arabic import ar
from presentation.widgets.backgrounds import draw_card, navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import NavBar, TopBar, _navigate


class _HeartButton(ButtonBehavior, AnchorLayout):
    def __init__(self, **kw):
        kw.setdefault("size_hint", (None, 1))
        kw.setdefault("width", dp(40))
        super().__init__(**kw)
        self.add_widget(MDIcon(icon="heart", font_size=sp(22),
                               theme_text_color="Custom", text_color=list(GOLD)))


class FavoritesScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="favorites", **kw)

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="المفضلة"))

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False, bar_width=0)
        self._list = BoxLayout(orientation="vertical", size_hint_y=None,
                               padding=[dp(12), dp(12)], spacing=dp(10))
        self._list.bind(minimum_height=self._list.setter("height"))
        scroll.add_widget(self._list)
        root.add_widget(scroll)
        root.add_widget(NavBar(active="favorites"))
        self.add_widget(root)

    def on_pre_enter(self, *_):
        self._rebuild()

    def _rebuild(self):
        self._list.clear_widgets()
        favs = App.get_running_app().favorites.all()
        if not favs:
            self._list.add_widget(
                ArabicLabel(text="لا توجد عناصر محفوظة بعد",
                            color=(GOLD[0], GOLD[1], GOLD[2], 0.65), font_size=sp(17),
                            size_hint_y=None, height=dp(80))
            )
            return
        for fav in favs:
            self._list.add_widget(self._make_card(fav))

    def _make_card(self, fav: dict):
        row = BoxLayout(size_hint_y=None, height=dp(76),
                        padding=[dp(10), dp(8)], spacing=dp(8))
        draw_card(row, fill=CARD_BG, radius=12, border_alpha=0.25)

        # Remove heart button
        rm = _HeartButton()
        rm.bind(on_press=lambda _, k=fav["key"]: self._remove(k))
        row.add_widget(rm)

        # Text snippet → navigates to source screen on tap
        snippet = fav["text"].split("\n")[0][:60]
        open_btn = Button(text=ar(snippet), font_name="Amiri",
                          background_color=(0, 0, 0, 0), color=TEXT_LT,
                          font_size=sp(16), halign="right", valign="middle")
        open_btn.bind(size=lambda w, *_: setattr(w, "text_size", (w.width, None)))
        open_btn.bind(on_press=lambda _, s=fav["source"]: _navigate(s))
        row.add_widget(open_btn)
        return row

    def _remove(self, key: str):
        App.get_running_app().favorites.remove(key)
        self._rebuild()
