# this_file: tests/test_wp08_context_menu.py
"""Keep Context Proof dispatch lazy."""

import runpy
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("route", ["inspection", "__main__"])
def test_context_menu_when_invoked_then_dispatches_once(monkeypatch, route):
    module = ModuleType("fly.ap.studios.proof_studio.practical")
    calls = []
    module.show_context = lambda: calls.append("show")
    monkeypatch.setitem(sys.modules, module.__name__, module)
    namespace = runpy.run_path(
        str(ROOT / "Scripts/Proof/Context Proof.py"), run_name=route
    )
    if route == "inspection":
        assert calls == []
        namespace["main"]()
    assert calls == ["show"]
