# this_file: tests/test_guide_rewrite.py
"""Run the former guide editor checks on Guide Studio's actual offscreen tabs."""

import sys
from copy import deepcopy
from math import atan2
from types import SimpleNamespace as NS

import pytest
from _wp03_studio_support import studio_host  # noqa: F401
from test_masters import master_font


@pytest.fixture
def rewrite(studio_host, monkeypatch):  # noqa: F811
    from fontlabapp.guides.inspect import model
    from fontlabapp.studios.guide_studio import show

    # studio_host reloads Owned for every test. Bind the real tabs to that same class.
    monkeypatch.delitem(sys.modules, "fontlabapp.fontui.guide_studio", raising=False)
    package, layers = master_font()
    package.guidelines = [NS(name="Overshoot"), NS(name="")]
    selected = list(package.glyphs)
    monkeypatch.setattr(model, "selected_glyphs", lambda p: selected)
    for glyph in selected:
        glyph.layers = list(layers[glyph.name].values())
        glyph.checkInitHistoryState = lambda index: None
        for master, layer in layers[glyph.name].items():
            layer.id = id(layer)
            layer.name = master
            layer.isLocked = False
            layer.shapes = []
            layer.checkInitHistoryState = lambda index: None
            layer.guidelines = []
            layer.appendGuidelines = layer.guidelines.extend
            layer.removeGuides = lambda h, v, rows=layer.guidelines: rows.__setitem__(
                slice(None), [guide for guide in rows if guide.isHint]
            )

    def guide(line, *args):
        if not args:
            return deepcopy(line)
        return NS(
            centerPoint=line.p1(), angle=atan2(line.dy(), line.dx()), isHint=False
        )

    native = NS(
        flGuideLine=guide,
        flItems=lambda: NS(
            notifyChangesApplied=lambda title, items: studio_host.notified.append(
                (title, items)
            )
        ),
        flGlyph=NS(updatedFgGlyphs=lambda: ()),
        UpdateAll=lambda: None,
        FontMetrics=lambda p, m: NS(
            xHeight=500, capsHeight=700, descender=-200, ascender=800
        ),
    )
    monkeypatch.setitem(sys.modules, "fontlab", native)
    studio_host.package = package
    shell = show(package=lambda: studio_host.package)
    studio_host.qt.owned.append(shell)
    return NS(
        shell=shell,
        layers=layers,
        selected=selected,
        api=model,
        history=studio_host.notified,
        host=studio_host,
    )


@pytest.mark.parametrize("index", [0, 1, 3])
def test_no_font_keeps_actual_diagnosis_close_and_registry_cleanup(rewrite, index):
    shell = rewrite.shell
    rewrite.host.package = None
    shell.tabs.setCurrentIndex(index)
    shell.preview_button.click()
    tab = shell.children[index]
    assert tab.accepted is None and not shell.apply_button.isEnabled()
    assert "font" in shell.status.text().lower()
    shell.close_button.click()
    assert shell.closed and tab.closed and not tab.connections


def test_list_editor_preserves_add_edit_delete_revert_and_single_glyph_scope(rewrite):
    shell = rewrite.shell
    shell.tabs.setCurrentIndex(1)
    tab = shell.children[1]
    assert "Glyph H" in shell.status.text()
    tab.add_button.click()
    assert tab.table.rowCount() == 1 and tab.table.item(0, 0).text() == "Bold"
    tab.table.item(0, 2).setText("321")
    tab.table.item(0, 4).setText("Owned edited")
    shell.preview_button.click()
    shell.apply_button.click()
    assert len(rewrite.history) == 1
    layer = rewrite.layers["H"]["Bold"]
    assert rewrite.api.guide_record(layer.guidelines[0]) == (0, 321, 0, "Owned edited")
    assert not rewrite.layers["O"]["Bold"].guidelines
    tab.add()
    tab.revert()
    assert tab.table.rowCount() == 1, "Revert must discard unapplied guide rows"
    tab.table.setCurrentCell(0, 1)
    tab.delete()
    shell.preview_button.click()
    shell.apply_button.click()
    assert not layer.guidelines and len(rewrite.history) == 2


@pytest.mark.parametrize("bad", ["nan", "inf", "bad"])
def test_list_editor_invalid_row_refuses_complete_write(rewrite, bad):
    shell = rewrite.shell
    shell.tabs.setCurrentIndex(1)
    tab = shell.children[1]
    tab.add()
    tab.table.item(0, 1).setText(bad)
    shell.preview_button.click()
    assert not rewrite.history and not rewrite.layers["H"]["Bold"].guidelines
    assert "row 1:" in shell.status.text() and not shell.apply_button.isEnabled()


def test_clear_keeps_all_original_filters_and_native_hint_guides(rewrite):
    api = rewrite.api
    layer = rewrite.layers["H"]["Bold"]
    h = api.new_guide((0, 321, 0, "C1 seed"))
    v = api.new_guide((250, 0, 90, "keep me"))
    hint = NS(isHint=True)
    layer.guidelines.extend([h, v, hint])
    shell = rewrite.shell
    shell.tabs.setCurrentIndex(3)
    tab = shell.children[3]
    assert [tab.direction.itemText(i) for i in range(tab.direction.count())] == [
        "Any direction",
        "Horizontal",
        "Vertical",
        "Angled",
    ]
    tab.name.setText("c1")
    assert not shell.apply_button.isEnabled()
    tab.name.editingFinished.emit()
    assert tab.table.rowCount() == 1
    shell.apply_button.click()
    assert "Removed 1 guide." in shell.status.text()
    assert [g.name for g in layer.guidelines if not g.isHint] == ["keep me"]
    assert hint in layer.guidelines
    tab.apply()
    assert not tab.accepted and len(rewrite.history) == 1


def test_copy_preserves_source_target_mode_scaling_controls_and_close(rewrite):
    shell = rewrite.shell
    tab = shell.children[0]
    guide = rewrite.api.new_guide((250, 0, 90, "Copied vertical"))
    layers = rewrite.layers["H"]
    layers["Bold"].guidelines.append(guide)
    shell.preview_button.click()
    assert [tab.source.itemText(i) for i in range(tab.source.count())] == [
        "Bold",
        "Light",
    ]
    assert [tab.mode.itemText(i) for i in range(tab.mode.count())] == ["Add", "Replace"]
    enabled = rewrite.host.qt.QtCore.Qt.ItemIsEnabled
    assert (
        not tab.targets.item(0).flags() & enabled
        and tab.targets.item(1).flags() & enabled
    )
    assert tab.scale.isChecked()
    shell.apply_button.click()
    assert len(rewrite.history) == 1
    ratio = layers["Light"].advanceWidth / layers["Bold"].advanceWidth
    assert rewrite.api.guide_record(layers["Light"].guidelines[0]) == (
        round(250 * ratio, 2),
        0.0,
        90.0,
        "Copied vertical",
    )
    assert layers["Bold"].guidelines == [guide]
    shell.close_button.click()
    assert tab.closed and tab.accepted is None and not tab.connections


def test_list_unknown_master_refuses_and_stale_row_actions_release_handles(rewrite):
    shell = rewrite.shell
    shell.tabs.setCurrentIndex(1)
    tab = shell.children[1]
    tab.add()
    tab.table.item(0, 0).setText("Owned unknown master")
    shell.preview_button.click()
    assert "Unknown master" in shell.status.text() and not rewrite.history
    assert tab.accepted is None and not shell.apply_button.isEnabled()
    assert not rewrite.layers["H"]["Bold"].guidelines
    tab.revert()
    rewrite.selected.clear()
    tab.add_button.click()
    shell.preview_button.click()
    assert tab.accepted is None and not shell.apply_button.isEnabled()
    assert "Select glyphs" in shell.status.text() and not rewrite.history
    tab.revert()
    assert not tab.add_button.isEnabled() and tab.table.rowCount() == 0


def test_copy_changed_target_width_refuses_stale_scaled_plan(rewrite):
    layers = rewrite.layers["H"]
    layers["Bold"].guidelines.append(
        rewrite.api.new_guide((250, 0, 90, "Owned vertical"))
    )
    shell = rewrite.shell
    shell.preview_button.click()
    assert shell.apply_button.isEnabled()
    layers["Light"].advanceWidth += 20
    shell.apply_button.click()
    assert not rewrite.history and not layers["Light"].guidelines, (
        "A width change must invalidate the displayed scale ratio before writing"
    )
    assert not shell.apply_button.isEnabled() and "changed" in shell.status.text()
