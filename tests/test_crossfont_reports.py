# this_file: tests/test_crossfont_reports.py
"""Two complete report menus dispatch source-distinct profiles through Fly."""

from pathlib import Path
from types import ModuleType
import runpy
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "title,flag",
    [("Report Composite Differences", True), ("Report Glyph Set Differences", False)],
)
def test_complete_crossfont_menu_dispatch(monkeypatch, title, flag):
    calls = []
    module = ModuleType("fly.ap.proof.crossfont.model")
    module.show = lambda **kw: calls.append(kw)
    monkeypatch.setitem(sys.modules, "fly.ap.proof.crossfont.model", module)
    runpy.run_path(str(ROOT / "Scripts/Reports" / f"{title}.py"), run_name="__main__")
    assert calls == [{"composites": flag}]
    calls.clear()
    runpy.run_path(str(ROOT / "Scripts/Reports" / f"{title}.py"), run_name="imported")
    assert calls == []
