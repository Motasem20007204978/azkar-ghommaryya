# Rules, critical changes and control

Read this before publishing content or a release. Bucket details and file
formats are in [HETZNER_CONTENT_HOSTING.md](HETZNER_CONTENT_HOSTING.md).

## Rules that must not be broken

| # | Rule | What happens otherwise |
|---|------|------------------------|
| 1 | Never upload to the content files at the bucket root (`ahzab.json`, `azkar.json`, ...) | 1.x apps download the new format and can fail on every launch |
| 2 | Raise `version` in every content file you change | No phone downloads the change |
| 3 | Never change a section or item `id` | The user's favorites and quick access for it disappear |
| 4 | Upload section files before `menu.json` | A new section stays hidden until the next check |
| 5 | After you force 1.x users to update, never set `force_update` back to `false` in `update.json` | Users still on 1.x can skip the update again |
| 6 | Upload the update files last, after the APK is installed from its link on a real phone | Users are blocked with nothing they can install |
| 7 | Always sign with `zad-release.jks`; keep a copy of it and its password off this machine | No installed app can ever be updated again |
| 8 | Keep `[project].version` and `build_number` equal to `APP_VERSION` and `APP_VERSION_CODE`, and always raise the number | Android refuses the install, or no update is offered |
| 9 | Never commit keys, keystores or APKs | Anyone can publish an app as yours |

The publish script enforces 1, 2, 4 and 5. The others are yours.

## Critical changes in 2.0.0

| Change | Effect |
|--------|--------|
| Side list, section screens, daily wird and quick access come from `v2/menu.json` | A section made of `counter` or `text` items needs no new APK |
| Content moved to `assets/content/v2/`, one file per section | Root bucket files are frozen for 1.x |
| Favorites are references (`section/item`), not copies | Removed content disappears from favorites; edits show through. 1.x favorites are converted on first launch |
| Quick access ids are `section/item` | 1.x choices are converted. Today's counter progress resets once |
| 2.x reads `v2/update.json`; 1.x reads root `update.json` | Each group can be required independently |
| A required update replaces the whole app with a blocking screen | Stays blocked offline. Only the required version is saved, never the link |
| New content is applied on the way into Home | Reading and counting are not interrupted |
| Damaged data files are renamed `*.corrupt` and reset; saves are atomic | A bad file cannot stop the app from starting |
| 1.x downloaded content and its sync record are deleted on launch | User data (favorites, quick access, location, theme, tasbih counts) is kept |
| APK without x86_64 | Smaller download; x86 devices and some emulators cannot install it |

## Controlling content

Edit only in `assets/content/v2/`. Then:

```bash
uv run python tools/publish_content.py --preview   # desktop app with your local files
uv run python tools/publish_content.py --dry-run   # checks + list of changes
uv run python tools/publish_content.py             # asks, uploads, verifies
git add assets/content/v2 && git commit            # git is your history
```

The script refuses to upload when a file would be rejected or partly skipped by
the app, a changed file has the same version, or a version is lower than the
published one. It writes the changed text to `build/publish_changes.txt`:
**have someone proofread it**, because no check can catch a wrong word. It also
lists anything you are removing.

| Task | How |
|------|-----|
| Change or remove the contact number | Edit `contact.whatsapp` in `content.json` (digits with country code; delete `contact` to hide the button), raise its `version`, publish |
| Edit text | Change the file, raise its `version`, publish |
| Add a section | New `<file>.json` with `version: 1`, add it to `menu.json`, raise the menu's version, publish |
| Add an item | Add it with a new `id`, raise the file's version |
| Reorder sections | Reorder them in `menu.json`, raise its version |
| Remove a section or item | Delete it, raise the version. The script lists it under REMOVES |
| Undo a mistake | Restore the old text from git and publish it with a **higher** version |

The menu needs at least one section. A new *kind* of screen needs a new APK.

## Controlling releases

Follow [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) for every release; it has
the full steps and the tests to run on a phone. In short:

1. Raise the version (rule 8).
2. Build with `scripts/build_strict.py` and verify (checklist, step 3).
3. Install the APK over the previous version on a phone. Check favorites, quick
   access and prayer location.
4. Host the APK on the download page and install it again from that link.
5. Publish content, if changed.
6. Edit `update_config_v2.json` and `update_config.json` (both are git-ignored
   and exist only on your machine) and publish them as below.

### Offer first, require later

A required update with a broken or uninstallable APK locks users out, so offer
it first.

```bash
# Step 1: force_update false in both files
uv run python tools/publish_content.py --updates --optional-first
# Step 2, a few days later, after real users have installed it:
#         set force_update true in update_config.json, then
uv run python tools/publish_content.py --updates
```

For 2.0.0 only `update_config.json` becomes `true`: no phone is older than
2.0.0 on the 2.x file.

### Optional releases (the normal case after 2.0.0)

In both files raise the version and link. Keep `force_update: false` in
`update_config_v2.json` and `true` in `update_config.json`. 2.x users are
offered the update on each launch and can choose "later". Content changes need
no release at all.

### Requiring an update

| Goal | Setting |
|------|---------|
| Offer an update to 2.x users | `update_config_v2.json`: new version, `force_update: false` |
| Require it | `update_config_v2.json`: `force_update: true` |
| Release blocked 2.x users | `update_config_v2.json`: `force_update: false`; takes effect when their app next reaches the server |
| Fix a broken download link | Correct `drive_url` and publish; blocked users get it on their next launch |
| 1.x users | `update_config.json` stays forced and always points at a working APK |
| Help users who are stuck | Set `help_url` (an https page) in the update files; the blocking screen shows "تواصل معنا". A `https://wa.me/<number>` link works; keep it in step with `content.json` |

Limits:

- The check runs once per launch. Someone who has never reached the server
  since the announcement is not blocked.
- A blocked user cannot read anything until they update.
- 1.x apps show only their own old dialog. Most 1.0.0 builds check an address
  that no longer answers, and 1.0.0 must be deleted before installing a newer
  version, which only the download page can tell them.

## Keys and recovery

- The bucket keys can change any text, block every user, or repoint the update
  button. Keep them in `aws configure` on your machine only. If they may have
  leaked, replace them in the Hetzner console.
- **Bucket versioning is enabled** (2026-11-28), so an overwritten or deleted
  file can be restored. Uploads made before that date have no history beyond the
  copy that was live then (its version id is `null`).
  ```bash
  EP=https://hel1.your-objectstorage.com
  # list the stored copies of a file
  aws s3api list-object-versions --bucket azkar-bucket --prefix update.json --endpoint-url $EP
  # download one of them, check it, then upload it again
  aws s3api get-object --bucket azkar-bucket --key update.json --version-id <ID> restored.json --endpoint-url $EP
  aws s3 cp restored.json s3://azkar-bucket/update.json --acl public-read --endpoint-url $EP
  ```
  A restored **content** file must still get a higher `version` before you upload
  it, or phones that took the newer one will keep it (see "Undo a mistake").
  Never restore over a root content file.

## Open before releasing 2.0.0

- [ ] Keystore and password backed up
- [ ] APK built, verified and its size checked (see the checklist)
- [ ] Installs over 1.0.1 on a phone (confirms the signing key)
- [ ] On a 1.0.1 phone: can the back button dismiss the forced dialog?
- [ ] Content published (`v2/`)
- [ ] APK hosted and installed from the link
- [ ] Update files published
- [ ] Branch `release-2.0.0` pushed and merged
- [ ] Download page screenshots retaken (`docs/screenshots/` predates 2.0.0)
