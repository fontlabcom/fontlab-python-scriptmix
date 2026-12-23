# this_file: tests/test_anchors.py
# SPDX-License-Identifier: Apache-2.0
"""Check the anchor panels and Interpolation Doctor."""

import importlib.util
from types import SimpleNamespace as NS

import pytest
from conftest import app_module_name, app_source_path, register_app_module
from test_components import (  # noqa: F401
    ComponentItem,
    ComponentWidget,
    components,
)
from test_inspectors import Combo, master_view_geometry
from test_issue122_S5 import anchor_world  # noqa: F401
from test_masters import doctor, masters, studio_host  # noqa: F401
from test_proof import Signal

PANELS = ("OverlaysTab", "MarkPreviewPanel")


class AnchorCombo(Combo):
    def addItems(self, values):
        for value in values:
            self.addItem(value)

    def findText(self, value):
        return self.items.index(value) if value in self.items else -1


class AnchorTree(ComponentWidget):
    def __init__(self, *args):
        super().__init__(*args)
        self.itemDoubleClicked = Signal()

    def topLevelItem(self, index):
        return self.children[index]


class AnchorItem(ComponentItem):
    def setData(self, column, role, value):
        self.value = value

    def data(self, column, role):
        return self.value

    def childCount(self):
        return len(self.children)

    def child(self, index):
        return self.children[index]


def test_compatibility_shows_every_master_and_preserves_captured_scope(doctor):  # noqa: F811
    tab = doctor.tab
    tab.check_box.setCurrentIndex(1)
    doctor.layers["n"]["Light"].anchors.append(NS(name="bottom"))
    found = tab.run_check()
    assert found.flagged == ["n"]
    assert [m for name, m, _ in found.records if name == "n"] == [None, "Bold", "Light"]
    assert found.records[1][-1][-1] == "missing: bottom"
    tab.only_bad.setChecked(True)
    assert len(tab.run_check().records) == 3
    assert tab.activate(tab.table.proxy.index(0, 0)) == ["n"]
    tab.whole_font.setChecked(False)
    tab.studio._selection = lambda: ["O"]
    doctor.layers["H"]["Light"].anchors.append(NS(name="probe"))
    with pytest.raises(ValueError, match="changed"):
        tab.select_bad()
    assert tab.run_check().flagged == ["H", "n"]
    tab.use_selection()
    assert not tab.run_check().flagged


@pytest.fixture
def anchors(components, monkeypatch, app_sources):  # noqa: F811 - imported pytest fixture
    qt = components.qt
    qt.QtGui.QGridLayout = ComponentWidget
    qt.QtGui.QComboBox = AnchorCombo
    qt.QtGui.QTreeWidget = AnchorTree
    qt.QtGui.QTreeWidgetItem = AnchorItem
    qt.QtCore.Qt.UserRole = 256
    qt.QtCore.Qt.AlignHCenter = 4
    qt.QtCore.Qt.AlignTop = 32
    qt.QtCore.QLineF = lambda *args: args
    master_view_geometry(qt, monkeypatch)
    for name in ["anchors", "_anchors_views", "_anchors_dialog"]:
        spec = importlib.util.spec_from_file_location(
            app_module_name(name), app_source_path(app_sources, name)
        )
        module = importlib.util.module_from_spec(spec)
        register_app_module(monkeypatch, name, module)
        spec.loader.exec_module(module)
        components.modules[name] = module
    previous_font = components.font

    def font():
        package, layers = previous_font()
        for master in package.masters:
            for name, points in [
                ("H", [("top", 100, 700)]),
                ("O", [("_top", 20, 30)]),
                (
                    "n",
                    [("top", 200, 600)]
                    + ([("bottom", 0, 0)] if master == "Light" else []),
                ),
            ]:
                layers[name][master].anchors = [
                    NS(name=name, point=NS(x=lambda x=x: x, y=lambda y=y: y))
                    for name, x, y in points
                ]
        return package, layers

    components.font = font
    return components


@pytest.fixture
def preview_font(world, monkeypatch):
    from fontlabapp.anchors.inspect import model

    for name, pin in (
        ("H", ("top", 100, 700)),
        ("O", ("_top", 20, 30)),
        ("n", ("top", 200, 600)),
    ):
        world.glyph(name, anchors={m: [pin] for m in world.masters})
    monkeypatch.setattr(model, "font_glyph_names", lambda: list(world.glyphs))
    return world


@pytest.mark.parametrize("kind", PANELS)
def test_no_font_then_close_releases_signals(world, kind):
    world.no_font = True
    panel = world.panel(kind)
    note = panel.write_note if kind == "OverlaysTab" else panel.subtitle
    assert "font" in note.text().lower()
    assert world.shell.connections
    world.shell.close()
    assert world.shell.closed and not world.shell.connections and not world.events


def test_cloud_switches_name_and_redraws_every_master(preview_font):
    world = preview_font
    panel = world.panel("OverlaysTab")
    panel.show_cloud()
    assert [(m, p) for m, _, p in panel.cloud_view.panels] == [
        (m, [("H", 100, 700), ("n", 200, 600)]) for m in world.masters
    ], world.shell.status.text()
    panel.anchor.setCurrentText("_top")
    assert [p for _, _, p in panel.cloud_view.panels] == [[("O", 20, 30)]] * 2
    assert not world.events


def test_mark_switches_base_and_recalculates_both_offsets(preview_font):
    panel = preview_font.panel("MarkPreviewPanel")
    assert panel.selected_pair() == ("H", "O", "top"), panel.subtitle.text()
    assert panel.offsets == {"Light": (80, 670), "Bold": (80, 670)}
    panel.base.setCurrentText("n")
    assert panel.offsets == {"Light": (180, 570), "Bold": (180, 570)}
    assert len(panel.view.panels) == 2 and not preview_font.events


@pytest.mark.parametrize("kind", PANELS)
@pytest.mark.parametrize(
    "change",
    [
        "font",
        "closed",
        "master",
        "master_order",
        "membership",
        "anchor",
        "width",
        "selector",
    ],
)
def test_stale_selector_or_source_clears_the_drawing(preview_font, kind, change):
    world = preview_font
    panel = world.panel(kind)
    cloud = kind == "OverlaysTab"
    if cloud:
        panel.show_cloud()
    view = panel.cloud_view if cloud else panel.view
    selector = panel.anchor if cloud else panel.base
    assert view.panels, world.shell.status.text()
    if change == "font":
        world.package.id += 1
    elif change == "closed":
        world.no_font = True
    elif change == "master":
        world.package.master = "Bold"
    elif change == "master_order":
        world.package.masters.reverse()
    elif change == "membership":
        del world.glyphs["H"]
    elif change == "anchor":
        world.layer("H").anchors[0]._point = (100.01, 700)
    elif change == "width":
        world.layer("H").advanceWidth += 0.01
    else:
        selector.blockSignals(True)
        selector.setCurrentIndex(1)
        selector.blockSignals(False)
    if cloud and change in ("membership", "anchor", "width"):
        # A repaint draws the copied outlines; only Refresh reads the font again.
        shown = list(view.panels)
        view.before_draw()
        assert view.panels == shown
        panel.refresh()
        assert "Anchor cloud changed" in panel.summary.text()
    else:
        with pytest.raises(ValueError):
            view.before_draw()
    assert not view.panels
    selector.setCurrentIndex(1)
    selector.setCurrentIndex(0)
    assert not view.panels and not world.events
    if cloud:
        assert not panel.records and not panel.clouds and panel.cloud_source is None
    else:
        assert not panel.offsets and panel.source is None


def inspector(anchors, kind):
    """Exercise App's shared read and painter guards directly, without a launcher."""
    key = (
        "anchors_cloud_view"
        if kind == "OverlaysTab"
        else "anchors_mark_attachment_preview"
    )
    d = anchors.modules["_anchors_dialog"].AnchorsDialog(None, kind, key)
    d.status = anchors.qt.QtGui.QLabel()
    d.name, d.base, d.mark, d.family = (AnchorCombo() for _ in range(4))
    return d


@pytest.mark.parametrize("kind", PANELS)
@pytest.mark.parametrize(
    "stage", ["binding", "identity", "masters", "master", "names", "selection", "scan"]
)
def test_anchor_initial_faults_keep_complete_diagnosed_close(
    anchors, monkeypatch, kind, stage
):
    package, _layers = anchors.font()

    def fail(*args, **kwargs):
        raise RuntimeError("injected anchor read")

    api = anchors.modules["anchors"]
    if stage == "binding":
        monkeypatch.setattr(anchors.modules["_proof_dialog"], "current_package", fail)
    elif stage in {"identity", "masters", "master"}:
        field = "id" if stage == "identity" else stage

        class Fault:
            def __getattr__(self, name):
                return fail() if name == field else getattr(package, name)

        anchors.state.package = Fault()
    elif stage == "names":
        monkeypatch.setattr(anchors.modules["components"], "font_glyph_names", fail)
    elif stage == "selection":
        name = "selected_glyphs" if kind == "OverlaysTab" else "selected_names"
        monkeypatch.setattr(api, name, fail)
    else:
        name = "anchor_names" if kind == "OverlaysTab" else "classify"
        monkeypatch.setattr(api, name, fail)
    dialog = inspector(anchors, kind)
    dialog.refresh = dialog.pair_changed = dialog.prepare_initial
    dialog.initial_refresh()
    assert dialog.last_error and "injected anchor read" in dialog.status.text
    assert not dialog._snapshot_valid and dialog.package is None
    assert (
        not dialog.rows
        and not dialog.points
        and not dialog.offsets
        and not dialog.glyphs
    )
    dialog.close()
    assert dialog.deleted and not dialog._connections


@pytest.mark.parametrize("kind", PANELS)
@pytest.mark.parametrize("mode", ["inactive", "end_false", "end_raises", "hook_raises"])
def test_anchor_painter_terminal_failure_is_contained_and_empty_updates_settle(
    anchors, monkeypatch, kind, mode
):
    anchors.font()
    dialog = inspector(anchors, kind)
    dialog.prepare_initial()
    views = anchors.modules["_anchors_views"]
    dialog.view = views.CloudView() if kind == "OverlaysTab" else views.AttachmentView()
    dialog.view.on_error = dialog.view.failure_cleanup = dialog.paint_failed
    dialog.view.set_panels(
        [("Light", [], [])]
        if kind == "OverlaysTab"
        else [
            (
                "Light",
                anchors.modules["anchors"].glyph_path(
                    dialog.package.findName("H").findLayer("Light")
                ),
                None,
                None,
                500,
                "No match",
            )
        ]
    )
    dialog.view.paintEvent(None)
    assert dialog.view.error is None and anchors.painter.ended
    view, painter = dialog.view, anchors.painter
    updates = []
    view.update = lambda: updates.append(1)
    if mode == "inactive":
        monkeypatch.setattr(painter, "isActive", lambda: False)
    else:
        original_end = painter.end

        def end():
            original_end()
            if mode in {"end_raises", "hook_raises"}:
                raise RuntimeError("terminal end failed")
            return False

        monkeypatch.setattr(painter, "end", end)
        if mode == "hook_raises":

            def hook(text):
                raise RuntimeError("diagnostic hook failed")

            view.on_error = hook
    view.paintEvent(None)
    assert view.error is not None and painter.ended
    assert not view.panels and not dialog._snapshot_valid and dialog.package is None
    assert dialog.last_error and "Error:" in dialog.status.text
    for _ in range(5):
        view.paintEvent(None)
    assert len(updates) == 1, "Empty failed paints must not replenish the event queue"
    dialog.close()
    assert view.before_draw is view.on_error is view.failure_cleanup is None


def test_anchor_falsey_current_fallback(anchors):
    anchors.font()
    anchors.state.selected.clear()

    class Current:
        name = "H"

        def __bool__(self):
            return False

    anchors.state.fallback = Current()
    cloud = inspector(anchors, "OverlaysTab")
    cloud.prepare_initial()
    assert cloud.selection == ["H"] and anchors.modules["anchors"].cloud(
        cloud.glyphs, "Bold", "top"
    ) == [("H", 100, 700)]
    preview = inspector(anchors, "MarkPreviewPanel")
    preview.prepare_initial()
    assert preview.base.currentText == "H"
