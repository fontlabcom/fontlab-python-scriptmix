# this_file: tests/test_near_miss_menu.py
"""Complete lazy dispatch without executing third-party code."""

import runpy
import sys
from pathlib import Path
from types import ModuleType

import pytest
from conftest import app_module_name

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize(
    "title,key",
    [("Close But No Cigar", "near_miss")],
)
def test_menus_when_inspected_then_lazy_and_when_run_then_shared_show(
    monkeypatch, title, key
):
    calls = []
    for name in ("fly", "fly.ap"):
        mod = ModuleType(name)
        mod.__path__ = []
        monkeypatch.setitem(sys.modules, name, mod)
    mod = ModuleType(app_module_name(key).replace("fontlabapp.", "fly.ap.", 1))
    mod.show = lambda: calls.append(key)
    monkeypatch.setitem(sys.modules, mod.__name__, mod)
    path = ROOT / f"Scripts/Reports/{title}.py"
    loaded = runpy.run_path(str(path), run_name="inspection")
    assert calls == []
    loaded["main"]()
    assert calls == [key]
    calls.clear()
    runpy.run_path(str(path), run_name="__main__")
    assert calls == [key]
