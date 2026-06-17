"""PrayerSchedule — next-prayer lookup and day-of-week utilities."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime

from data.content import DAY_NAMES
from data.wird import DAY_WIRD_MAP


@dataclass(frozen=True)
class Prayer:
    name: str
    time: str  # "HH:MM" 24-hour


class PrayerSchedule:
    """Static placeholder times; swap PRAYERS for adhan-calculated times later."""

    PRAYERS = [
        Prayer("الفجر",  "04:25"),
        Prayer("الشروق", "05:52"),
        Prayer("الظهر",  "12:10"),
        Prayer("العصر",  "15:35"),
        Prayer("المغرب", "18:48"),
        Prayer("العشاء", "20:18"),
    ]

    # ── Queries ─────────────────────────────────────────────────────

    def next_prayer(self) -> tuple[Prayer, int]:
        """Return (next_prayer, minutes_remaining)."""
        now = datetime.now()
        now_min = now.hour * 60 + now.minute
        for p in self.PRAYERS:
            h, m = map(int, p.time.split(":"))
            total = h * 60 + m
            if total > now_min:
                return p, total - now_min
        # Past all prayers today → wrap to Fajr tomorrow
        first = self.PRAYERS[0]
        h, m = map(int, first.time.split(":"))
        return first, (24 * 60 + h * 60 + m) - now_min

    def countdown_label(self) -> str:
        """Short Arabic countdown string (Western digits) for compact display."""
        _, mins = self.next_prayer()
        hh, mm = divmod(mins, 60)
        return f"ساعة {hh} و{mm} د" if hh else f"دقيقة {mm}"

    def countdown_sentence(self) -> str:
        """Full Arabic sentence with proper grammar and Arabic-Indic digits."""
        _, mins = self.next_prayer()
        hh, mm = divmod(mins, 60)
        _a = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
        def _n(x: int) -> str: return str(x).translate(_a)
        if hh == 0:
            return f"المتبقي: {_n(mm)} دقيقة"
        if hh == 1:
            h_str = "ساعة"
        elif hh == 2:
            h_str = "ساعتين"
        else:
            h_str = f"{_n(hh)} ساعات"
        return f"المتبقي: {h_str} و{_n(mm)} دقيقة" if mm else f"المتبقي: {h_str}"

    @staticmethod
    def today_label() -> str:
        """e.g. 'الثلاثاء'"""
        day_idx = (datetime.now().weekday() + 1) % 7  # Mon=0→Sun=0
        return DAY_NAMES[day_idx]

    @staticmethod
    def greeting() -> str:
        h = datetime.now().hour
        if h < 5:   return "ليلة مباركة"
        if h < 12:  return "صباح النور"
        if h < 17:  return "نهار مبارك"
        if h < 20:  return "مساء الخير"
        return "مساء النور"

    @staticmethod
    def day_wird() -> str:
        day_idx = (datetime.now().weekday() + 1) % 7
        return DAY_WIRD_MAP.get(day_idx, "الوظيفة الشاذلية")
