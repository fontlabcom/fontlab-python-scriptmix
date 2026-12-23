# this_file: tests/test_kerning_group_proof_menu.py
"""Check Kerning Browser dispatch and credits."""

import importlib.util
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

ROOT = Path(__file__).resolve().parents[1]
MENU = ROOT / "Scripts/Kerning/Kerning Browser.py"


@pytest.mark.parametrize("result", [None, ("current", "left.peer", "right.peer")])
def test_facade_direct_and_script_paths_use_shared_action(monkeypatch, result):
    calls = []

    def show(**kwargs):
        calls.append(kwargs)
        return result

    monkeypatch.setitem(sys.modules, "fly.ap.studios.kerning_browser", NS(show=show))
    spec = importlib.util.spec_from_file_location("owned_same_groups", MENU)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.main() == result and calls == [{"consolidated": True}]
    runpy.run_path(str(MENU), run_name="__main__")
    assert calls == [{"consolidated": True}, {"consolidated": True}]


def test_notice_preserves_attribution():
    assert "Reza Bohloul" in (ROOT / "NOTICE").read_text()
