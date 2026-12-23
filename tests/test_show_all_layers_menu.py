# this_file: tests/test_show_all_layers_menu.py
"""Run the row proof with App's real selection and layer checks."""

import runpy
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

PATH = Path(__file__).parents[1] / "Scripts/Proof/Show All Layers.py"


@pytest.mark.parametrize("window,count", [("editor", 2), ("font", 1), ("empty", 0)])
def test_menu_opens_rows_immediately_for_active_and_selected_slots_or_font_selection(
    window, count, monkeypatch, offscreen_panel
):
    from fly.ap.masters.layers import selection
    from fly.ap.masters.layers.show_all import native
    from PySide6.QtWidgets import QMessageBox

    package = NS(id=7, fgId=11, master="Regular")
    glyph = NS(id=9, name="A.alt", isNull=False, package=package)
    package.findName = {glyph.name: glyph}.__getitem__
    glyph.layers = [
        NS(
            id=i,
            name=name,
            isNull=False,
            glyph=glyph,
            isValid=True,
            isMasterLayer=i == 1,
            isMaskLayer=i == 2,
            isService=i == 3,
        )
        for i, name in enumerate(("Bold@backup", "Regular", "mask", "service"))
    ]
    glyph.findLayer = {layer.name: layer for layer in glyph.layers}.get
    slots = [
        NS(
            glyph=glyph,
            activeLayer=glyph.layers[1],
            isSelected=selected,
            isActive=active,
        )
        for selected, active in ((True, False), (False, False), (False, True))
    ]
    block = NS(id=12, glyphsCount=lambda: len(slots), getGlyphAt=slots.__getitem__)
    doc = selection._Document(
        (7, "Regular", window), package, (block,) if count else ()
    )
    monkeypatch.setattr(selection, "_document", lambda deadline: doc)
    monkeypatch.setattr(
        selection, "names_font_window_selection", lambda **kw: [glyph.name]
    )
    monkeypatch.setattr(
        QMessageBox, "exec", lambda box: pytest.fail("Unexpected prompt")
    )
    monkeypatch.setattr(native, "_native", lambda name: None)
    monkeypatch.setattr(native, "symbols", lambda host, rows, deadline: rows)
    calls = []
    monkeypatch.setattr(
        native.tabs,
        "_open_symbols",
        lambda host, rows, font, master, deadline: calls.append((rows, font, master)),
    )
    runpy.run_path(str(PATH), run_name="inspect")
    assert not calls
    runpy.run_path(str(PATH), run_name="__main__")
    row = (("A.alt", "Bold@backup"), ("A.alt", "Regular"), None)
    assert calls == ([(row * count, 7, "Regular")] if count else [])
