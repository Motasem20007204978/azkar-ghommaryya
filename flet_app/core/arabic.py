"""Arabic text helpers for the Flet port.

Flet renders through Flutter, which shapes and bidi-orders Arabic text
correctly on its own — unlike Kivy's sdl2 text provider. So `ar()` here is
just a passthrough kept for call-site parity with the Kivy code
(app/core/arabic.py). `ar_num()` is also a passthrough: Western digits are
used as-is, no Eastern Arabic-Indic conversion.
"""


def ar(text) -> str:
    return str(text)


def ar_num(n) -> str:
    return str(n)
