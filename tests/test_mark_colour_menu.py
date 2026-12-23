# this_file: tests/test_mark_colour_menu.py
"""Run the real facade through Fly and check the author credit and licence."""

import importlib.util
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from _wp07_routes import behavior_path

ROOT = Path(__file__).resolve().parents[1]
MENU = ROOT / "Scripts/Names/Select Different Mark Colours.py"


@pytest.mark.parametrize("result", [(), ("a", "b")])
def test_menu_delegates_exact_original_action(monkeypatch, result):
    calls = []

    def select():
        calls.append(True)
        return result

    monkeypatch.setitem(
        sys.modules,
        "fontlabapp.glyphs.selection.mark_colors",
        NS(select_different_mark_colours=select),
    )
    spec = importlib.util.spec_from_file_location(
        "owned_mark_colour_menu", behavior_path(MENU)
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.main() == result and calls == [True]
    runpy.run_path(str(behavior_path(MENU)), run_name="__main__")
    assert calls == [True, True]


def test_notice_preserves_attribution():
    assert "Rainer Erich Scheichelbauer" in (ROOT / "NOTICE").read_text()
    assert (
        (ROOT / "LICENSE")
        .read_text()
        .startswith("                                 Apache License")
    )
