<div dir="rtl">

# زاد الذاكر

[English below](#zad-al-dhakir-azkar-app)

تطبيق أندرويد (Python / Flet) لأذكار وأوراد الطريقة الشاذلية العلية: أذكار الصباح والمساء ومعقبات الصلاة، والأوراد والأحزاب والأدعية، ومسبحة رقمية، ومواقيت الصلاة دون إنترنت بحسب مدينتك، والمفضلة. المحتوى يتحدّث من الخادم دون إصدار جديد، والتطبيق يعمل دون اتصال.

## التشغيل السريع

```bash
uv sync
uv run python main.py
```

الاختبارات: `uv run --with pytest python -m pytest tests`. المتطلبات: Python 3.13 وأداة [uv](https://docs.astral.sh/uv/). الترخيص MIT. التفاصيل بالإنجليزية أدناه.

</div>

---

# Zad al-Dhakir (Azkar app)

![Python](https://img.shields.io/badge/python-3.13-blue) ![Flet](https://img.shields.io/badge/flet-0.86.0-02569B) ![Version](https://img.shields.io/badge/version-2.0.0-1B4332) ![Platform](https://img.shields.io/badge/platform-Android-3DDC84) ![License](https://img.shields.io/badge/license-MIT-green)

Offline-first Android app (Python and [Flet](https://flet.dev), Arabic RTL) for the daily azkar and awrad of the Shadhiliyya order. Flutter, the engine behind Flet, shapes and lays out the Arabic text right-to-left, using the Amiri font.

## Features

| Area | Behaviour |
|---|---|
| **Azkar** | Morning, evening and post-prayer (muaqqibat) lists in a tap-to-count reader. Counter progress is saved per day. |
| **Awrad, ahzab, adiya** | Section screens with readers for counter items and for plain-text items. |
| **Menu-driven content** | The side list, section screens, daily wird and quick access come from `menu.json`. A new section made of counter or text items needs no new APK. |
| **Tasbih** | Digital counter with 33, 66, 99 or free modes, laps and daily statistics (today's total, best day). |
| **Prayer times** | Calculated on the device with `adhanpy` for the chosen city, or the nearest city to the GPS location. Default is Gaza. Fuzzy Arabic and English city search over a bundled list of 42 cities. Gaza, Khan Younis and Rafah use the Gaza Awqaf minute offsets. |
| **Favorites** | Items are saved as references (`section/item`), so edits to the content show through. |
| **Quick access** | Pick up to 6 shortcuts for the home screen. |
| **Settings** | Prayer location (city or auto-detect), clear favourites, WhatsApp contact button when configured, about section. |
| **Content updates** | Each JSON file in `assets/content/v2/` is bundled and checked in the background at most once every 24 hours against a static bucket. A file is downloaded only when its `version` is higher and it passes validation. Failures are ignored and the bundled copy is used. |
| **Forced updates** | `v2/update.json` can offer an update or require one with a blocking screen that stays blocked offline. 1.x and 2.x apps read different files, so each group can be required independently. |
| **Safe storage** | Saves are atomic. A damaged data file is renamed `*.corrupt` and reset so the app still starts. |

## Screenshots

| Home and prayer times | Azkar menu | Morning azkar reader |
|---|---|---|
| ![home](docs/screenshots/home.png) | ![azkar-menu](docs/screenshots/azkar-menu.png) | ![azkar-sabah](docs/screenshots/azkar-sabah.png) |

| Tasbih | Wird reader | Favorites |
|---|---|---|
| ![tasbih](docs/screenshots/tasbih.png) | ![wird-reader](docs/screenshots/wird-reader.png) | ![favorites](docs/screenshots/favorites.png) |

| Settings | City picker | Update required |
|---|---|---|
| ![settings](docs/screenshots/settings.png) | ![city-picker](docs/screenshots/city-picker.png) | ![update-required](docs/screenshots/update-required.png) |

<details>
<summary>More screens</summary>

| Awrad | Wird text | Evening azkar reader |
|---|---|---|
| ![section-awrad](docs/screenshots/section-awrad.png) | ![wird-text](docs/screenshots/wird-text.png) | ![reader-masaa](docs/screenshots/reader-masaa.png) |

| Ahzab and wazaif | Hizb text | Adiya |
|---|---|---|
| ![section-ahzab](docs/screenshots/section-ahzab.png) | ![hizb-text](docs/screenshots/hizb-text.png) | ![section-adiya](docs/screenshots/section-adiya.png) |

| Dua text | Edit quick access |
|---|---|
| ![dua-text](docs/screenshots/dua-text.png) | ![quick-access-editor](docs/screenshots/quick-access-editor.png) |

</details>

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 (`.python-version`) |
| UI | Flet 0.86.0, flet-geolocator 0.86.0 |
| Prayer times | adhanpy 1.0.5+, tzdata 2026.3+ (Android has no OS zoneinfo) |
| HTTP | httpx 0.28+ |
| Content hosting | Static files on an S3-compatible object storage bucket (Hetzner, Helsinki) |
| Packaging | uv (`pyproject.toml`, `uv.lock`), `flet build apk` and `aab` |
| Tests | pytest |

## Architecture

```
main.py                     entry point; builds AppState and the router
assets/
├── content/v2/             bundled content: menu, azkar, awrad, ahzab, adiya, content, cities
└── fonts/ images/
src/
├── core/                   app identity (version, version code), theme tokens
├── data/                   city model and validation, quick-access definitions
├── domain/                 no UI code
│   ├── content.py, content_schema.py, content_sync.py   load, validate and sync content
│   ├── dhikr.py, daily_progress.py                      counter and per-day progress
│   ├── prayer.py, location.py, city_search.py           prayer times and location
│   ├── favorites.py, quick_access.py, tasbih_stats.py, theme.py   JSON repositories
│   └── _storage.py, legacy_cleanup.py                   atomic storage and 1.x cleanup
├── updater/                version check, forced update, update controller
└── presentation/
    ├── controls/           cards, dialogs, list items, navigation, location picker
    └── views/              splash, home, section, dhikr reader, text reader, tasbih,
                            favorites, quick access editor, settings, update required
tools/publish_content.py    checks and uploads content
scripts/                    whitelist build, APK verify and inspect
tests/                      pytest
docs/                       release and content rules, hosting, prayer location, checklist
```

Views are imported lazily, so a screen the user never opens costs nothing at startup.

## Getting started

Requirements: Python 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Motasem20007204978/azkar-ghommaryya.git
cd azkar-ghommaryya
uv sync                    # creates .venv
uv run python main.py      # run the app
```

Optional, only for regenerating icons and button images (needs system cairo, `pkg-config` and `libcairo2-dev`):

```bash
uv sync --group assets
```

### Configuration

There are no `.env` variables for the app. Settings live in code and in `pyproject.toml`:

| Setting | Where |
|---|---|
| Content bucket URL, prefix and sync interval | `CONTENT_BASE_URL`, `CONTENT_PREFIX`, `SYNC_INTERVAL_HOURS` in `src/domain/content_sync.py` |
| Version and version code | `src/core/app_info.py` and `pyproject.toml` (`[project].version`, `[tool.flet].build_number`). A test fails when they drift apart |
| Android package, architectures and permissions (internet, location) | `[tool.flet]` and `[tool.flet.android]` in `pyproject.toml` |

User data (favourites, quick access, location, theme, tasbih counts) is stored as JSON under `FLET_APP_STORAGE_DATA` when packaged, or `~/.azkar_app` while developing.

## Tests

```bash
uv run --with pytest python -m pytest tests
```

| Area | Test files |
|---|---|
| Content | `test_content_apply.py`, `test_content_menu.py`, `test_publish_content.py` |
| Updates | `test_forced_update.py`, `test_update_channel.py`, `test_version_sync.py` |
| Location | `test_cities.py` |
| Storage and migration | `test_storage.py`, `test_legacy_cleanup.py`, `test_favorites.py` |
| UI logic | `test_quick_access_editor.py`, `test_contact.py` |
| Hosting | `test_hetzner_links.py` (calls the live server, fails unless the files are published) |

## Build and release

```bash
make build-apk             # flet build apk (arm64-v8a and armeabi-v7a)
make build-aab             # Play Store bundle
make build-strict          # whitelist-only build, then verify and inspect the APK
```

`build-strict` copies only `main.py`, `pyproject.toml`, `src` and `assets` into a staging folder, then runs `scripts/apk_verify.py` and `scripts/apk_inspect.py` to reject leaked files and debug signatures.

Content is published with `tools/publish_content.py` (`--preview`, `--dry-run`, then upload), which refuses unsafe uploads. Read [docs/RELEASE_AND_CONTENT_RULES.md](docs/RELEASE_AND_CONTENT_RULES.md) before any publish or release, and use [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md). Signing keys and keystores are never committed.

## Documentation

| File | Topic |
|---|---|
| [docs/RELEASE_AND_CONTENT_RULES.md](docs/RELEASE_AND_CONTENT_RULES.md) | Rules that must not be broken, and how to publish |
| [docs/HETZNER_CONTENT_HOSTING.md](docs/HETZNER_CONTENT_HOSTING.md) | Bucket layout and file formats |
| [docs/PRAYER_LOCATION.md](docs/PRAYER_LOCATION.md) | How prayer times follow the location |
| [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) | Release steps |
| [docs/DEVELOPMENT_JOURNEY.md](docs/DEVELOPMENT_JOURNEY.md) | The Kivy to Flet migration story |

## License

[MIT](LICENSE). The Amiri font in `assets/fonts` is distributed under the SIL Open Font License.
