"""أدعية مختارة — read-only scrollable list."""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp

from core.constants import CARD_BG, GREEN_BG, GOLD
from core.arabic import ar
from data.content import DUAS
from presentation.widgets.backgrounds import draw_card, navy_bg
from presentation.widgets.labels import ArabicLabel
from presentation.widgets.nav import TopBar


class AdiyaScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="adiya", **kw)

        root = BoxLayout(orientation="vertical")
        navy_bg(root)
        root.add_widget(TopBar(title="أدعية مختارة", back_screen="awrad_menu"))

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False, bar_width=0)
        inner  = BoxLayout(orientation="vertical", size_hint_y=None,
                           padding=[dp(12), dp(10)], spacing=dp(12))
        inner.bind(minimum_height=inner.setter("height"))

        for dua in DUAS:
            card = BoxLayout(orientation="vertical", size_hint_y=None,
                             padding=dp(16), spacing=dp(6))
            draw_card(card, fill=GREEN_BG, radius=14, border_alpha=0.30)

            title_lbl = ArabicLabel(text=ar(dua["title"]), font_size=sp(17),
                                    bold=True, color=GOLD,
                                    size_hint_y=None, height=dp(30))
            card.add_widget(title_lbl)

            text_lbl = ArabicLabel(text=ar(dua["text"]), font_size=sp(16),
                                   color=(1, 1, 1, 0.90), size_hint_y=None)
            text_lbl.bind(texture_size=lambda w, ts:
                          setattr(w, "height", ts[1] + dp(8)))
            card.add_widget(text_lbl)
            card.bind(minimum_height=card.setter("height"))
            inner.add_widget(card)

        scroll.add_widget(inner)
        root.add_widget(scroll)
        self.add_widget(root)
