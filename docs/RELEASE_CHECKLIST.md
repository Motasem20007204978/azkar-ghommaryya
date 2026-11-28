# Release checklist

Work through this for **every** APK release, in order. Stop at the first box
that fails. Content-only changes don't need a release: see
[RELEASE_AND_CONTENT_RULES.md](RELEASE_AND_CONTENT_RULES.md), which also holds
the rules behind these steps.

Copy this list into the release notes or an issue and tick it there, so the
file stays blank for next time.

## 0. Before you start

- [ ] `zad-release.jks` and its passwords are backed up off this machine
- [ ] You have a phone with the **previous release** installed and some real
      data in it: favorites, quick access, a chosen city, tasbih counts
- [ ] If possible, a second phone that is old or low-end (32-bit, Android 7+)
- [ ] The download page can be updated, and you know how to put the previous
      APK back

## 1. Prepare the version

- [ ] Raise `[project].version` and `[tool.flet].build_number` in
      `pyproject.toml`
- [ ] Set the same values in `APP_VERSION` and `APP_VERSION_CODE`
      (`src/core/app_info.py`). The build number must be higher than every
      released one
- [ ] Update `tzdata` to its latest version (DST rules are built into the APK):
      `uv lock --upgrade-package tzdata`
- [ ] If bundled content changed, its `version` is raised and it is published,
      or will be in step 5
- [ ] Write the release notes in `docs/بيانات_النشر.md`

## 2. Automated checks

- [ ] `uv run --with pytest python -m pytest tests --deselect tests/test_hetzner_links.py`
      passes
- [ ] `uv run python tools/publish_content.py --preview`: open every side list
      section, one counter item and one text item, favorites, quick access
      editor and settings

## 3. Build

Set the signing variables in the shell you build from (never in a file in the
repo):

```bash
export FLET_ANDROID_SIGNING_KEY_STORE=/path/to/zad-release.jks
export FLET_ANDROID_SIGNING_KEY_STORE_PASSWORD=...
export FLET_ANDROID_SIGNING_KEY_ALIAS=...
export FLET_ANDROID_SIGNING_KEY_PASSWORD=...

make build-strict
```

This empties `build/apk`, builds, then runs `apk_verify.py` and
`apk_inspect.py` on `build/apk/azkar_shazliyya.apk`.

- [ ] `apk_verify.py` prints `OK` (no banned files, release-signed)
- [ ] Size is about what you expect (2.0.0: about 94 MB, not yet confirmed)
- [ ] Keep a copy of this APK, named with its version

## 4. Real tests on a phone

Use the APK you just built. Note the phone model and Android version.

### Upgrade over the previous release

Install **without uninstalling**.

- [ ] It installs. If Android refuses, **stop**: the key or build number is
      wrong, and users could not update either
- [ ] Settings shows the new version
- [ ] Favorites are still there and open
- [ ] Quick access shows the same choices
- [ ] The chosen city, theme and tasbih counts are unchanged

### Fresh install

- [ ] It starts from nothing, with no errors
- [ ] Fonts and right-to-left layout look right
- [ ] Prayer times match a trusted timetable for your city
- [ ] Automatic location asks permission and picks the right city; refusing
      permission leaves the app usable

### Everyday use

- [ ] Every side list section opens; counting works and the progress bar moves
- [ ] Close the app mid-count and reopen: today's progress is kept
- [ ] Add and remove a favorite from both readers
- [ ] Settings, "تواصل معنا": WhatsApp opens on the right number with the
      version in the message
- [ ] Change quick access and open each choice from Home
- [ ] The back button goes up one level, and closes the app from Home
- [ ] Switch to another app and back; Home shows the right next prayer

### Offline

- [ ] Airplane mode, then start the app: everything reads normally
- [ ] Turn the internet back on: no crash, no unexpected prompt

## 5. Publish

- [ ] Content, if changed: `uv run python tools/publish_content.py --dry-run`,
      proofread `build/publish_changes.txt`, then run it without `--dry-run`
- [ ] `uv run --with pytest python -m pytest tests/test_hetzner_links.py`
      (the update file tests fail until the first publish of those files)
- [ ] Upload the APK to the download page
- [ ] **On a phone, download it from that page** and install it over the
      previous release
- [ ] Update the website notice and screenshots

## 6. Test the update screens (before announcing)

`v2/update.json` is read by every installed 2.x app. A test file there is
**seen by real users** once any have 2.x. Before the first 2.0.0 release nobody
does, so do the full test then.

Make `test_update.json` (a copy of `update_config_v2.json` with
`latest_version_name` set to a higher one such as `"9.0.0"`; it is git-ignored)
and upload it temporarily:

```bash
aws s3 cp test_update.json s3://azkar-bucket/v2/update.json --acl public-read \
  --endpoint-url https://hel1.your-objectstorage.com
```

With `force_update: false`:

- [ ] The offer appears once per launch; "لاحقاً" closes it
- [ ] "تحديث" opens the download page

With `force_update: true`:

- [ ] The blocking screen appears; there is no way into the app
- [ ] The back button only closes it; reopening shows it again
- [ ] Airplane mode, restart: still blocked, install steps shown, retry says it
      cannot connect
- [ ] Internet on, press retry: the "تحديث" button appears
- [ ] Set `force_update: false`, upload, reopen: the app is usable again

- [ ] **Upload the real `update_config_v2.json` back** and confirm with
      `curl https://azkar-bucket.hel1.your-objectstorage.com/v2/update.json`

After users have 2.x, skip this section unless the update code itself changed.

### First 2.0.0 release only: the old 1.0.1 dialog

This uses the root `update.json`, which **every 1.x user** reads. Do it at a
quiet hour, for a few minutes, and restore the file immediately.

- [ ] With `force_update: true` on a 1.0.1 phone: record whether the back
      button, tapping outside, or waiting closes the dialog
- [ ] Root `update.json` restored

## 7. Announce: offer first, require later

- [ ] Both update files: new version, new link, `force_update: false`
- [ ] `uv run python tools/publish_content.py --updates --optional-first --dry-run`,
      then without `--dry-run`. (Drop `--optional-first` once the 1.x file is
      already forced; it stays `true`)
- [ ] On a phone with the previous release: the offer appears, and updating
      from it works end to end
- [ ] Wait a few days. Real users have installed it with no complaints
- [ ] Only if the release must be required: set `force_update: true` and run
      `uv run python tools/publish_content.py --updates`

## 8. If something goes wrong

| Problem | Do this |
| --- | --- |
| Bad APK on the page | Put the previous APK back, set `force_update: false`, publish the update files |
| Users stuck on the blocking screen | `force_update: false` in `v2/update.json`; they are released when their app next reaches the server |
| Broken link | Correct `drive_url` and publish again |
| Bad content | Restore the text from git, raise its `version` above the published one, publish |
| Overwritten update file | Restore it from bucket versioning (see the rules document) |

Android does not install an older build over a newer one, so a bad release is
fixed by releasing a higher one, not by going back.

## 9. After release

- [ ] Commit, tag the release (`git tag v2.0.0`), push branch and tag
- [ ] Record below what was tested

## Test record

| Version | Date | Phone / Android | Upgrade | Fresh | Offline | Update screens | Notes |
| ------- | ---- | --------------- | ------- | ----- | ------- | -------------- | ----- |
|         |      |                 |         |       |         |                |       |
