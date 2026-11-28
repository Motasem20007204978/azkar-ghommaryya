"""2.0.0 removes the content cache 1.x left behind, and nothing else."""
import shutil

import main as app_main
from domain.legacy_cleanup import remove_1x_cache

USER_FILES = ("favorites.json", "quick_access.json", "daily_progress.json",
              "theme.json", "location.json", "tasbih_stats.json")


def _phone_upgraded_from_1x(root):
    (root / "content_cache").mkdir()
    (root / "content_cache" / "ahzab.json").write_text("{}", encoding="utf-8")
    (root / "content_sync_meta.json").write_text("{}", encoding="utf-8")
    for name in USER_FILES:
        (root / name).write_text("{}", encoding="utf-8")
    (root / "content_cache_v2").mkdir()
    (root / "content_sync_meta_v2.json").write_text("{}", encoding="utf-8")


def test_app_start_removes_only_the_old_cache(user_data):
    _phone_upgraded_from_1x(user_data)
    app_main.AppState()
    left = {p.name for p in user_data.iterdir()}
    assert "content_cache" not in left and "content_sync_meta.json" not in left
    assert {*USER_FILES, "content_cache_v2", "content_sync_meta_v2.json"} <= left


def test_nothing_to_remove_is_fine(user_data):
    remove_1x_cache()
    remove_1x_cache()


def test_a_failed_delete_does_not_stop_startup(user_data, monkeypatch):
    _phone_upgraded_from_1x(user_data)

    def _locked(path, *args, **kwargs):
        if not kwargs.get("ignore_errors"):
            raise PermissionError(path)

    monkeypatch.setattr(shutil, "rmtree", _locked)
    app_main.AppState()
