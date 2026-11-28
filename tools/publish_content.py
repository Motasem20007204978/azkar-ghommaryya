"""Check and publish the content (and update) files to the S3 bucket.

    uv run python tools/publish_content.py --preview   # read it in the app first
    uv run python tools/publish_content.py --dry-run   # report only
    uv run python tools/publish_content.py             # publish content
    uv run python tools/publish_content.py --updates   # publish the update files
    uv run python tools/publish_content.py --updates --optional-first
                          # first days of a rollout: 1.x not forced yet

Only ever writes v2/* and, with --updates, the root update.json. The root
content files belong to installed 1.x apps and are never touched.

Uploading needs the AWS CLI configured with the bucket's keys; checking does
not (it reads the public URLs). See docs/RELEASE_AND_CONTENT_RULES.md.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import flet as ft  # noqa: E402
import httpx  # noqa: E402

from domain.content_schema import LAYOUTS, parser_for, whatsapp_number  # noqa: E402
from domain.content_sync import CONTENT_BASE_URL, CONTENT_PREFIX  # noqa: E402

SEED = ROOT / "assets" / "content" / "v2"
BUCKET = "azkar-bucket"
ENDPOINT = "https://hel1.your-objectstorage.com"
FIXED = ("content", "cities")
# update file on disk -> key in the bucket
UPDATE_FILES = {"update_config_v2.json": f"{CONTENT_PREFIX}/update.json",
                "update_config.json": "update.json"}


class PublishError(Exception):
    """Something must be fixed before anything is uploaded."""


# ── local files ─────────────────────────────────────────────────────────

def _read(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise PublishError(f"{path.name}: cannot read ({e})") from e


def section_names(menu: dict) -> list[str]:
    return [s["file"] for s in menu["data"]["sections"]]


def load_local(directory: Path = SEED) -> dict[str, dict]:
    menu = _read(directory / "menu.json")
    try:
        names = [*section_names(menu), *FIXED]
    except (KeyError, TypeError) as e:
        raise PublishError("menu.json: every section needs a 'file'") from e
    return {"menu": menu, **{n: _read(directory / f"{n}.json") for n in dict.fromkeys(names)}}


def _icon_problems(where: str, entry: dict) -> list[str]:
    return [f"{where}: unknown icon {entry[key]!r}"
            for key in ("icon", "item_icon")
            if entry.get(key) and getattr(ft.Icons, str(entry[key]), None) is None]


def check(files: dict[str, dict]) -> list[str]:
    """Problems with the local files. Stricter than the app, which silently
    skips a bad entry: here nothing may be skipped."""
    problems = []
    for name, envelope in files.items():
        version = envelope.get("version")
        if type(version) is not int or version < 1:
            problems.append(f"{name}.json: 'version' must be a whole number from 1")
            continue
        try:
            data = envelope["data"]
            parsed = parser_for(name)(data)
        except (KeyError, ValueError) as e:
            problems.append(f"{name}.json: the app would reject it ({e})")
            continue

        if name == "menu":
            entries = data["sections"]
            if len(parsed.sections) != len(entries):
                problems.append("menu.json: a section is invalid or duplicated and would be skipped")
            for entry in entries:
                problems += _icon_problems("menu.json", entry)
                if entry.get("layout", "cards") not in LAYOUTS:
                    problems.append(f"menu.json: unknown layout {entry.get('layout')!r}")
            ids = {s["id"]: {i.get("id") for i in files.get(s["file"], {}).get("data", [])}
                   for s in entries if "id" in s and "file" in s}
            for day, ref in (data.get("daily_wird") or {}).items():
                section, _, item = str(ref).partition("/")
                if day not in tuple("0123456") or item not in ids.get(section, ()):
                    problems.append(f"menu.json: daily_wird {day!r} -> {ref!r} matches no item")
        elif name == "content":
            if "contact" in data and not whatsapp_number(data):
                problems.append("content.json: contact.whatsapp must be 8-15 digits with the "
                                "country code, no '+' or spaces")
        else:
            if len(parsed) != len(data):
                problems.append(f"{name}.json: {len(data) - len(parsed)} entry(ies) are invalid, "
                                "of an unknown type or duplicated, and would be skipped")
            if name != "cities":
                for item in parsed:
                    problems += _icon_problems(f"{name}.json", item)
    return problems


# ── compare with what is live ───────────────────────────────────────────

def fetch_live(name: str) -> dict | None:
    """The published envelope, or None if it was never published."""
    url = f"{CONTENT_BASE_URL}/{CONTENT_PREFIX}/{name}.json"
    resp = httpx.get(url, timeout=20, headers={"Cache-Control": "no-cache"})
    if resp.status_code in (403, 404):  # this bucket answers 403 for a missing file
        return None
    if resp.status_code != 200:
        raise PublishError(f"{url} -> {resp.status_code}; cannot compare, try again")
    return resp.json()


def plan(local: dict[str, dict], live: dict[str, dict | None]) -> list[str]:
    """Names to upload, in upload order: section files first, menu last, so a
    phone never sees a menu naming a file that isn't there yet."""
    changed, problems = [], []
    for name, envelope in local.items():
        remote = live.get(name)
        if remote is None:
            changed.append(name)
        elif envelope["version"] < remote["version"]:
            problems.append(f"{name}.json: version {envelope['version']} is lower than the "
                            f"published {remote['version']}")
        elif envelope["data"] != remote["data"] and envelope["version"] == remote["version"]:
            problems.append(f"{name}.json: changed but 'version' is still {remote['version']}; "
                            "raise it or no phone will download it")
        elif envelope["version"] > remote["version"]:
            changed.append(name)
    if problems:
        raise PublishError("\n".join(problems))
    return sorted(changed, key=lambda n: (n == "menu", n in FIXED))


def removed_ids(local: dict, live: dict) -> list[str]:
    """Published sections and items that this publish would take away."""
    if not live.get("menu"):
        return []
    here = {s["id"]: {i["id"] for i in local[s["file"]]["data"]}
            for s in local["menu"]["data"]["sections"]}
    gone = []
    for section in live["menu"]["data"]["sections"]:
        published = live.get(section["file"])
        if section["id"] not in here:
            gone.append(f"section {section['id']}")
        elif published:
            gone += [f"{section['id']}/{i['id']}" for i in published["data"]
                     if i["id"] not in here[section["id"]]]
    return gone


def readable(data, path: str = "") -> list[str]:
    """One line per line of text, for proofreading a diff."""
    if isinstance(data, dict):
        return [x for k, v in data.items() for x in readable(v, f"{path}.{k}" if path else k)]
    if isinstance(data, list):
        return [x for n, v in enumerate(data)
                for x in readable(v, f"{path}[{v['id'] if isinstance(v, dict) and 'id' in v else n}]")]
    return [f"{path}: {line}" for line in str(data).split("\n")]


def changes_report(local: dict, live: dict, names: list[str]) -> str:
    out = []
    for name in names:
        old = (live.get(name) or {}).get("data")
        before = set(readable(old)) if old is not None else set()
        after = readable(local[name]["data"])
        out.append(f"=== {name}.json -> version {local[name]['version']}"
                   + (" (new file)" if old is None else ""))
        if old is not None:
            out += [f"- {line}" for line in readable(old) if line not in set(after)]
        out += [f"+ {line}" for line in after if line not in before]
    return "\n".join(out) + "\n"


# ── update files ────────────────────────────────────────────────────────

def check_updates(configs: dict[str, dict], version: str, code: int,
                  optional_first: bool = False, live_forced: bool = False) -> list[str]:
    """`live_forced`: the published 1.x update.json already forces the update."""
    problems = []
    for name, cfg in configs.items():
        if cfg.get("latest_version_name") != version or cfg.get("latest_version_code") != code:
            problems.append(f"{name}: must name version {version} ({code}), as pyproject.toml does")
        if not str(cfg.get("drive_url", "")).startswith("https://"):
            problems.append(f"{name}: 'drive_url' must be an https link")
        if cfg.get("help_url") and not str(cfg["help_url"]).startswith("https://"):
            problems.append(f"{name}: 'help_url' must be an https link")
        if type(cfg.get("force_update")) is not bool:
            problems.append(f"{name}: 'force_update' must be true or false")
    if configs["update_config.json"].get("force_update") is not True:
        if live_forced:
            problems.append("update_config.json: 1.x installs are already forced; keep "
                            "force_update: true")
        elif not optional_first:
            problems.append("update_config.json: 1.x installs must stay forced (force_update: "
                            "true), or pass --optional-first for the first days of a rollout")
    return problems


# ── upload ──────────────────────────────────────────────────────────────

def upload(source: Path, key: str) -> None:
    if not (key == "update.json" or key.startswith(f"{CONTENT_PREFIX}/")):
        raise PublishError(f"refusing to write {key}: root content files belong to 1.x")
    aws = shutil.which("aws")
    if not aws:
        raise PublishError("AWS CLI not found (needed to upload)")
    subprocess.run([aws, "s3", "cp", str(source), f"s3://{BUCKET}/{key}", "--acl", "public-read",
                    "--content-type", "application/json; charset=utf-8",
                    "--endpoint-url", ENDPOINT], check=True)


def _confirm(question: str) -> bool:
    return input(f"{question} Type yes to continue: ").strip().lower() == "yes"


def publish_content(dry_run: bool) -> int:
    local = load_local()
    problems = check(local)
    if problems:
        raise PublishError("\n".join(problems))
    live = {name: fetch_live(name) for name in local}
    if live["menu"]:  # sections published now but dropped locally
        for name in section_names(live["menu"]):
            live.setdefault(name, fetch_live(name))
    names = plan(local, live)
    if not names:
        print("Nothing to publish: the bucket already has these versions.")
        return 0

    report = ROOT / "build" / "publish_changes.txt"
    report.parent.mkdir(exist_ok=True)
    report.write_text(changes_report(local, live, names), encoding="utf-8")
    print("Will upload, in this order:", ", ".join(f"{CONTENT_PREFIX}/{n}.json" for n in names))
    print(f"Proofread the changed text in: {report}")
    gone = removed_ids(local, live)
    if gone:
        print("REMOVES (also disappears from favorites and quick access):", ", ".join(gone))
    if dry_run:
        print("Dry run: nothing uploaded.")
        return 0
    if not _confirm("Every phone receives this."):
        print("Cancelled.")
        return 1
    for name in names:
        upload(SEED / f"{name}.json", f"{CONTENT_PREFIX}/{name}.json")
    wrong = [n for n in names if fetch_live(n) != local[n]]
    if wrong:
        raise PublishError(f"uploaded but not readable as expected: {', '.join(wrong)}")
    print("Published and verified. Commit these files.")
    return 0


def publish_updates(dry_run: bool, optional_first: bool = False) -> int:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    configs = {name: _read(ROOT / name) for name in UPDATE_FILES}
    live = httpx.get(f"{CONTENT_BASE_URL}/update.json", timeout=20,
                     headers={"Cache-Control": "no-cache"})
    live.raise_for_status()
    problems = check_updates(configs, project["project"]["version"],
                             project["tool"]["flet"]["build_number"], optional_first,
                             live.json().get("force_update") is True)
    if problems:
        raise PublishError("\n".join(problems))
    local = load_local()
    if plan(local, {name: fetch_live(name) for name in local}):
        raise PublishError("publish the content first (run without --updates)")
    for link in {cfg["drive_url"] for cfg in configs.values()}:
        status = httpx.get(link, timeout=30, follow_redirects=True).status_code
        if status >= 400:
            raise PublishError(f"{link} -> {status}")
        print(f"{link} answers. This does NOT prove the new APK is there.")
    for name, key in UPDATE_FILES.items():
        print(f"{name} -> {key}: force_update={configs[name]['force_update']}")
    if dry_run:
        print("Dry run: nothing uploaded.")
        return 0
    if not _confirm("Have you downloaded the APK from that link and installed it over "
                    "the old version on a phone?"):
        print("Cancelled.")
        return 1
    for name, key in UPDATE_FILES.items():
        upload(ROOT / name, key)
    print("Update files published.")
    return 0


def preview() -> int:
    """Run the desktop app on a throwaway profile, showing the local files."""
    problems = check(load_local())
    if problems:
        raise PublishError("\n".join(problems))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        env = {**os.environ, "FLET_APP_STORAGE_DATA": profile}
        return subprocess.run([sys.executable, str(ROOT / "main.py")], env=env).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="open the app with the local files")
    mode.add_argument("--updates", action="store_true", help="publish the update files")
    parser.add_argument("--dry-run", action="store_true", help="check and report only")
    parser.add_argument("--optional-first", action="store_true",
                        help="with --updates: allow 1.x to be offered, not forced, at first")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.preview:
            return preview()
        if args.updates:
            return publish_updates(args.dry_run, args.optional_first)
        return publish_content(args.dry_run)
    except (PublishError, httpx.HTTPError, subprocess.CalledProcessError) as e:
        print(f"STOPPED:\n{e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
