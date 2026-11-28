# Prayer times by location

Prayer times follow the user's chosen location: auto-detected with GPS, or
picked from a city list. The calculation is offline. Only the city list can
be refreshed from the server.

## How it works

| Piece | File | Role |
| ----- | ---- | ---- |
| City model + validation | `src/data/cities.py` | `City` dataclass, `parse_cities()` skips malformed rows |
| City list (seed) | `assets/content/v2/cities.json` | Bundled with the app, 42 cities |
| Loading | `src/domain/content.py` | `ContentRepository.cities`: synced cache if valid, else the seed |
| Remote sync | `src/domain/content_sync.py` | `cities` is one more section (see `HETZNER_CONTENT_HOSTING.md`) |
| Saved choice | `src/domain/location.py` | `LocationRepository` (`location.json`), default Gaza, `nearest_city()` |
| Calculation | `src/domain/prayer.py` | `PrayerSchedule` reads the saved location; `invalidate()` after a change |
| Search | `src/domain/city_search.py` | Fuzzy Arabic/English search by city or country |
| UI | `presentation/controls/location_picker.py`, `views/settings.py`, `controls/cards.py` | Settings card, city dialog, "تغيير" pill on Home's prayer card |

Calculation uses `adhanpy` with the city's `method` and optional per-prayer
minute `adjustments`. Gaza (and Khan Younis, Rafah) carry the Gaza Ministry
of Awqaf offsets. Other cities use none.

## `cities.json`

```json
{
  "version": 2,
  "data": [
    {
      "id": "gaza", "name": "غزة", "country": "فلسطين", "en": "Gaza Palestine",
      "lat": 31.5017, "lng": 34.4668, "tz": "Asia/Gaza", "method": "EGYPTIAN",
      "adjustments": {"sunrise": 1, "dhuhr": -1, "maghrib": 2, "isha": -1}
    }
  ]
}
```

- `method` must be an `adhanpy` `CalculationMethod` name (`EGYPTIAN`,
  `UMM_AL_QURA`, `MUSLIM_WORLD_LEAGUE`, `KARACHI`, `DUBAI`, `KUWAIT`, `QATAR`,
  `SINGAPORE`, `NORTH_AMERICA`, `UOIF`, ...).
- `tz` must be a valid IANA zone (`tzdata` is bundled).
- `adjustments` is optional; keys are `fajr sunrise dhuhr asr maghrib isha`,
  values are whole minutes.
- `country` (Arabic) is shown under the city name; `country` and `en` are
  searched too.
- Invalid rows (unknown method or zone, bad coordinates, empty name,
  duplicate id) are skipped. A synced file that does not contain `gaza`, or
  that fails to parse, is ignored and the bundled seed is used.

### Update the list without a new APK

1. Edit `assets/content/v2/cities.json` and raise `"version"`.
2. Upload it (needs `--acl public-read`):

   ```bash
   aws s3 cp assets/content/v2/cities.json s3://azkar-bucket/v2/cities.json --acl public-read --endpoint-url https://hel1.your-objectstorage.com
   ```

3. Verify: `uv run --with pytest python -m pytest tests/test_hetzner_links.py tests/test_cities.py -v`

Devices pick it up within 24 h. Adding a city, fixing coordinates, or
changing a method or offsets all work this way. Changes to the app UI still
need a release.

## Choosing a location

- **GPS** ("تحديد تلقائي"): the position snaps to the nearest bundled city,
  which supplies the timezone and method, so no network is needed. The
  coordinates themselves are used for the calculation. The label reads
  "موقعي (قرب اسم المدينة)".
- **City list** ("اختيار مدينة"): a searchable dialog. The current city is
  ticked.
- **Home**: the prayer card shows the current city with a "تغيير" pill that
  opens Settings.

### Search

`city_search.search()` folds Arabic spelling variants (أ/إ/آ = ا, ى = ي,
ة = ه, diacritics, tatweel, leading "ال") and tolerates small typos. Every
query word must match, so `غزه`, `القاهره`, `رياظ`, `فلسطين` (all its cities),
`cairo` and `egypt` all work.

## Location permission (Android)

Pressing "تحديد تلقائي" does, in order:

1. Permission not granted: ask for it. Once granted it is never asked again,
   until the user revokes it in device settings.
2. Permanently blocked ("don't ask again"): a dialog offers to open the app's
   settings.
3. Location service (GPS) off: a dialog with "تفعيل الموقع" opens the device
   location settings; the app waits up to 2 minutes and continues detection by
   itself once it is switched on.
4. Otherwise read the position once (never continuous tracking), save, and
   refresh.

Manifest permissions: `ACCESS_COARSE_LOCATION`, `ACCESS_FINE_LOCATION`
(`[tool.flet.android.permission]` in `pyproject.toml`). GPS comes from the
`flet-geolocator` package, pinned to the Flet version. The location is stored
only on the device.

## Known limits

- A GPS fix far from every bundled city borrows the nearest city's timezone
  and method. Add cities to `cities.json` to cover such areas.
- Prayer times are unverified against an official calendar outside Gaza.
- The GPS and permission flow is only testable on a real device or APK.

## Tests

`tests/test_cities.py` (offline): seed validity, every city calculates, bad
rows skipped, Gaza offsets, nearest city, fuzzy search.
