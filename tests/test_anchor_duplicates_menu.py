# this_file: tests/test_anchor_duplicates_menu.py
"""Complete duplicate-anchor route."""

import runpy
import sys
from pathlib import Path
from types import ModuleType


def test_complete_candidate_is_lazy_and_dispatches_through_fly(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    path = root / "Scripts/Anchors/Duplicates Finder.py"
    calls = []
    module = ModuleType("fly.ap.anchors.duplicates.model")
    module.show = lambda: calls.append("complete writer")
    monkeypatch.setitem(sys.modules, module.__name__, module)
    loaded = runpy.run_path(str(path), run_name="inspection")
    assert not calls
    loaded["main"]()
    runpy.run_path(str(path), run_name="__main__")
    assert calls == ["complete writer", "complete writer"]
