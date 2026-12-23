# this_file: tests/test_fly_window_keys.py
"""Keys and life of the script windows: Escape, Return, a second run, a late font."""

import sys
from types import SimpleNamespace as NS

import pytest

GRID = "Proof/Glyph Grid.py"
LIVE = "Reports/Live Glyph Info.py"
NAVIGATOR = "Masters/Selection Layer Navigator.py"
TOOLS = (GRID, LIVE, NAVIGATOR, "Cleanup/Start From Scratch.py")


def press(widget, name: str) -> None:
    """A real key press, as from the keyboard."""
    from PySide6 import QtCore, QtTest

    QtTest.QTest.keyClick(widget, getattr(QtCore.Qt, "Key_" + name))


@pytest.mark.parametrize("path", TOOLS)
def test_escape_when_pressed_then_tool_closes_and_is_forgotten(offscreen_panel, path):
    window = offscreen_panel(path)
    assert list(sys._fontlab_samples.values()) == [window]
    press(window.widget, "Escape")
    assert window.closed and window._delete_scheduled, "Escape closes the window"
    assert sys._fontlab_samples == {}, "a closed window is forgotten"


def test_escape_when_highest_and_lowest_is_open_then_no_empty_window_stays(offscreen_panel):
    window = offscreen_panel("Proof/Highest & Lowest Glyphs.py")
    fly = window.fly
    press(window.output, "Escape")
    assert not window.isVisible() and not fly.widget.isVisible()
    assert sys._fontlab_samples == {}, "the whole window is closed, not only its content"


@pytest.mark.parametrize("path", TOOLS)
def test_main_when_run_again_then_new_window_replaces_the_old_one(offscreen_panel, path):
    first = offscreen_panel(path)
    second = offscreen_panel(path)
    assert first.closed and not second.closed
    assert list(sys._fontlab_samples.values()) == [second]


@pytest.mark.parametrize("key", ["Return", "Enter"])
def test_return_when_grid_is_open_then_selection_is_read_again(
    offscreen_panel, monkeypatch, key
):
    window = offscreen_panel(GRID)
    reads = []
    monkeypatch.setattr(
        sys.modules["_panel_under_test"], "current_package", lambda *args: reads.append(args)
    )
    press(window.table, key)
    assert reads, "Return presses Refresh"
    assert not window.closed


def test_return_when_navigator_is_open_then_goes_to_the_next_layer(offscreen_panel):
    window = offscreen_panel(NAVIGATOR)
    steps = []
    window.travel = steps.append
    press(window.mode_box, "Return")
    assert steps == [1], "Return presses Next"


def test_return_when_live_info_is_open_then_closes(offscreen_panel):
    window = offscreen_panel(LIVE)
    press(window.pause, "Return")
    assert window.closed, "Return presses Close"


def test_grid_when_font_is_read_then_window_still_finds_the_live_font(
    offscreen_panel, monkeypatch
):
    from fontlabapp.core import scripting

    window = offscreen_panel(GRID)
    package = NS(id=7, masters=[])
    monkeypatch.setattr(scripting, "current_package", lambda *args: package)
    assert window.package() is package, "the window's own method is not hidden"


def test_grid_help_when_read_then_explains_zoom(offscreen_panel):
    window = offscreen_panel(GRID)
    assert "+ and -" in window.subtitle.statusTip()
