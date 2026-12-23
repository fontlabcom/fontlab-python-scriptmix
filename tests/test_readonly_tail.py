# this_file: tests/test_readonly_tail.py
# SPDX-License-Identifier: Apache-2.0
"""Read-only panels in Interpolation Doctor and Font Audit."""

import importlib.util
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest
from conftest import app_module_name, app_source_path, register_app_module
from test_anchors import anchors, components, masters  # noqa: F401
from test_masters import doctor, master_font, studio_host  # noqa: F401


@pytest.fixture
def preview(doctor):  # noqa: F811
    from fontlabapp.studios.interpolation_doctor.tabs import PreviewTab

    for layers in doctor.layers.values():
        for layer in layers.values():
            layer.shapes[0].transform = None
    studio = doctor.tab.studio
    shell = studio.shell
    tab = PreviewTab(studio)
    shell.tabs.addTab(tab.widget, "Preview")
    shell.tabs.setCurrentWidget(tab.widget)
    studio.reload()
    tab.use_selection()
    shell.show()
    return tab


def show_blend(tab):
    """Click Show blend in the action bar, where the Fly window puts it."""
    button, shell = tab.show_button, tab.studio.shell
    assert button.text() == "Show Blend" and not button.isHidden()
    assert shell.action_bar.indexOf(button) >= 0
    button.click()


def test_preview_when_no_font_then_controls_status_and_close(preview, studio_host):  # noqa: F811
    studio_host.package = None
    preview.studio.reload()
    show_blend(preview)
    assert "font" in preview.studio.status.lower()
    assert preview._result is None and not preview.view.mix
    assert preview.slider and preview.first and preview.second
    shell = preview.studio.shell
    assert shell.connections
    shell.widget.close()
    assert shell.closed and not shell.connections and not shell.widget.isVisible()


def test_preview_when_bound_then_control_values_and_visible_blend(preview):
    show_blend(preview)
    # The preview has no table: the glyph list holds the names, the blend shows one.
    assert preview.names() == ["H", "O", "n"], preview.studio.status
    assert preview.current == "H" and preview._result is not None
    for combo in (preview.first, preview.second):
        assert [combo.itemText(i) for i in range(combo.count())] == ["Bold", "Light"]
    assert preview.second.currentText() == "Light"
    assert (preview.slider.minimum(), preview.slider.maximum()) == (0, 100)
    assert preview.slider.value() == 50 and preview.percent.text() == "50 %"
    assert preview.view.mix[0] == [
        (0, 0, True),
        (15, 0, True),
        (15, 15, True),
        (0, 15, True),
    ]
    preview.slider.setValue(25)
    assert preview.percent.text() == "25 %" and preview.view.mix[0][1][0] == 17.5
    for name in ("O", "n", "H"):
        preview.row_chosen(name)
        assert preview.current == name, preview.studio.status
        assert preview.view.mix, preview.studio.status


@pytest.mark.parametrize("change", ["font", "closed", "master", "glyph", "geometry"])
def test_preview_when_source_changes_then_no_stale_blend(preview, doctor, change):  # noqa: F811
    show_blend(preview)
    assert preview.view.mix, preview.studio.status
    package = doctor.package
    if change == "font":
        doctor.host.package = NS(id=8, isNull=False)
        package.findName = lambda name: pytest.fail("Read a stale native glyph handle")
    elif change == "closed":
        doctor.host.package = None
    elif change == "master":
        package.master = "Light"
    elif change == "glyph":
        package.findName("H").isNull = True
    else:
        doctor.layers["H"]["Bold"].shapes.clear()
    if change == "geometry":
        preview.view.grab()
    else:
        preview.slider.setValue(25)
    assert preview.studio.status and not doctor.selected
    assert not (
        preview.current
        or preview._result
        or preview.view.a
        or preview.view.b
        or preview.view.mix
    )
    preview.slider.setValue(50)
    assert not preview.current and not preview.view.mix


@pytest.mark.parametrize("change", ["membership", "advance"])
def test_review_snapshot_when_glyph_order_or_advance_changes_then_invalidated(
    anchors,  # noqa: F811
    monkeypatch,
    app_sources,
    change,
):
    """The App review snapshot also tracks values outside the Doctor's blend geometry."""
    for name in ("interpolation", "_review_dialog"):
        spec = importlib.util.spec_from_file_location(
            app_module_name(name), app_source_path(app_sources, name)
        )
        module = importlib.util.module_from_spec(spec)
        register_app_module(monkeypatch, name, module)
        spec.loader.exec_module(module)
    _, layers = anchors.font()
    dialog = module.ReviewDialog(None, "Review", "preview")
    gui = anchors.qt.QtGui
    dialog.glyph_combo, dialog.first, dialog.second = (
        gui.QComboBox() for _ in range(3)
    )
    dialog.prepare_initial()
    dialog._source = dialog.source_values()
    dialog._snapshot_valid = True
    if change == "membership":
        anchors.state.glyphs.reverse()
    else:
        layers["H"]["Bold"].advanceWidth += 1
    with pytest.raises(ValueError, match="order changed|source changed"):
        dialog.ensure_snapshot()
    assert (
        not dialog._snapshot_valid and dialog.package is None and dialog._source is None
    )
    assert not dialog.rows and not dialog.mix


def test_preview_when_source_read_fails_then_diagnosed_empty_and_closable(
    preview, monkeypatch
):
    def broken(name):
        raise RuntimeError("owned review source read failure")

    monkeypatch.setattr(preview.studio, "native_glyph", broken)
    show_blend(preview)
    assert "owned review source read failure" in preview.studio.status
    assert preview._result is None and not preview.view.mix
    shell = preview.studio.shell
    assert shell.connections
    shell.widget.close()
    assert shell.closed and not shell.connections and not shell.widget.isVisible()


def test_preview_when_paint_fails_then_end_painter_and_release_cached_geometry(
    preview, monkeypatch
):
    from fontlabapp.proof.inspect.views import QtGui

    show_blend(preview)
    view = preview.view
    painter = Mock()
    monkeypatch.setattr(
        QtGui,
        "QPainter",
        Mock(return_value=painter, Antialiasing=QtGui.QPainter.Antialiasing),
    )
    view.paintEvent(None)
    assert view.error is None, view.error
    assert not view.paint_error
    assert painter.drawPath.call_count == 3 and painter.drawPoint.call_count == 4
    painter.drawPath.side_effect = RuntimeError("owned interpolation paint failure")
    view.paintEvent(None)
    assert "owned interpolation paint failure" in view.paint_error
    assert not (preview.current or preview._result or view.a or view.b or view.mix)
    assert painter.end.call_count == 2


def test_preview_when_results_corrupted_then_slider_cannot_replace_cache(preview):
    show_blend(preview)
    preview.view.mix[0][1] = (999, 999, True)
    preview.slider.setValue(25)
    assert not preview.current and preview._result is None and not preview.view.mix
    assert "results changed" in preview.studio.status.lower()


def test_preview_when_slider_signal_blocked_then_refuse_before_cached_paint(preview):
    show_blend(preview)
    preview.slider.blockSignals(True)
    preview.slider.setValue(30)
    preview.view.grab()
    assert not preview.current and not preview.view.mix
    assert "options changed without refresh" in preview.view.paint_error


@pytest.fixture
def unreferenced(studio_host, monkeypatch):  # noqa: F811
    from fontlabapp import fontui
    from fontlabapp.glyphs import unreferenced as backend
    from fontlabapp.studios.font_audit.session import Studio
    from fontlabapp.studios.font_audit.tabs import UnreferencedTab

    package, layers = master_font()
    studio_host.package = package
    for glyph in package.glyphs:
        glyph.layers = list(layers[glyph.name].values())
        for master, layer in layers[glyph.name].items():
            layer.name, layer.recipe = master, ""
    package.findName("n").unicodes = []

    class Groups(dict):
        def getAsClassRecords(self):
            return []

    features = NS(get_prefix=lambda: "", keys=list)
    font = NS(features=features, groups=Groups())
    monkeypatch.setattr(backend, "_native", lambda name: NS(CurrentFont=lambda: font))
    monkeypatch.setattr(
        backend, "font_glyph_names", lambda: [g.name for g in package.glyphs]
    )
    monkeypatch.setattr(
        backend,
        "names_font_glyphs",
        lambda: [(g.name, g.unicodes) for g in package.glyphs],
    )
    selected = []
    shell = fontui.app_shell(
        "Font Audit", "tmetrics", package=lambda: studio_host.package
    )
    studio_host.qt.owned.append(shell)
    studio = Studio(
        shell,
        package=lambda: studio_host.package,
        read=lambda pkg: pkg,
        backends=lambda: NS(unreferenced=backend),
        select=lambda names, package_id: selected.extend(names) or names,
    )
    tab = UnreferencedTab(studio)
    shell.tabs.addTab(tab.widget, "Unreferenced")
    shell.tabs.setCurrentWidget(tab.widget)
    studio.reload()
    return NS(
        tab=tab, package=package, selected=selected, features=features, host=studio_host
    )


def test_unreferenced_selects_only_candidates(unreferenced):
    tab = unreferenced.tab
    assert tab.rows == [("n", "")]
    assert len(tab.view.rows) == 1 and tab.select_button.isEnabled()
    tab.select_button.click()
    assert unreferenced.selected == ["n"] and tab.last_result == {"selected": 1}


@pytest.mark.parametrize(
    "change", ["font", "closed", "master", "membership", "source", "cache"]
)
def test_unreferenced_refuses_stale_selection(unreferenced, change):
    package, tab = unreferenced.package, unreferenced.tab
    assert tab.rows == [("n", "")]
    if change == "font":
        unreferenced.host.package = NS(id=8)
        package.findName = lambda name: pytest.fail("Read a stale glyph")
    elif change == "closed":
        unreferenced.host.package = None
    elif change == "master":
        package.master = "Light"
    elif change == "membership":
        package.glyphs.reverse()
    elif change == "source":
        unreferenced.features.get_prefix = lambda: "n"
    else:
        tab.rows.append(("not-a-candidate", ""))
    with pytest.raises(ValueError):
        tab.apply()
    assert not unreferenced.selected


def test_unreferenced_read_failure_disables_selection(unreferenced):
    tab = unreferenced.tab

    def broken():
        raise RuntimeError("owned review source read failure")

    unreferenced.features.get_prefix = broken
    tab.refresh()
    assert not tab.rows and not tab.select_button.isEnabled()
    assert "owned review source read failure" in tab.subtitle.text()
    unreferenced.host.package = None
    tab.studio.reload()
    assert "Open a font" in tab.subtitle.text() and not tab.select_button.isEnabled()
