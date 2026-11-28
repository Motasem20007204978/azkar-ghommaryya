"""2.0.0+ reads its own update file, so forcing 1.x users (root update.json)
and requiring or not requiring a 2.x release are independent.
"""
from domain.content_schema import parse_menu
from domain.content_sync import CONTENT_BASE_URL
from updater.update_controller import UPDATE_CONFIG_URL


def test_update_file_is_separate_from_the_1x_one():
    assert UPDATE_CONFIG_URL == f"{CONTENT_BASE_URL}/v2/update.json"


def test_a_section_cannot_take_the_update_file_name():
    section = {"title": "t", "menu_title": "t", "icon": ""}
    menu = parse_menu({"schema": 1, "sections": [
        {**section, "id": "a", "file": "update"}, {**section, "id": "b", "file": "b"}]})
    assert [s.id for s in menu.sections] == ["b"]
