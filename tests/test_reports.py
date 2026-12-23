# this_file: tests/test_reports.py
"""Check menu source and Live Glyph Info dialog ownership."""

import ast
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from conftest import app_namespace

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def load(monkeypatch):
    """Import report modules without loading FontLab or Qt binaries."""
    native = NS()
    state = NS(package=None)

    def close_dialog(dialog, event, key, **owned):
        state.lifecycle = (dialog, event, key, owned)

    helpers = NS(
        connect_guarded=lambda *args: setattr(state, "connection", args),
        close_script_dialog=close_dialog,
        show_script_dialog=lambda *args: setattr(state, "shown", args),
        current_package=lambda: state.package,
    )
    monkeypatch.setitem(
        sys.modules,
        "fly",
        NS(
            ap=app_namespace(
                fontlab=native, scripting=helpers, ui=NS(FlyWidget=object)
            ),
            qt=NS(QtCore=NS(), QtGui=NS(QDialog=object)),
        ),
    )
    monkeypatch.setitem(sys.modules, "fly.ap.core.scripting", helpers)

    def module(title):
        spec = importlib.util.spec_from_file_location(
            title, ROOT / "Scripts/Reports" / f"{title}.py"
        )
        result = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(result)
        return result

    return module, native, state


def test_menu_scripts_parse_on_python_311_and_avoid_exec():
    for path in (ROOT / "Scripts").glob("*/*.py"):
        source = path.read_text()
        tree = ast.parse(source, filename=str(path), feature_version=(3, 11))
        assert "exec(" not in source, path
        if any(
            isinstance(n, ast.Name) and n.id == "show_script_dialog"
            for n in ast.walk(tree)
        ):
            assert "from fly.ap.core.scripting import" in source, path


def test_lifecycle_when_report_called_then_delegates_exact_objects(load):
    module, _native, state = load
    mod = module("Live Glyph Info")
    dialog_type = mod.GlyphInfoLive
    obj = dialog_type.__new__(dialog_type)
    signal, slot = object(), object()
    obj._connect(signal, slot)
    assert state.connection == (obj, signal, slot), "Use shared guard unchanged"
    sentinel = NS(close_button=NS(setFocus=lambda: None))

    def show(actual_type, key):
        assert (actual_type, key) == (dialog_type, mod.KEY)
        return sentinel

    mod.ap.core.scripting.show_script_tool = show
    assert mod.main() is sentinel, "Return the actual shared dialog"
