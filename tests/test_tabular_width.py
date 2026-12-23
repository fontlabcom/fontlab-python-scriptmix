# this_file: tests/test_tabular_width.py
"""Verify menu delegation with an owned fake factory, never reference code."""

import runpy
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).parents[1]
MENU = ROOT / "Scripts/Metrics/Advance Widths.py"


def test_menu_is_lazy_typed_and_dispatches_once(monkeypatch):
    calls = []
    for name in ("fly", "fly.ap"):
        module = ModuleType(name)
        module.__path__ = []
        monkeypatch.setitem(sys.modules, name, module)
    api = ModuleType("fly.ap.studios.advance_widths")
    api.show = lambda: calls.append("Advance Widths")
    monkeypatch.setitem(sys.modules, "fly.ap.studios.advance_widths", api)
    namespace = runpy.run_path(str(MENU), run_name="inspection")
    assert calls == []
    namespace["main"]()
    assert calls == ["Advance Widths"]
    calls.clear()
    runpy.run_path(str(MENU), run_name="__main__")
    assert calls == ["Advance Widths"]
