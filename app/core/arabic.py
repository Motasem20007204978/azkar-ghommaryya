try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def ar(text: str) -> str:
        """Reshape Arabic text and apply bidi ordering for correct RTL display in Kivy."""
        return get_display(arabic_reshaper.reshape(str(text)))

except ImportError:
    def ar(text: str) -> str:
        return str(text)


def ar_num(n: int) -> str:
    """Convert Western digits to Arabic-Indic numerals (٠١٢…)."""
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
