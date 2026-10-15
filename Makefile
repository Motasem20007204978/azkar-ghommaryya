# Via uv: build machines may have no bare `python` on PATH. --no-project skips
# syncing the project env just to read one value.
VERSION := $(shell uv run --no-project python -c "import tomllib; print(tomllib.load(open('pyproject.toml','rb'))['project']['version'])")

.PHONY: build-apk build-apk-clean build-aab build-strict apk-inspect apk-verify

build-apk:
	uv run flet build apk --build-version $(VERSION) --no-rich-output

build-apk-clean:
	uv run flet build apk --build-version $(VERSION) --clear-cache --no-rich-output

build-aab:
	uv run flet build aab --build-version $(VERSION) --no-rich-output

# Release builds: package ONLY a whitelist of runtime files (see
# scripts/build_strict.py) instead of relying on [tool.flet.app].exclude,
# then verify + size-check the result.
build-strict:
	uv run python scripts/build_strict.py apk
	$(MAKE) apk-verify APK=$(wildcard build/apk/*.apk)
	$(MAKE) apk-inspect APK=$(wildcard build/apk/*.apk)

apk-inspect:
	uv run python scripts/apk_inspect.py $(APK)

apk-verify:
	uv run python scripts/apk_verify.py $(APK)
