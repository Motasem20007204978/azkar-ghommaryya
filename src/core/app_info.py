"""Static app identity — shown on the Settings 'about' section."""

APP_NAME = "أذكار الشاذلية"
APP_VERSION = "1.0.0"  # keep in sync with pyproject.toml's [project].version
# Mirrors Android's versionCode: a monotonically increasing int, bumped on
# every release, used by the updater (src/updater/) to break ties when two
# releases share the same APP_VERSION string. Keep in sync with
# pyproject.toml's [tool.flet.build_number].
APP_VERSION_CODE = 1
APP_TAGLINE = "أذكار وأوراد الطريقة الشاذلية العلية"
