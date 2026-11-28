"""Removes what 1.x left in the data folder that 2.x never reads: its
downloaded content and sync record. User data is not touched.
"""
from __future__ import annotations
import os
import shutil

from domain._storage import data_dir


def remove_1x_cache() -> None:
    """Safe to call on every launch; a failure just leaves the files."""
    root = data_dir()
    shutil.rmtree(os.path.join(root, "content_cache"), ignore_errors=True)
    try:
        os.remove(os.path.join(root, "content_sync_meta.json"))
    except OSError:
        pass
