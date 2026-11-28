# Hetzner Content Hosting

The app pulls remote content and update info from a public Hetzner Object
Storage bucket (S3-compatible). No server code runs there: it is static files.

| Item | Value |
|------|-------|
| Bucket | `azkar-bucket` |
| Location | `hel1` (Helsinki) |
| S3 endpoint | `https://hel1.your-objectstorage.com` |
| Public base URL | `https://azkar-bucket.hel1.your-objectstorage.com` |
| Defined in code | `CONTENT_BASE_URL` in `src/domain/content_sync.py` |

## What lives in the bucket

All files must be publicly readable (HTTPS only, since Android blocks
cleartext HTTP).

| Bucket path | Used by | Local source |
|------|---------|--------------|
| `v2/menu.json`, `v2/<section>.json`, `v2/content.json`, `v2/cities.json` | app 2.0.0+ (`domain/content_sync.py`) | `assets/content/v2/` |
| `v2/update.json` | app 2.0.0+ (`updater/update_controller.py`, `UPDATE_CONFIG_URL`) | `update_config_v2.json` |
| `update.json` | installed 1.x apps only | `update_config.json` |
| `ahzab.json`, `azkar.json`, ... at the bucket **root** | installed 1.x apps only | not in the repo any more |

**Never upload the new format over the root files.** 1.x apps would download it
and could fail on every launch. Leave them as they are.

### Content file format

```json
{ "version": 1, "data": ... }
```

The app downloads a file only if the remote `version` is **higher** than the
copy it has. Checks run at most once every 24 h (`SYNC_INTERVAL_HOURS`) and
never block startup. **If you change a file, you must bump its `version`, or no
device will pick it up.** A file that fails validation is ignored.

### `menu.json`: the side list

```json
{
  "schema": 1,
  "sections": [
    {
      "id": "ahzab",
      "file": "ahzab",
      "title": "...",       "menu_title": "...",
      "icon": "BOOKMARKS_OUTLINED",
      "layout": "numbered",
      "header": "...",
      "quick_access": true
    }
  ],
  "daily_wird": { "0": "awrad/wird_wazifa_shadhiliyya" }
}
```

| Key | Meaning |
|-----|---------|
| `id`, `file` | lowercase letters, digits, `_`. Never change an `id`: favorites and quick access are saved with it. `file` cannot be `menu`, `content` or `cities` |
| `title` / `menu_title` | screen header / side list label |
| `icon`, `item_icon` | Flutter Material icon name in capitals, e.g. `STAR_OUTLINED`; an unknown name shows a default |
| `layout` | `cards` or `numbered` |
| `header`, `ornament` | optional line above the list; ornament above each text |
| `quick_access` | whether the section's items can be pinned on Home |
| `fav_title` | optional heading in Favorites (default `menu_title`) |
| `daily_wird` | `"section/item"` per weekday, Sunday = `0`; a missing entry hides the card |

Section order in the file is the order in the side list.

### Section files

`data` is a list of items. Two types exist:

```json
{ "id": "x", "type": "counter", "title": "...", "short_title": "...",
  "icon": "...", "daily": true, "items": [ { "text": "...", "count": 3 } ] }

{ "id": "y", "type": "text", "title": "...", "body": "...",
  "note": "...", "poem_title": "...", "poem": [ ["...", "..."] ] }
```

`short_title` is the quick access label, `daily` keeps counting progress for the
day, and a blank line in `body` starts a new paragraph.

### Removing or renaming content

Favorites and quick access store only `section/item` ids. Deleting a section or
an item hides it there too (it returns if you restore the same id), and editing
its text or title shows through. Changing an `id` is the same as deleting it,
for item ids as well as section ids.

### Add a section (no new APK)

1. Create `assets/content/v2/<file>.json` with `"version": 1`.
2. Add the section to `menu.json` and raise the menu's `version`.
3. Upload the section file **first**, then `menu.json`.

A new section needs no APK as long as it uses `counter` or `text` items. A new
kind of screen does.

### `update.json` format

```json
{
  "latest_version_code": 2004,
  "latest_version_name": "2.0.0",
  "drive_url": "https://drive.google.com/file/d/<FILE_ID>/view?usp=sharing",
  "force_update": false,
  "release_notes": ""
}
```

`latest_version_code` is compared with the installed Android versionCode
(`[tool.flet]` in `pyproject.toml`). Users are prompted only when it is higher.

`"force_update": true` makes the update required:

- **2.0.0 and later** show a blocking screen instead of the app, remember it
  (so it holds offline; the link is not saved, so correcting it in the file
  reaches blocked users), and unblock after the update is installed or the flag
  is set back to `false`.
- **1.x** can only show their old dialog without a "later" button, once per
  launch. Most 1.0.0 builds check an old address that no longer
  answers, so they never see a dialog.

## One-time setup

1. Install the AWS CLI and configure it with the Hetzner Object Storage keys
   (Hetzner Console, Object Storage, Access keys):
   ```bash
   aws configure
   # region: hel1   (any value works; Hetzner ignores it)
   ```
2. Every command below passes `--endpoint-url`. Set a shell variable to
   shorten them:
   ```bash
   EP=https://hel1.your-objectstorage.com
   ```

## Upload commands

Use `tools/publish_content.py` (see
[RELEASE_AND_CONTENT_RULES.md](RELEASE_AND_CONTENT_RULES.md)): it validates
before uploading and keeps the order right. The raw commands below skip those
checks.

Run from the repo root (`D:\django-projects\azkar-app`).

**Upload / update all content files**
```bash
aws s3 cp assets/content/v2/ s3://azkar-bucket/v2/ --recursive --acl public-read --endpoint-url $EP
```

**Upload one file**
```bash
aws s3 cp assets/content/v2/azkar.json s3://azkar-bucket/v2/azkar.json --acl public-read --endpoint-url $EP
```

**Upload the update configs** (note the renames)
```bash
aws s3 cp update_config_v2.json s3://azkar-bucket/v2/update.json --acl public-read --endpoint-url $EP
aws s3 cp update_config.json s3://azkar-bucket/update.json --acl public-read --endpoint-url $EP
```

**List what is in the bucket**
```bash
aws s3 ls s3://azkar-bucket/ --endpoint-url $EP
```

**Delete a file**
```bash
aws s3 rm s3://azkar-bucket/old.json --endpoint-url $EP
```

`--acl public-read` is required on every upload. Without it the object is
private and returns 403.

## Workflow: publish a content change

1. Edit the file in `assets/content/v2/` and raise its `"version"`.
2. `uv run python tools/publish_content.py --preview`
3. `uv run python tools/publish_content.py`
4. Commit the files.

## Workflow: publish a new app release

1. Bump `[project].version` and the Android versionCode in `pyproject.toml`.
2. Build the APK, host it on the download page, and copy the link.
3. Edit **both** `update_config_v2.json` and `update_config.json`: set
   `latest_version_code` (higher than the installed one), `latest_version_name`,
   `drive_url`, `release_notes`.
   - `update_config_v2.json` (2.x users): `force_update` is `true` only if this
     release is required.
   - `update_config.json` (1.x users): once `true`, keep `force_update: true`,
     and keep its link pointing at a working APK. Offer first, require later:
     see [RELEASE_AND_CONTENT_RULES.md](RELEASE_AND_CONTENT_RULES.md).
   - Optional `help_url` in either file: contact page on the blocking screen.
4. Upload both (see above). Apps check each time they are opened.
5. Verify.

## Verify

**Automated.** Checks every content file and `update.json`: HTTP 200, valid
JSON envelope, required keys, and that the APK link is not the placeholder.
```bash
uv run --with pytest python -m pytest tests/test_hetzner_links.py -v
```

**By hand**
```bash
B=https://azkar-bucket.hel1.your-objectstorage.com
curl -s $B/v2/update.json | python -m json.tool # 2.x: expect valid JSON
curl -s $B/update.json | python -m json.tool    # 1.x: expect valid JSON
for f in menu azkar awrad adiya ahzab content cities; do
  printf "%s: " $f; curl -s -o /dev/null -w "%{http_code}\n" $B/v2/$f.json
done
```

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `403 Forbidden` on a file | Uploaded without `--acl public-read`, or not uploaded | Re-upload with the flag, or set the object public in the Hetzner console |
| `404 Not Found` | Wrong filename (e.g. `update_config.json` instead of `update.json`) | Upload under the exact names in the table above |
| App never gets new content | `version` not bumped, or within the 24 h throttle | Bump `version`; clear app data to force a re-check |
| No update prompt | `latest_version_code` not higher than the installed versionCode | Raise it in `update.json` |
| Test fails on `<FILE_ID>` | Placeholder APK link still in `update.json` | Put the real link in `update_config.json` and re-upload |
| `Could not connect to the endpoint` | Wrong `--endpoint-url` or region | Use `https://hel1.your-objectstorage.com` |
