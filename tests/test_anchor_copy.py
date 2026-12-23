# this_file: tests/test_anchor_copy.py
# SPDX-License-Identifier: Apache-2.0
"""Exercise the From glyph tab of Anchor Transfer on owned fonts."""

import pytest
from test_issue122_S5 import anchor_world, studio_host  # noqa: F401


@pytest.fixture
def copying(world):
    for name, x in (("H", 30), ("O", 50), ("n", 17)):
        world.glyph(name, anchors={m: [("top", x, 688, 5)] for m in world.masters})
    return world.panel("FromGlyphPanel")


def enter_source(panel, name):
    panel.source.setText(name)
    assert not panel.apply_button.isEnabled()
    panel.source.editingFinished.emit()


def test_copy_reports_only_anchors_that_changed(world):
    source = [("top", 200, 700), ("bottom", 210, 0)]
    world.glyph("n", anchors={"Light": source}, select=False)
    world.glyph("H", anchors={"Light": [source[0]]})
    world.glyph("O")
    panel = world.panel("FromGlyphPanel")
    enter_source(panel, "n")
    assert panel.apply()
    assert panel.tool.status == "Copied 3 anchors on 2 layers"
    assert world.points("H") == world.points("O") == world.points("n")


def test_no_font_keeps_copy_disabled_close_connected_and_completer_empty(world):
    world.no_font = True
    panel = world.panel("FromGlyphPanel")
    assert not panel.apply_button.isEnabled() and not panel.completion_model.rowCount()
    assert "Open a font" in panel.subtitle.text()
    assert world.shell.connections
    world.shell.close()
    assert world.shell.closed and not world.shell.connections


def test_full_controls_and_fontwide_completer_preserve_original_defaults(copying):
    d = copying
    assert d.selection_names == ("H", "O", "n")
    assert d.completion_model.stringList() == list(d.selection_names)
    assert d.source.text() == "" and not d.apply_button.isEnabled()
    assert [d.mode.itemText(i) for i in range(d.mode.count())] == [
        "Add and move",
        "Replace all anchors",
    ]
    assert d.scale.isChecked() and d.masters() == ["Light"]
    d.scope.setCurrentIndex(1)
    assert d.masters() == ["Light", "Bold"]
    enter_source(d, "unknown")
    assert not d.apply_button.isEnabled() and "No glyph" in d.subtitle.text()


@pytest.mark.parametrize(
    "field,value",
    [
        ("width", 501),
        ("appearance", 9),
        ("anchor", False),
        ("expressionX", "17"),
        ("expressionY", "19"),
        ("name", "changed"),
    ],
)
def test_changed_source_refuses_copy_and_releases_cached_data(
    copying, world, field, value
):
    d = copying
    enter_source(d, "n")
    assert d.grid.rows and d.apply_button.isEnabled()
    layer = world.layer("n")
    if field == "width":
        layer.advanceWidth = value
    else:
        setattr(layer.anchors[0], field, value)
    assert not d.apply() and not world.events
    assert not d.grid.rows and not d.glyphs and not d.dry.work and d.copy_source is None
    assert not d.apply_button.isEnabled() and not d.completion_model.rowCount()
    assert "Refresh" in d.tool.status
    world.shell.refresh_button.click()
    assert d.completion_model.rowCount() == 3 and d.grid.rows


@pytest.mark.parametrize("option", ["source", "mode", "scale", "scope"])
def test_silent_option_change_refuses_the_copy_before_any_native_write(
    copying, world, option
):
    d = copying
    enter_source(d, "n")
    assert d.apply_button.isEnabled()
    control = getattr(d, option)
    blocked = control.blockSignals(True)
    try:
        if option == "source":
            control.setText("H")
        elif option == "scale":
            control.setChecked(False)
        else:
            control.setCurrentIndex(1)
    finally:
        control.blockSignals(blocked)
    assert not d.apply() and not world.events
    assert not d.apply_button.isEnabled() and not d.completion_model.rowCount()


def test_origin_move_stays_visible_in_preview_but_refuses_copy(world):
    world.glyph("H", advance=0, anchors={"Light": [("top", 17, 0)]})
    world.glyph("n", anchors={"Light": [("top", 17, 0)]})
    d = world.panel("FromGlyphPanel")
    enter_source(d, "n")
    assert d.grid.rows and "0, 0" in d.count.text()
    assert not d.apply_button.isEnabled() and not world.events
