"""Live checks that every URL the app fetches from the Hetzner bucket is
reachable and shaped the way the app parses it.

Network tests: skipped automatically when the bucket host can't be reached
at all (offline), and FAIL when it's reachable but a file is missing/private.

Run from the repo root:
    uv run --with pytest python -m pytest tests/test_hetzner_links.py -v
"""
import socket
import sys
from pathlib import Path
from urllib.parse import urlparse

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from domain.content import load_file  # noqa: E402
from domain.content_schema import parser_for  # noqa: E402
from domain.content_sync import CONTENT_BASE_URL, content_url  # noqa: E402
from updater.update_controller import UPDATE_CONFIG_URL  # noqa: E402

TIMEOUT = 10.0
# 2.x and 1.x installs each read their own update file.
UPDATE_URLS = [UPDATE_CONFIG_URL, f"{CONTENT_BASE_URL}/update.json"]
UPDATE_KEYS = {"latest_version_code", "latest_version_name", "force_update"}


def _host_reachable() -> bool:
    try:
        socket.create_connection((urlparse(CONTENT_BASE_URL).hostname, 443), timeout=5).close()
        return True
    except OSError:
        return False


pytestmark = pytest.mark.skipif(not _host_reachable(), reason="Hetzner host unreachable (offline?)")


@pytest.fixture(scope="module")
def client():
    with httpx.Client(timeout=TIMEOUT, follow_redirects=True) as c:
        yield c


def test_base_url_is_https():
    # Android blocks cleartext HTTP.
    assert CONTENT_BASE_URL.startswith("https://")


# The files the bundled menu names, plus the menu and the two fixed files.
NAMES = ["menu", "content", "cities", *(s.file for s in load_file("menu")[1].sections)]


@pytest.mark.parametrize("name", NAMES)
def test_content_file_is_public_and_valid(client, name):
    url = content_url(name)
    resp = client.get(url)
    assert resp.status_code == 200, f"{url} -> {resp.status_code} (403 = not public/uploaded)"

    envelope = resp.json()  # same envelope content_sync._sync_section parses
    assert isinstance(int(envelope["version"]), int)
    parser_for(name)(envelope["data"])  # raises if the app would reject it


@pytest.mark.parametrize("url", UPDATE_URLS)
def test_update_json_is_public_and_valid(client, url):
    resp = client.get(url)
    assert resp.status_code == 200, f"{url} -> {resp.status_code}"

    cfg = resp.json()
    missing = UPDATE_KEYS - cfg.keys()
    assert not missing, f"update.json missing keys: {missing}"
    assert int(cfg["latest_version_code"]) >= 1


@pytest.mark.parametrize("config_url", UPDATE_URLS)
def test_update_download_link_responds(client, config_url):
    resp = client.get(config_url)
    assert resp.status_code == 200, f"{config_url} -> {resp.status_code}; can't read the download link"
    cfg = resp.json()
    url = cfg.get("drive_url") or cfg.get("download_url")
    if not url:
        pytest.skip("update.json has no download link")
    assert "<FILE_ID>" not in url, f"update.json still has the placeholder link: {url}"
    # HEAD can be rejected by some hosts; fall back to a 1-byte ranged GET.
    resp = client.head(url)
    if resp.status_code >= 400:
        resp = client.get(url, headers={"Range": "bytes=0-0"})
    assert resp.status_code < 400, f"{url} -> {resp.status_code}"
