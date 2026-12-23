# this_file: tests/test_layer_extrema.py
"""Only first-party menu wrappers and reviewed helper code execute here."""

import ast
import importlib.util
import runpy
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock

import pytest
from conftest import resolve_app_sources

ROOT = Path(__file__).resolve().parents[1]
MENUS = {"current": "Tallest and Shortest.py", "all": "Highest & Lowest Glyphs.py"}


@pytest.mark.parametrize("mode", ["current", "all"])
def test_each_menu_uses_its_complete_shared_scope_without_eager_host_access(
    monkeypatch, mode
):
    calls = []
    fly, ap, helper = (
        ModuleType(name) for name in ("fly", "fly.ap", "fly.ap.proof.extrema.model")
    )
    helper.run = lambda mode: calls.append(mode)

    def show_all():
        calls.append("all")
        return MagicMock()

    helper.show_all = show_all
    monkeypatch.setitem(sys.modules, "fly.ap.ui", MagicMock())
    for module in (fly, ap, helper):
        monkeypatch.setitem(sys.modules, module.__name__, module)
    path = ROOT / "Scripts/Proof" / MENUS[mode]
    imported = runpy.run_path(str(path), run_name="inspection")
    assert calls == []
    imported["main"]()
    runpy.run_path(str(path), run_name="__main__")
    assert calls == [mode, mode]
    assert len(ast.parse(path.read_text()).body) < 6


def test_highest_lowest_help_and_empty_state_without_a_font(offscreen_panel):
    from PySide6.QtWidgets import QLabel
    from fly.ap.ui import missing_help

    root = offscreen_panel("Proof/" + MENUS["all"])
    assert missing_help(root) == []
    assert all(label.statusTip() for label in root.findChildren(QLabel))
    assert root.refresh_button.text() == "Run again" and root.refresh_button.isDefault()
    root.refresh_button.click()
    assert "Open a font" in root.status.text()
    assert "Run again" in root.output.placeholderText()
    assert root.output.isReadOnly() and not root.output.toPlainText()


def test_both_actual_helper_winners_keep_first_zero_and_nonmaster_layer(monkeypatch):
    source = resolve_app_sources(("layer_extrema",)) / "masters/layers/extrema/model.py"
    spec = importlib.util.spec_from_file_location("owned_layer_extrema", source)
    helper = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, helper)
    spec.loader.exec_module(helper)
    rows = (
        helper.LayerExtent("a", "Thin", -10, 0),
        helper.LayerExtent("b", "Sketch", -20, -1),
    )
    result = helper.choose(rows)
    assert result.layers == (("a", "Thin"), ("b", "Sketch"))
