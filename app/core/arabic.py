"""Arabic text shaping helpers.

`ar()` reshapes Arabic letters into their connected presentation forms and
applies the bidi algorithm so the string renders correctly right-to-left in
Kivy (whose sdl2 text provider does no shaping or bidi of its own).

The reshape and bidi steps degrade independently: if only `python-bidi` is
missing we still reshape (connected letters, wrong direction is far more
legible than disconnected ones); if only `arabic_reshaper` is missing we
still bidi. Both are imported defensively so a packaging gap on one platform
never silently drops *all* shaping.
"""

# ── Reshaper (pure-Python, builds everywhere) ────────────────────────
try:
    import arabic_reshaper

    def _reshape(text: str) -> str:
        return arabic_reshaper.reshape(text)
except ImportError:  # pragma: no cover - environment-dependent
    def _reshape(text: str) -> str:
        return text


# ── Bidi (module path differs across python-bidi versions) ───────────
# python-bidi < 0.5 exposes `bidi.algorithm.get_display`; the 0.5+ Rust
# rewrite exposes `bidi.get_display`. Support both, and force RTL base
# direction so Arabic that starts with a digit/latin char still lays out
# right-to-left.
try:
    try:
        from bidi import get_display as _get_display          # 0.5+
    except ImportError:
        from bidi.algorithm import get_display as _get_display  # < 0.5

    def _bidi(text: str) -> str:
        return _get_display(text, base_dir="R")
except ImportError:  # pragma: no cover - environment-dependent
    def _bidi(text: str) -> str:
        return text


def ar(text) -> str:
    """Reshape Arabic and apply RTL bidi ordering for display in Kivy."""
    return _bidi(_reshape(str(text)))


def ar_num(n: int) -> str:
    """Convert Western digits to Arabic-Indic numerals (٠١٢…)."""
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
