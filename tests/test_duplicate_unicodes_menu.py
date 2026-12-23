# this_file: tests/test_duplicate_unicodes_menu.py
"""Check that the cleanup menu loads its writer only on demand."""

import runpy
import sys
from pathlib import Path
from types import SimpleNamespace as NS

from _wp07_routes import behavior_path

ROOT = Path(__file__).parents[1]


def test_facade_invokes_shared_writer_only_when_run(monkeypatch):
    calls = []
    monkeypatch.setitem(
        sys.modules,
        "fontlabapp.glyphs.unicode.duplicates.model",
        NS(show=lambda: calls.append("show") or "owned"),
    )
    module = runpy.run_path(
        str(behavior_path(ROOT / "Scripts/Names/Duplicate Unicodes.py"))
    )
    assert not calls
    assert module["main"]() == "owned"
    runpy.run_path(
        str(behavior_path(ROOT / "Scripts/Names/Duplicate Unicodes.py")),
        run_name="__main__",
    )
    assert calls == ["show", "show"]
