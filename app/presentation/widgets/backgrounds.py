"""Background and card-drawing helpers (canvas.before)."""
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.metrics import dp
from core.constants import NAV_BG, CARD_BG, GOLD, image_path

_BG_IMAGE = image_path("background_.png")


def page_bg(widget):
    """Parchment background image stretched to fill the widget."""
    def _draw(*_):
        widget.canvas.before.clear()
        with widget.canvas.before:
            Color(1, 1, 1, 1)
            Rectangle(source=_BG_IMAGE, pos=widget.pos, size=widget.size)
    widget.bind(pos=_draw, size=_draw)
    _draw()


def make_bg(widget, color, rounded: bool = True, radius: float = 15):
    """Fill widget's background with a solid colour (flat or rounded)."""
    def _draw(*_):
        widget.canvas.before.clear()
        with widget.canvas.before:
            Color(*color)
            if rounded:
                RoundedRectangle(pos=widget.pos, size=widget.size,
                                 radius=[dp(radius)])
            else:
                Rectangle(pos=widget.pos, size=widget.size)
    widget.bind(pos=_draw, size=_draw)
    _draw()


def draw_card(widget, fill=None, border=None, radius: float = 16,
              border_alpha: float = 0.35):
    """Rounded card: shadow + fill + inner highlight + gold border."""
    _fill   = fill   or CARD_BG
    _border = border or (GOLD[0], GOLD[1], GOLD[2], border_alpha)

    def _d(*_):
        widget.canvas.before.clear()
        with widget.canvas.before:
            Color(0, 0, 0, 0.16)
            RoundedRectangle(pos=(widget.x + dp(2), widget.y - dp(3)),
                             size=widget.size, radius=[dp(radius)])
            Color(*_fill)
            RoundedRectangle(pos=widget.pos, size=widget.size,
                             radius=[dp(radius)])
            Color(1, 1, 1, 0.05)
            RoundedRectangle(
                pos=(widget.x + dp(1), widget.top - dp(radius * 1.1)),
                size=(widget.width - dp(2), dp(radius * 1.1)),
                radius=[dp(radius), dp(radius), dp(3), dp(3)])
            Color(*_border)
            Line(rounded_rectangle=(widget.x, widget.y,
                                    widget.width, widget.height,
                                    dp(radius)),
                 width=dp(1.2))
    widget.bind(pos=_d, size=_d)
    _d()


def navy_bg(widget):
    """Page background — now uses the parchment image."""
    page_bg(widget)
