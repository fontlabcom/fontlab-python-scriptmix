# this_file: tests/test_canvas_reporters.py
"""Two new foreground menus dispatch lazily through the reviewed App lifecycle."""

import importlib.util
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
CASES = (
    (
        "Sidebearing Direction Marker",
        "canvas_right_sidebearing_line",
        "canvas_rsb_dialog_type",
    ),
)


@pytest.mark.parametrize("title,key,factory", CASES)
def test_menu_import_is_lazy_and_main_returns_exact_owned_dialog(
    monkeypatch, title, key, factory
):
    calls = []
    dialog_type, dialog = object(), object()

    def make():
        calls.append("type")
        return dialog_type

    def show(actual_type, actual_key):
        assert (actual_type, actual_key) == (dialog_type, key)
        calls.append("show")
        return dialog

    helpers = SimpleNamespace(**{factory: make, "show_script_dialog": show})
    monkeypatch.setitem(sys.modules, "fly", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "fly.ap.core.scripting", helpers)
    path = ROOT / "Scripts/Reports" / f"{title}.py"
    spec = importlib.util.spec_from_file_location("owned_canvas_menu", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert calls == [], "Import must not create a native window or resolve its type"
    assert module.TITLE == title and module.KEY == key
    assert module.main() is dialog and calls == ["type", "show"]
    calls.clear()
    runpy.run_path(str(path), run_name="__main__")
    assert calls == ["type", "show"], "FontLab script execution must use the same owner"


def test_foreground_reporters_explain_how_to_close():
    import ast

    for title, _, _ in CASES:
        source = (ROOT / "Scripts/Reports" / f"{title}.py").read_text()
        ast.parse(source, feature_version=(3, 11))
        assert "foreground" in source.lower() and "Close" in source
