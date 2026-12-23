# this_file: tests/test_text_holder_menu.py
"""Check lazy dispatch to Text Holder."""

import importlib.util
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]
MENU = ROOT / "Scripts/Utilities/Text Holder.py"


def test_menu_is_lazy_and_direct_and_script_paths_open_complete_app_editor(monkeypatch):
    calls = []
    result = object()
    monkeypatch.setitem(
        sys.modules,
        "fly.ap.proof.text_holder.model",
        NS(show=lambda: calls.append(True) or result),
    )
    spec = importlib.util.spec_from_file_location("owned_text_holder", MENU)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert calls == [] and module.main() is result and calls == [True]
    runpy.run_path(str(MENU), run_name="__main__")
    assert calls == [True, True]
