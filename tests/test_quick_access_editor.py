"""The quick-access editor's save button must float over the grid, not sit at
the end of the scrolled content where it is only reachable by scrolling.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import flet as ft  # noqa: E402

from domain.content import ContentRepository  # noqa: E402
from presentation.views import quick_access_editor  # noqa: E402


def _walk(control, ancestors=()):
    yield control, ancestors
    children = list(getattr(control, "controls", None) or [])
    content = getattr(control, "content", None)
    if isinstance(content, ft.Control):
        children.append(content)
    for child in children:
        yield from _walk(child, (*ancestors, control))


def _build():
    app = SimpleNamespace(content=ContentRepository(), quick_access=SimpleNamespace(get_ids=lambda: []))
    return quick_access_editor.build(SimpleNamespace(), app)


def _save_button_ancestors(view):
    for control in view.controls:
        for node, ancestors in _walk(control):
            if isinstance(node, ft.FloatingActionButton):
                return ancestors
    raise AssertionError("save button not found")


def test_save_button_is_not_inside_the_scrolled_content():
    ancestors = _save_button_ancestors(_build())
    assert not [a for a in ancestors if getattr(a, "scroll", None)]


def test_save_button_floats_at_the_bottom_of_a_stack():
    ancestors = _save_button_ancestors(_build())
    stack_at = next(i for i, a in enumerate(ancestors) if isinstance(a, ft.Stack))
    assert ancestors[stack_at + 1].bottom is not None


def test_save_button_is_an_icon_only_check_in_the_bottom_left_corner():
    view = _build()
    nodes = [n for c in view.controls for n, _ in _walk(c)]
    button = next(n for n in nodes if isinstance(n, ft.FloatingActionButton))
    assert button.icon == ft.Icons.CHECK_ROUNDED
    assert not button.content
    assert button.tooltip == "حفظ"  # the word stays as the accessible name
    wrapper = _save_button_ancestors(view)[-1]
    assert wrapper.left is not None and wrapper.right is None
