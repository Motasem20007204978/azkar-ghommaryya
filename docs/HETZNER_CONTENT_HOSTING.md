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

All files sit at the bucket root and must be publicly readable (HTTPS only,
since Android blocks cleartext HTTP).

| File | Used by | Local source |
|------|---------|--------------|
| `ahzab.json`, `azkar.json`, `adiya.json`, `awrad.json`, `muaqqibat.json`, `wird.json`, `content.json` | `domain/content_sync.py` (`CONTENT_URLS`) | `assets/content/<section>.json` |
| `update.json` | `updater/update_controller.py` (`UPDATE_CONFIG_URL`) | `update_config.json` |

### Content file format

```json
{ "version": 1, "data": { ... } }
```

The app downloads a section only if the remote `version` is **higher** than
its cached one. Checks run at most once every 24 h (`SYNC_INTERVAL_HOURS`) and
never block startup or raise on failure. **If you change content, you must
bump `version`, or no device will pick it up.**

### `update.json` format

```json
{
  "latest_version_code": 2,
  "latest_version_name": "1.0.1",
  "drive_url": "https://drive.google.com/file/d/<FILE_ID>/view?usp=sharing",
  "force_update": false,
  "release_notes": ""
}
```

`latest_version_code` is compared with the installed Android versionCode
(`[tool.flet]` in `pyproject.toml`). Users are prompted only when it is higher.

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

Run from the repo root (`D:\django-projects\azkar-app`).

**Upload / update all content files**
```bash
aws s3 cp assets/content/ s3://azkar-bucket/ --recursive --acl public-read --endpoint-url $EP
```

**Upload one section**
```bash
aws s3 cp assets/content/azkar.json s3://azkar-bucket/azkar.json --acl public-read --endpoint-url $EP
```

**Upload the update config** (note the rename to `update.json`)
```bash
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

1. Edit `src/data/*.py`, then regenerate the JSON:
   ```bash
   uv run python tools/export_content_json.py
   ```
2. Bump `"version"` in the changed `assets/content/<section>.json` (the export
   tool writes `1`, so raise it by hand or in the tool).
3. Upload (see above).
4. Verify (see below).

## Workflow: publish a new app release

1. Bump `[project].version` and the Android versionCode in `pyproject.toml`.
2. Build the APK, host it (currently a Google Drive link), and copy the link.
3. Edit `update_config.json`: set `latest_version_code` (higher than the
   installed one), `latest_version_name`, `drive_url`, `release_notes`.
4. Upload `update.json` (see above). Installed apps prompt within ~24 h.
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
curl -I $B/update.json                       # expect HTTP 200
curl -s $B/update.json | python -m json.tool # expect valid JSON
for f in ahzab azkar adiya awrad muaqqibat wird content; do
  printf "%s: " $f; curl -s -o /dev/null -w "%{http_code}\n" $B/$f.json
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
