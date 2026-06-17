"""Composite card widgets used on the Home screen and counter screens."""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, RoundedRectangle, Line, Ellipse, Rectangle
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty
from kivymd.uix.label import MDIcon

from core.constants import (
    CARD_BG, GREEN_BG, AMBER_BG, GOLD, GOLD_13, TEXT_LT, TEXT_DIM,
)
from core.arabic import ar, ar_num
from presentation.widgets.labels import ArabicLabel


# ── Helpers ─────────────────────────────────────────────────────────

class _CircleBtn(ButtonBehavior, AnchorLayout):
    """Circular icon button (canvas circle + MDIcon child)."""

    def __init__(self, icon, icon_size=sp(20), icon_color=(1, 1, 1, 0.90),
                 bg_color=(0, 0, 0, 0.35), size_px=dp(40), **kw):
        kw.setdefault("size_hint", (None, None))
        kw.setdefault("size", (size_px, size_px))
        kw.setdefault("anchor_x", "center")
        kw.setdefault("anchor_y", "center")
        super().__init__(**kw)
        self._bg_col = bg_color
        self.bind(pos=self._draw, size=self._draw)
        self.add_widget(MDIcon(
            icon=icon, font_size=icon_size,
            theme_text_color="Custom", text_color=list(icon_color),
            halign="center", valign="middle",
        ))

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self._bg_col)
            Ellipse(pos=self.pos, size=self.size)


# ── Progress bar ────────────────────────────────────────────────────

class GreenBar(Widget):
    """Rounded horizontal progress bar with configurable fill colour."""
    value = NumericProperty(0.0)

    def __init__(self, fill_color=None, **kw):
        self._fill_color = fill_color or (0.10, 0.50, 0.30, 1)
        super().__init__(**kw)
        self.bind(pos=self._draw, size=self._draw, value=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        r = self.height / 2
        with self.canvas:
            Color(1, 1, 1, 0.20)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
            fw = max(self.height, self.width * max(0.0, min(1.0, self.value)))
            Color(*self._fill_color)
            RoundedRectangle(pos=self.pos, size=(fw, self.height), radius=[r])


# ── Next-prayer card ────────────────────────────────────────────────

class PrayerCard(BoxLayout):
    """Green card: time badge · prayer name · countdown · all-prayers strip."""

    def __init__(self, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(205))
        super().__init__(orientation="vertical",
                         padding=[dp(14), dp(12), dp(14), dp(10)],
                         spacing=0, **kw)
        self._redraw_bg()
        self.bind(pos=self._redraw_bg, size=self._redraw_bg)

        # ── Row 1: time badge (left) · "الصلاة القادمة" (right) ─────
        hdr = BoxLayout(size_hint_y=None, height=dp(28))

        # Dark rounded pill for the prayer time
        self._badge = BoxLayout(size_hint=(None, None), size=(dp(72), dp(26)),
                                padding=[dp(10), dp(3)])
        def _badge_bg(w, *_):
            w.canvas.before.clear()
            with w.canvas.before:
                Color(0, 0, 0, 0.32)
                RoundedRectangle(pos=w.pos, size=w.size, radius=[dp(9)])
        self._badge.bind(pos=_badge_bg, size=_badge_bg)
        self._lbl_time = ArabicLabel(text="", font_size=sp(15), bold=True,
                                     color=(1, 1, 1, 0.95), halign="center")
        self._badge.add_widget(self._lbl_time)
        hdr.add_widget(self._badge)

        hdr.add_widget(Widget())
        hdr.add_widget(ArabicLabel(text="الصلاة القادمة", font_size=sp(18),
                                   color=(1, 1, 1, 0.45), halign="right",
                                   size_hint_x=None, width=dp(110)))
        self.add_widget(hdr)

        # ── Row 2: huge prayer name ──────────────────────────────────
        self._lbl_name = ArabicLabel(text="", font_size=sp(46), bold=True,
                                     color=(1, 1, 1, 1.0), halign="center",
                                     size_hint_y=None, height=dp(62))
        self.add_widget(self._lbl_name)

        # ── Row 3: countdown sentence (teal) ────────────────────────
        self._lbl_cd = ArabicLabel(text="", font_size=sp(15),
                                   color=(0.22, 0.88, 0.50, 1.0), halign="center",
                                   size_hint_y=None, height=dp(26))
        self.add_widget(self._lbl_cd)

        # ── Thin separator ───────────────────────────────────────────
        self.add_widget(Widget(size_hint_y=None, height=dp(8)))
        sep = Widget(size_hint_y=None, height=dp(1))
        def _sep(w, *_):
            w.canvas.clear()
            with w.canvas:
                Color(1, 1, 1, 0.12)
                Line(points=[w.x + dp(6), w.center_y,
                             w.right - dp(6), w.center_y], width=dp(0.8))
        sep.bind(pos=_sep, size=_sep)
        self.add_widget(sep)
        self.add_widget(Widget(size_hint_y=None, height=dp(6)))

        # ── Row 4: all-prayers strip (RTL order: عشاء…فجر) ──────────
        self._prayers_row = BoxLayout(orientation="horizontal",
                                      size_hint_y=None, height=dp(50),
                                      spacing=dp(2))
        self.add_widget(self._prayers_row)

    # ── Public ────────────────────────────────────────────────────────

    def update(self, prayer_name: str, prayer_time: str, countdown: str,
               all_prayers=None, next_idx: int = 0):
        self._lbl_name.text = prayer_name
        self._lbl_time.text = prayer_time
        self._lbl_cd.text   = countdown
        if all_prayers is not None:
            self._prayers_row.clear_widgets()
            n = len(all_prayers)
            # Reverse so latest prayer (عشاء) is on the left in LTR layout,
            # which gives correct RTL visual reading order فجر…عشاء.
            for i, p in enumerate(reversed(all_prayers)):
                is_active = (n - 1 - i) == next_idx
                self._prayers_row.add_widget(
                    self._make_prayer_item(p.name, p.time, is_active)
                )

    # ── Private ───────────────────────────────────────────────────────

    @staticmethod
    def _make_prayer_item(name: str, time: str, active: bool):
        item = BoxLayout(orientation="vertical", spacing=0,
                         padding=[dp(2), dp(5)])
        if active:
            def _d(w, *_):
                w.canvas.before.clear()
                with w.canvas.before:
                    Color(0.0, 0.20, 0.10, 0.90)
                    RoundedRectangle(pos=w.pos, size=w.size, radius=[dp(10)])
            item.bind(pos=_d, size=_d)
        alpha = 1.0 if active else 0.46
        item.add_widget(ArabicLabel(
            text=name, font_size=sp(15), bold=active,
            color=(1, 1, 1, alpha), halign="center",
            size_hint_y=None, height=dp(20)))
        item.add_widget(ArabicLabel(
            text=time, font_size=sp(15), bold=active,
            color=(1, 1, 1, alpha), halign="center",
            size_hint_y=None, height=dp(20)))
        return item

    def _redraw_bg(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            # Drop shadow
            # Color(0, 0, 0, 0.22)
            # RoundedRectangle(pos=(self.x + dp(2), self.y - dp(4)),
            #                  size=self.size, radius=[dp(22)])
            # Main fill
            Color(*GREEN_BG)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(22)])
            # Decorative light circles (top-left + bottom-right)
            # Color(1, 1, 1, 0.07)
            # Ellipse(pos=(self.x - dp(18), self.top - dp(72)),
            #         size=(dp(110), dp(110)))
            # Color(1, 1, 1, 0.05)
            # Ellipse(pos=(self.right - dp(62), self.y - dp(18)),
            #         size=(dp(96), dp(96)))
            # Inner top highlight
            # Color(1, 1, 1, 0.06)
            # RoundedRectangle(pos=(self.x, self.top - dp(26)),
            #                  size=(self.width, dp(26)),
            #                  radius=[dp(22), dp(22), dp(4), dp(4)])


# ── Daily-wird card ─────────────────────────────────────────────────

class WirdCard(BoxLayout):
    """Amber card: play btn + wird name + gold bar + stats + nav button."""

    def __init__(self, wird_name="", fraction=0.0, done_items=0, total=0,
                 on_navigate=None, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(162))
        super().__init__(orientation="vertical",
                         padding=[dp(16), dp(12), dp(16), dp(12)],
                         spacing=dp(8), **kw)
        self._nav_cb  = on_navigate
        self._fraction = fraction
        self._redraw_bg()
        self.bind(pos=self._redraw_bg, size=self._redraw_bg)

        # ── Header label ─────────────────────────────────────────────
        hdr = BoxLayout(size_hint_y=None, height=dp(20))
        hdr.add_widget(Widget())
        hdr.add_widget(ArabicLabel(text="ورد اليوم", font_size=sp(18),
                                   color=(1, 1, 1, 0.50), halign="right",
                                   size_hint_x=None, width=dp(80)))
        self.add_widget(hdr)

        # ── Main row: play button (left) + wird name (right) ───────────
        main_row = BoxLayout(orientation="horizontal",
                             size_hint_y=None, height=dp(50), spacing=dp(12))
        play = _CircleBtn("play", icon_size=sp(18), bg_color=(0, 0, 0, 0.35),
                          size_px=dp(42))
        play.bind(on_press=self._on_nav)
        main_row.add_widget(play)

        self._lbl = ArabicLabel(text=wird_name, font_size=sp(22), bold=True,
                                color=(1, 1, 1, 1), halign="right")
        main_row.add_widget(self._lbl)
        self.add_widget(main_row)

        # ── Gold progress bar (full width) ───────────────────────────
        self._bar_w = Widget(size_hint_y=None, height=dp(5))
        self._bar_w.bind(pos=self._draw_bar, size=self._draw_bar)
        self.add_widget(self._bar_w)

        # ── Stats row RTL: pct (right) | spacer | items (left) ──────
        stats = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(8))
        self._lbl_pct = ArabicLabel(
            text=ar(f"مكتمل {ar_num(0)}٪"),
            font_size=sp(15), color=GOLD, halign="right",
            size_hint_x=None, width=dp(90))
        stats.add_widget(self._lbl_pct)
        stats.add_widget(Widget())
        self._lbl_items = ArabicLabel(
            text=ar(f"{ar_num(done_items)} / {ar_num(total)} أجزاء"),
            font_size=sp(15), color=(1, 1, 1, 0.60), halign="left")
        stats.add_widget(self._lbl_items)
        # down = _CircleBtn("chevron-down", icon_size=sp(16),
        #                   bg_color=(0, 0, 0, 0.30), size_px=dp(34))
        # down.bind(on_press=self._on_nav)
        # stats.add_widget(down)
        self.add_widget(stats)

    # ── Public ────────────────────────────────────────────────────────

    def update(self, wird_name: str, fraction: float,
               done_items: int = 0, total: int = 0):
        self._fraction   = fraction
        self._lbl.text   = ar(wird_name)
        self._draw_bar(self._bar_w)
        pct = int(fraction * 100)
        self._lbl_pct.text   = ar(f"مكتمل {ar_num(pct)}٪")
        self._lbl_items.text = ar(f"{ar_num(done_items)} / {ar_num(total)} أجزاء")

    # ── Private ───────────────────────────────────────────────────────

    def _on_nav(self, *_):
        if self._nav_cb:
            self._nav_cb()

    def _draw_bar(self, w, *_):
        w.canvas.clear()
        with w.canvas:
            Color(1, 1, 1, 0.18)
            RoundedRectangle(pos=w.pos, size=w.size, radius=[dp(3)])
            fw = max(dp(5), w.width * max(0.0, min(1.0, self._fraction)))
            Color(*GOLD)
            # RTL: fill grows from the right edge leftward
            RoundedRectangle(pos=(w.right - fw, w.y), size=(fw, w.height), radius=[dp(3)])

    def _redraw_bg(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(0, 0, 0, 0.22)
            RoundedRectangle(pos=(self.x + dp(2), self.y - dp(4)),
                             size=self.size, radius=[dp(22)])
            Color(*AMBER_BG)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(22)])
            # Color(1, 1, 1, 0.06)
            # RoundedRectangle(pos=(self.x, self.top - dp(22)),
            #                  size=(self.width, dp(22)),
            #                  radius=[dp(22), dp(22), dp(4), dp(4)])


# ── Hikma card ──────────────────────────────────────────────────────

class HikmaCard(BoxLayout):
    """Dark card: gold side-bar + wisdom text + attribution."""

    def __init__(self, text="", source="", **kw):
        kw.setdefault("size_hint_y", None)
        super().__init__(orientation="vertical",
                         padding=[dp(18), dp(14)], spacing=dp(8), **kw)
        draw_card_on(self, fill=CARD_BG)

        # Header: gold side-bar + title
        hdr = BoxLayout(size_hint_y=None, height=dp(24), spacing=dp(8))
        hdr.add_widget(Widget())
        hdr.add_widget(ArabicLabel(text="حكمة اليوم", font_size=sp(18), bold=True,
                                   color=GOLD, halign="right",
                                   size_hint_x=None, width=dp(130)))
        bar = Widget(size_hint=(None, None), size=(dp(3), dp(20)))
        with bar.canvas:
            Color(*GOLD)
            self._bar_rect = Rectangle(pos=bar.pos, size=bar.size)
        bar.bind(pos=lambda w, *_: setattr(self._bar_rect, 'pos', w.pos),
                 size=lambda w, *_: setattr(self._bar_rect, 'size', w.size))
        hdr.add_widget(bar)
        self.add_widget(hdr)

        # Thin gold divider
        div = Widget(size_hint_y=None, height=dp(1))
        def _upd_div(w, *_):
            w.canvas.clear()
            with w.canvas:
                Color(GOLD[0], GOLD[1], GOLD[2], 0.22)
                Line(points=[w.x + dp(4), w.center_y, w.right - dp(4), w.center_y],
                     width=dp(0.8))
        div.bind(pos=_upd_div, size=_upd_div)
        self.add_widget(div)

        # Wisdom text
        self._lbl_text = ArabicLabel(text=text, font_size=sp(17),
                                     color=TEXT_LT, halign="right",
                                     size_hint_y=None, height=dp(58))
        self._lbl_text.bind(texture_size=lambda w, ts: setattr(w, "height", ts[1] + dp(6)))
        self.add_widget(self._lbl_text)

        self._lbl_src = ArabicLabel(text=source, font_size=sp(15),
                                    color=TEXT_DIM, halign="left",
                                    size_hint_y=None, height=dp(22))
        self._lbl_src.bind(texture_size=lambda w, ts: setattr(w, "height", ts[1] + dp(4)))
        self.add_widget(self._lbl_src)

        self.bind(minimum_height=self.setter("height"))

    def update(self, text: str, source: str):
        self._lbl_text.text = ar(text)
        self._lbl_src.text  = ar(source)


def draw_card_on(widget, fill=None, radius=18):
    """canvas.before helper with shadow + fill + inner highlight + gold border."""
    _fill = fill or CARD_BG

    def _d(*_):
        widget.canvas.before.clear()
        with widget.canvas.before:
            # Color(0, 0, 0, 0.18)
            # RoundedRectangle(pos=(widget.x + dp(2), widget.y - dp(4)),
                            #  size=widget.size, radius=[dp(radius)])
            Color(*_fill)
            RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(radius)])
            Color(1, 1, 1, 0.05)
            RoundedRectangle(pos=(widget.x, widget.top - dp(radius)),
                             size=(widget.width, dp(radius)),
                             radius=[dp(radius), dp(radius), dp(4), dp(4)])
            Color(GOLD[0], GOLD[1], GOLD[2], 0.35)
            Line(rounded_rectangle=(widget.x, widget.y,
                                    widget.width, widget.height, dp(radius)),
                 width=dp(1.2))
    widget.bind(pos=_d, size=_d)
    _d()
