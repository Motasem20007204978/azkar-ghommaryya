"""PrayerSchedule — next-prayer lookup and day-of-week utilities."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date as date_cls, datetime
from zoneinfo import ZoneInfo

from adhanpy.PrayerTimes import PrayerTimes
from adhanpy.calculation.CalculationMethod import CalculationMethod
from adhanpy.calculation.CalculationParameters import CalculationParameters
from adhanpy.calculation.Madhab import Madhab
from adhanpy.calculation.PrayerAdjustments import PrayerAdjustments

from domain.location import Location, LocationRepository

_ARABIC_INDIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
_GREGORIAN_MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]


@dataclass(frozen=True)
class Prayer:
    name: str
    time: str  # "HH:MM" 24-hour


def _calculate_prayers(for_date: date_cls, loc: Location) -> list[Prayer]:
    """Prayer times for `loc` on `for_date`, via the adhan library."""
    tz = ZoneInfo(loc.city.tz)
    params = CalculationParameters(method=CalculationMethod[loc.city.method])
    params.madhab = Madhab.SHAFI
    if loc.city.adjustments:
        params.adjustments = PrayerAdjustments(**dict(loc.city.adjustments))
    times = PrayerTimes(
        (loc.lat, loc.lng),
        datetime(for_date.year, for_date.month, for_date.day),
        calculation_parameters=params,
        time_zone=tz,
    )
    return [
        Prayer("الفجر", times.fajr.astimezone(tz).strftime("%H:%M")),
        Prayer("الشروق", times.sunrise.astimezone(tz).strftime("%H:%M")),
        Prayer("الظهر", times.dhuhr.astimezone(tz).strftime("%H:%M")),
        Prayer("العصر", times.asr.astimezone(tz).strftime("%H:%M")),
        Prayer("المغرب", times.maghrib.astimezone(tz).strftime("%H:%M")),
        Prayer("العشاء", times.isha.astimezone(tz).strftime("%H:%M")),
    ]


class PrayerSchedule:
    """Prayer times for the user's chosen location, calculated daily via adhan."""

    def __init__(self, content, location_repo: LocationRepository):
        self._content = content
        self._location_repo = location_repo
        self._cached_date: date_cls | None = None
        self._cached_prayers: list[Prayer] = []

    @property
    def location(self) -> Location:
        return self._location_repo.get()

    def _now(self) -> datetime:
        return datetime.now(ZoneInfo(self.location.city.tz))

    def invalidate(self) -> None:
        """Drop the cached day — call after the location changes."""
        self._cached_date = None

    @property
    def PRAYERS(self) -> list[Prayer]:
        loc = self.location
        today = datetime.now(ZoneInfo(loc.city.tz)).date()
        if today != self._cached_date:
            self._cached_prayers = _calculate_prayers(today, loc)
            self._cached_date = today
        return self._cached_prayers

    # ── Queries ─────────────────────────────────────────────────────

    def next_prayer(self) -> tuple[Prayer, int]:
        """Return (next_prayer, minutes_remaining)."""
        now = self._now()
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

    def today_label(self) -> str:
        """e.g. 'الثلاثاء'"""
        day_idx = (self._now().weekday() + 1) % 7  # Mon=0→Sun=0
        return self._content.day_names[day_idx]

    def today_full_label(self) -> str:
        """e.g. 'الثلاثاء، ١٦ أغسطس' — weekday + Gregorian day/month, Arabic-
        Indic digits, no greeting phrase."""
        today = self._now()
        day_digits = str(today.day).translate(_ARABIC_INDIC_DIGITS)
        month = _GREGORIAN_MONTHS[today.month - 1]
        return f"{self.today_label()}، {day_digits} {month}"

