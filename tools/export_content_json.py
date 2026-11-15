"""One-time export: dumps the Python content modules under src/data/ into the
standardized {"version": 1, "data": ...} JSON schema under assets/content/.

Re-run this after editing src/data/*.py (before those modules are deleted)
to regenerate the bundled seed data. The output files are also what gets
uploaded to the server (domain.content_sync.CONTENT_BASE_URL) for remote
updates.

Run from the project root:
    uv run python tools/export_content_json.py
"""
from __future__ import annotations
import json
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SRC = os.path.join(_ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

OUT_DIR = os.path.join(_ROOT, "assets", "content")


def _write(section: str, data) -> None:
    path = os.path.join(OUT_DIR, f"{section}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "data": data}, f, ensure_ascii=False, indent=2)
    print(f"wrote {path}")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)

    from data.ahzab import AHZAB
    _write("ahzab", AHZAB)

    from data.azkar import WIRD_SABAH, WIRD_MASAA
    _write("azkar", {"sabah": WIRD_SABAH, "masaa": WIRD_MASAA})

    from data.adiya import ADIYA
    _write("adiya", ADIYA)

    from data.awrad import AWRAD_TEXTS
    _write("awrad", AWRAD_TEXTS)

    from data.muaqqibat import (
        MUAQQIBAT_FAJR, MUAQQIBAT_DHUHR, MUAQQIBAT_ASR, MUAQQIBAT_MAGHRIB, MUAQQIBAT_ISHA,
    )
    _write("muaqqibat", {
        "fajr": MUAQQIBAT_FAJR,
        "dhuhr": MUAQQIBAT_DHUHR,
        "asr": MUAQQIBAT_ASR,
        "maghrib": MUAQQIBAT_MAGHRIB,
        "isha": MUAQQIBAT_ISHA,
    })

    from data.wird import DAILY_WIRD, WAZIFA_SHADHILIYYA, WIRD_AM, DAY_WIRD_MAP
    _write("wird", {
        "daily_wird": DAILY_WIRD,
        "wazifa_shadhiliyya": WAZIFA_SHADHILIYYA,
        "wird_am": WIRD_AM,
        "day_wird_map": DAY_WIRD_MAP,
    })

    from data.content import HIKAM, DUAS, JUMMAH_SECTIONS, DAY_NAMES
    _write("content", {
        "hikam": HIKAM,
        "duas": DUAS,
        "jummah_sections": JUMMAH_SECTIONS,
        "day_names": DAY_NAMES,
    })


if __name__ == "__main__":
    main()
