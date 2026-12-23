# this_file: tests/test_readonly_tail.py
# SPDX-License-Identifier: Apache-2.0
"""Complete remaining static read-only panels."""

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from conftest import app_module_name, app_source_path, register_app_module
from test_anchors import AnchorRect, anchors, components, masters  # noqa: F401
from test_masters import master_font, studio_host  # noqa: F401
from test_proof import Widget

ROOT = Path(__file__).parents[1]
TOOLS = [
    ("Masters/Interpolation Preview", "Interpolation"),
]


@pytest.fixture
def reviews(anchors, monkeypatch, app_sources):  # noqa: F811
    anchors.qt.QtCore.Qt.NoFocus = 0

    class Slider(Widget):
        def setValue(self, value):
            self.value = value
            if not self.blocked:
                self.valueChanged.emit()

    anchors.qt.QtGui.QSlider = Slider

    class Path:
        def __init__(self):
            self.points = []

        def moveTo(self, x, y):
            self.points.append((x, y))

        def lineTo(self, x, y):
            self.points.append((x, y))

        def quadTo(self, *values):
            self.points.extend(zip(values[::2], values[1::2]))

        def cubicTo(self, *values):
            self.points.extend(zip(values[::2], values[1::2]))

        def closeSubpath(self):
            pass

        def boundingRect(self):
            if not self.points:
                return AnchorRect()
            xs, ys = zip(*self.points)
            return AnchorRect(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))

    anchors.qt.QtGui.QPainterPath = Path
    anchors.qt.QtGui.QPen = lambda *args: NS(
        setCosmetic=lambda value: None,
        setStyle=lambda value: None,
        setWidthF=lambda value: None,
        setCapStyle=lambda value: None,
    )
    anchors.qt.QtCore.Qt.DashLine = 1
    anchors.qt.QtCore.Qt.RoundCap = 2
    for name in [
        "interpolation",
        "_review_dialog",
        "_interpolation_view",
    ]:
        spec = importlib.util.spec_from_file_location(
            app_module_name(name), app_source_path(app_sources, name)
        )
        module = importlib.util.module_from_spec(spec)
        register_app_module(monkeypatch, name, module)
        spec.loader.exec_module(module)
        anchors.modules[name] = module

    previous_font = anchors.font

    def font():
        package, layers = previous_font()
        for glyph in anchors.state.glyphs:
            glyph.layers = list(layers[glyph.name].values())
            for master, layer in layers[glyph.name].items():
                layer.name, layer.recipe = master, ""
        return package, layers

    def module(path):
        spec = importlib.util.spec_from_file_location(
            path, ROOT / "Scripts" / (path + ".py")
        )
        result = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(result)
        return result

    anchors.font, anchors.module = font, module
    return anchors


@pytest.mark.parametrize("path,klass", TOOLS)
def test_readonly_tail_no_font_panels_have_controls_status_and_close(
    reviews, monkeypatch, path, klass
):
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)
    module = reviews.module(path)
    dialog = module.main()
    assert isinstance(dialog, getattr(module, klass))
    assert dialog.close_button and dialog.status and not dialog._snapshot_valid
    connections = list(dialog._connections)
    dialog.close_button.clicked.emit()
    assert dialog.deleted and not sys._fontlab_samples and not dialog._connections
    assert all(slot not in signal.slots for signal, slot in connections)


@pytest.mark.parametrize("path,klass", TOOLS)
def test_readonly_tail_bound_values_and_visible_controls_after_late_binding(
    reviews, path, klass
):
    reviews.font()
    dialog = getattr(reviews.module(path), klass)()
    assert dialog._snapshot_valid, dialog.last_error
    assert dialog.glyph_combo.items == ["H", "O", "n"]
    assert dialog.first.items == dialog.second.items == ["Bold", "Light"]
    assert dialog.second.currentText == "Light"
    assert dialog.slider.range == (0, 100) and dialog.slider.value == 50
    assert dialog.percent.text == "50 %"
    assert dialog.mix[0] == [
        (0, 0, True),
        (15, 0, True),
        (15, 15, True),
        (0, 15, True),
    ]
    dialog.slider.setValue(25)
    assert dialog.percent.text == "25 %" and dialog.mix[0][1][0] == 17.5


@pytest.mark.parametrize("path,klass", TOOLS)
@pytest.mark.parametrize("change", ["font", "closed", "master", "membership", "source"])
def test_readonly_tail_actual_slots_refuse_stale_source_before_action_or_blend(
    reviews, path, klass, change
):
    package, layers = reviews.font()
    dialog = getattr(reviews.module(path), klass)()
    assert dialog._snapshot_valid, dialog.last_error
    selected = set(reviews.state.selected)
    if change == "font":
        reviews.state.package = NS(id=8, isNull=False)
        package.findName = lambda name: pytest.fail("Read a stale native glyph handle")
    elif change == "closed":
        reviews.state.package = None
    elif change == "master":
        package.master = "Light"
    elif change == "membership":
        reviews.state.glyphs.reverse()
    else:
        layers["H"]["Bold"].advanceWidth += 1
    dialog.slider.setValue(25)
    assert not dialog._snapshot_valid and dialog.package is None
    assert dialog._source is None and not dialog.rows
    assert dialog.last_error and "Error:" in dialog.status.text
    assert reviews.state.selected == selected
    assert (
        not dialog.mix
        and not dialog.view.a
        and not dialog.view.b
        and not dialog.view.mix
    )
    dialog.slider.setValue(50)
    assert not dialog._snapshot_valid and not dialog.mix


@pytest.mark.parametrize("path,klass", TOOLS)
def test_readonly_tail_initial_source_read_failure_leaves_empty_diagnosed_closable_panel(
    reviews, monkeypatch, path, klass
):
    reviews.font()
    data = reviews.modules["components"]

    def broken(*args, **kwargs):
        raise RuntimeError("owned review source read failure")

    monkeypatch.setattr(data, "source_values", broken)
    dialog = getattr(reviews.module(path), klass)()
    assert not dialog._snapshot_valid and dialog.package is None
    assert "owned review source read failure" in dialog.last_error
    assert not dialog.rows and not dialog.mix
    dialog.close_button.clicked.emit()
    assert dialog.deleted and not dialog._connections


def test_readonly_tail_full_interpolation_paint_and_fault_release_cached_geometry(
    reviews,
):
    reviews.font()
    dialog = reviews.module("Masters/Interpolation Preview").Interpolation()
    dialog.view.paintEvent(None)
    assert dialog.view.error is None, dialog.view.error
    assert dialog.view._paint_error == ""
    assert sum(name == "drawPath" for name, _ in reviews.painter.calls) == 3
    assert sum(name == "drawPoint" for name, _ in reviews.painter.calls) == 4

    def broken(painter):
        raise RuntimeError("owned interpolation paint failure")

    dialog.view.paint = broken
    dialog.view.paintEvent(None)
    assert "owned interpolation paint failure" in dialog.view._paint_error
    assert not dialog._snapshot_valid and dialog.package is None
    assert (
        not dialog.mix
        and not dialog.view.a
        and not dialog.view.b
        and not dialog.view.mix
    )
    assert reviews.painter.ended


@pytest.mark.parametrize("path,klass", TOOLS)
def test_readonly_tail_cached_result_corruption_cannot_be_silently_replaced(
    reviews, path, klass
):
    reviews.font()
    dialog = getattr(reviews.module(path), klass)()
    dialog.mix[0][1] = (999, 999, True)
    dialog.slider.setValue(25)
    assert not dialog._snapshot_valid and dialog.package is None
    assert not dialog.rows and not dialog.mix
    assert "results changed" in dialog.last_error.lower()


def test_readonly_tail_blocked_slider_change_is_refused_before_cached_paint(reviews):
    reviews.font()
    dialog = reviews.module("Masters/Interpolation Preview").Interpolation()
    dialog.slider.blockSignals(True)
    dialog.slider.setValue(30)
    dialog.view.paintEvent(None)
    assert not dialog._snapshot_valid and dialog.package is None
    assert not dialog.mix and not dialog.view.mix
    assert "options changed without refresh" in dialog.view._paint_error


def test_readonly_tail_complete_menu_exists():
    assert (ROOT / "Scripts/Masters/Interpolation Preview.py").is_file()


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
