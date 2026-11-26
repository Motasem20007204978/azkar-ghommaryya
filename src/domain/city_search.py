"""Forgiving city search: matches Arabic or English, by city or country.

Arabic is normalised so common spelling variants meet (غزه = غزة, أ/إ/آ = ا,
ى = ي, diacritics and tatweel dropped, a leading "ال" ignored), and words
within a small typo of a query word still match (e.g. "القاهره", "رياظ").
"""
from __future__ import annotations
import re
from difflib import SequenceMatcher

_MARKS = re.compile("[ً-ٰٟـ]")  # tashkeel, dagger alif, tatweel
_FOLD = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ئ": "ي", "ة": "ه", "ؤ": "و",
})


def _words(text: str) -> list[str]:
    text = _MARKS.sub("", text.lower()).translate(_FOLD)
    out = []
    for w in re.split(r"[^\w]+", text):
        if len(w) > 3 and w.startswith("ال"):
            w = w[2:]
        if w:
            out.append(w)
    return out


def _token_score(token: str, words: list[str]) -> int:
    best = 0
    for w in words:
        if w == token:
            return 4
        if w.startswith(token):
            best = max(best, 3)
        elif token in w:
            best = max(best, 2)
        elif len(token) >= 3 and len(w) >= 3 and SequenceMatcher(None, token, w).ratio() >= 0.75:
            best = max(best, 1)
    return best


def search(cities, query: str) -> list:
    """Cities matching every query word, best matches first (ties keep the
    bundled order). An empty query returns everything."""
    tokens = _words(query)
    if not tokens:
        return list(cities)
    scored = []
    for i, c in enumerate(cities):
        words = _words(f"{c.name} {c.country} {c.en}")
        total = 0
        for t in tokens:
            s = _token_score(t, words)
            if not s:
                break
            total += s
        else:
            scored.append((-total, i, c))
    scored.sort(key=lambda x: (x[0], x[1]))
    return [c for _, _, c in scored]
