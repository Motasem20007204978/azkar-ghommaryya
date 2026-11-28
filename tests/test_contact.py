"""Settings offers a WhatsApp chat with the developer. The number comes from
content.json, so it can be changed or removed without a new app.
"""
import asyncio
import copy
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse

import flet as ft
import pytest

import main as app_main
from core.app_info import APP_VERSION
from domain.content import SEED_DIR, ContentRepository, cache_dir
from presentation.views import settings

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import publish_content as publish  # noqa: E402

LABEL = "راسل المطوّر عبر واتساب"


def _publish_contact(contact):
    with open(f"{SEED_DIR}/content.json", encoding="utf-8") as f:
        data = json.load(f)["data"]
    data["contact"] = contact
    with open(f"{cache_dir()}/content.json", "w", encoding="utf-8") as f:
        json.dump({"version": 50, "data": data}, f)


def _find_row(control):
    if isinstance(control, ft.Container) and control.on_click:
        row = control.content
        if any(getattr(c, "value", None) == LABEL for c in getattr(row, "controls", [])):
            return control
    for child in [*(getattr(control, "controls", None) or []), getattr(control, "content", None)]:
        if isinstance(child, ft.Control):
            found = _find_row(child)
            if found:
                return found


def _contact_row():
    view = settings.build(SimpleNamespace(run_task=lambda *a: None), app_main.AppState())
    return next((r for r in map(_find_row, view.controls) if r), None)


def test_bundled_content_has_a_number(user_data):
    assert ContentRepository().whatsapp.isdigit()


def test_button_opens_whatsapp_with_the_version_in_the_message(user_data, monkeypatch):
    _publish_contact({"whatsapp": "15550001111"})
    opened = []

    class _Launcher:
        async def launch_url(self, url):
            opened.append(url)

    monkeypatch.setattr(ft, "UrlLauncher", _Launcher)
    asyncio.run(_contact_row().on_click(None))
    url = urlparse(opened[0])
    assert (url.scheme, url.netloc, url.path) == ("https", "wa.me", "/15550001111")
    assert APP_VERSION in parse_qs(url.query)["text"][0]


@pytest.mark.parametrize("contact", [
    {}, None, "x", {"whatsapp": ""}, {"whatsapp": "+1 555"}, {"whatsapp": "123/../x"}])
def test_no_button_without_a_usable_number(user_data, contact):
    _publish_contact(contact)
    assert _contact_row() is None
    assert ContentRepository().hikam  # the rest of the file still loads


def test_publishing_refuses_a_malformed_number():
    files = copy.deepcopy(publish.load_local())
    files["content"]["data"]["contact"] = {"whatsapp": "+972 59"}
    assert any("whatsapp" in p for p in publish.check(files))
