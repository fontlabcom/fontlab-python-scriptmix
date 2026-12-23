# this_file: tests/test_show_all_layers_menu.py
"""Exercise the menu choice with real Fly, App and offscreen Qt."""

import runpy
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

PATH = Path(__file__).parents[1] / "Scripts/Proof/Show All Layers.py"


def test_menu_uses_complete_shared_proof_only_when_invoked(
    monkeypatch, offscreen_panel
):
    from fly import qt
    from fly.ap.masters.layers.show_all import model
    from fly.ap.ui import missing_help

    calls = []
    choices = iter(("Single strip", "Cancel", "One row per glyph"))

    def click(box):
        assert missing_help(box) == []
        choice = next(choices)
        next(btn for btn in box.buttons() if btn.text() == choice).click()
        return box.result()

    def rows():
        calls.append("rows")
        return {"layers": 6, "groups": 3}

    monkeypatch.setattr(qt.QtGui.QMessageBox, "exec", click)
    monkeypatch.setattr(model, "run", rows)
    menu = runpy.run_path(str(PATH), run_name="inspect")
    assert not calls
    monkeypatch.setitem(
        menu["main"].__globals__, "open_strip", lambda: calls.append("strip") or 6
    )
    menu["main"]()
    menu["main"]()
    runpy.run_path(str(PATH), run_name="__main__")
    assert calls == ["strip", "rows"]


@pytest.mark.parametrize("window", ["editor", "font"])
def test_strip_reads_active_and_selected_slots_or_font_selection(
    window, monkeypatch, offscreen_panel
):
    from fly.ap.core import scripting
    from fly.ap.masters.layers import selection
    from fly.ap.proof.tabs import named

    package = NS(id=7, fgId=11, master="Regular")
    layer = NS(id=8, name="Regular", isNull=False, isMaskLayer=False, isService=False)
    glyph = NS(id=9, name="A.alt", isNull=False, package=package, layers=[layer])
    package.findName = {glyph.name: glyph}.__getitem__
    glyph.findLayer = {layer.name: layer}.__getitem__
    slots = [
        NS(glyph=glyph, activeLayer=layer, isSelected=selected, isActive=active)
        for selected, active in ((True, False), (False, False), (False, True))
    ]
    block = NS(id=12, glyphsCount=lambda: len(slots), getGlyphAt=slots.__getitem__)
    doc = selection._Document((7, "Regular", window), package, (block,))
    monkeypatch.setattr(selection, "_document", lambda deadline: doc)
    monkeypatch.setattr(
        selection, "names_font_window_selection", lambda **kw: [glyph.name]
    )
    monkeypatch.setattr(scripting, "current_package", lambda: package)
    calls = []
    monkeypatch.setattr(
        named, "open_layer_tab", lambda pairs, **kw: calls.append(pairs)
    )

    count = 2 if window == "editor" else 1
    assert runpy.run_path(str(PATH))["open_strip"]() == count
    assert calls == [(("A.alt", "Regular"),) * count]
