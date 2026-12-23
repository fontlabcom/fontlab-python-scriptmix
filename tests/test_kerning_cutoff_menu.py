# this_file: tests/test_kerning_cutoff_menu.py
"""Check lazy dispatch to Kerning Batch and its return value."""

import importlib.util
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]
MENU = ROOT / "Scripts/Kerning/Kerning Batch.py"


def test_lazy_public_route_preserves_complete_action_result(monkeypatch):
    calls = []
    result = {"Light": 1, "Bold": 0}
    monkeypatch.setitem(
        sys.modules,
        "fly.ap.studios.kerning_batch",
        NS(show=lambda **kwargs: calls.append(kwargs) or result),
    )
    spec = importlib.util.spec_from_file_location("owned_kerning_cutoff", MENU)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert calls == []
    assert module.main() is result and calls == [{"consolidated": True}]
    runpy.run_path(str(MENU), run_name="__main__")
    assert calls == [{"consolidated": True}, {"consolidated": True}]
