# this_file: tests/test_kerning_symmetry_menu.py
"""Check lazy dispatch to Kerning Proof."""

import importlib.util
import runpy
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
MENU = ROOT / "Scripts/Kerning/Kerning Proof.py"


def test_menu_import_has_no_action_and_both_entry_routes_forward_once(monkeypatch):
    calls = []
    alias = ModuleType("fly.ap.studios.kerning_proof")
    alias.show = lambda: calls.append(True) or "owned-result"
    monkeypatch.setitem(sys.modules, alias.__name__, alias)
    spec = importlib.util.spec_from_file_location("symmetry_menu", MENU)
    menu = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(menu)
    assert not calls
    assert menu.main() == "owned-result" and calls == [True]
    runpy.run_path(str(MENU), run_name="__main__")
    assert calls == [True, True]
