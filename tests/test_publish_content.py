"""The publish script's safety rules."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import publish_content as publish  # noqa: E402

LOCAL = publish.load_local()


def _edit(name):
    files = copy.deepcopy(LOCAL)
    return files, files[name]["data"]


def test_the_repo_content_passes():
    assert publish.check(LOCAL) == []


def _duplicate(items):
    items.append(items[0])


@pytest.mark.parametrize("name,damage", [
    ("ahzab", lambda d: d[0].pop("body")),
    ("ahzab", lambda d: d[0].update(type="video")),
    ("ahzab", _duplicate),
    ("azkar", lambda d: d[0]["items"][0].update(count=0)),
    ("azkar", lambda d: d[0].update(icon="NO_SUCH_ICON")),
    ("menu", lambda d: d["sections"][0].pop("title")),
    ("menu", lambda d: d["sections"][0].update(layout="grid")),
    ("menu", lambda d: d["daily_wird"].update({"1": "awrad/gone"})),
])
def test_anything_the_app_would_skip_blocks_publishing(name, damage):
    files, data = _edit(name)
    damage(data)
    assert publish.check(files)


def test_a_change_without_a_new_version_is_refused():
    files, data = _edit("ahzab")
    data[0]["title"] = "x"
    with pytest.raises(publish.PublishError, match="raise it"):
        publish.plan(files, LOCAL)


def test_an_older_version_is_refused():
    live = copy.deepcopy(LOCAL)
    live["ahzab"]["version"] = 9
    with pytest.raises(publish.PublishError, match="lower"):
        publish.plan(LOCAL, live)


def test_unchanged_files_are_not_uploaded():
    assert publish.plan(LOCAL, LOCAL) == []


def test_menu_is_uploaded_last():
    names = publish.plan(LOCAL, {})
    assert names[-1] == "menu" and set(names) == set(LOCAL)


def test_removals_are_reported():
    files, data = _edit("ahzab")
    gone = data.pop(0)["id"]
    assert publish.removed_ids(files, LOCAL) == [f"ahzab/{gone}"]


@pytest.mark.parametrize("key", ["ahzab.json", "content.json", "v2-test/x.json"])
def test_never_writes_outside_v2_and_update_json(key):
    with pytest.raises(publish.PublishError, match="refusing"):
        publish.upload(Path("x"), key)


def test_1x_update_file_must_stay_forced():
    cfg = {"latest_version_name": "2.0.0", "latest_version_code": 2004,
           "drive_url": "https://example.com", "force_update": False}
    problems = publish.check_updates(
        {"update_config_v2.json": cfg, "update_config.json": cfg}, "2.0.0", 2004)
    assert len(problems) == 1 and "stay forced" in problems[0]


def _configs(legacy_forced, **extra):
    cfg = {"latest_version_name": "2.0.0", "latest_version_code": 2004,
           "drive_url": "https://example.com", "force_update": False, **extra}
    return {"update_config_v2.json": cfg,
            "update_config.json": {**cfg, "force_update": legacy_forced}}


def test_a_first_rollout_may_leave_1x_optional():
    assert publish.check_updates(_configs(False), "2.0.0", 2004, optional_first=True) == []


def test_1x_cannot_go_back_to_optional_once_forced():
    problems = publish.check_updates(_configs(False), "2.0.0", 2004,
                                     optional_first=True, live_forced=True)
    assert problems and "already forced" in problems[0]


def test_help_link_must_be_https():
    assert publish.check_updates(_configs(True, help_url="tel:1"), "2.0.0", 2004)
