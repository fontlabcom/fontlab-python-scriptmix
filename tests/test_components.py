# this_file: tests/test_components.py
# SPDX-License-Identifier: Apache-2.0
"""Component Audit and Interpolation Doctor on owned fonts and offscreen Qt."""

import importlib.util
from types import SimpleNamespace as NS

import pytest
from conftest import app_module_name, app_source_path, register_app_module
from test_inspectors import Check, Combo
from test_masters import Item, MasterWidget, doctor, master_font, masters, studio_host  # noqa: F401
from test_proof import Box, Signal


class ComponentWidget(MasterWidget):
    """Native-shaped tree/table/scroll/completion controls used by originals."""

    def __init__(self, *args):
        super().__init__(*args)
        self.cellClicked = Signal()
        self.hidden = {}

    def setText(self, value):
        self.text = value
        if not self.blocked:
            self.textChanged.emit()

    def addTopLevelItem(self, item):
        self.children.append(item)

    def setColumnCount(self, value):
        self.columnCount = value

    def setHeaderLabels(self, values):
        self.headers = values

    def setRowHidden(self, row, value):
        self.hidden[row] = value

    def viewport(self):
        return self

    def resizeEvent(self, event):
        pass


class ComponentItem(Item):
    def __init__(self, values):
        self.texts = (
            dict(enumerate(values)) if isinstance(values, list) else {0: values}
        )
        self.children, self.bold = [], False

    def addChild(self, child):
        self.children.append(child)


class Rect(Box):
    def x(self):
        return self.left()

    def y(self):
        return self.top()

    def width(self):
        return self.values[2]

    def height(self):
        return self.values[3]

    def united(self, other):
        return self


@pytest.fixture
def components(masters, monkeypatch, app_sources):  # noqa: F811
    qt = masters.qt
    for name in [
        "QTableWidget",
        "QTreeWidget",
        "QScrollArea",
        "QCompleter",
        "QLineEdit",
        "QWidget",
        "QDialog",
    ]:
        setattr(qt.QtGui, name, ComponentWidget)
    qt.QtGui.QComboBox = Combo
    qt.QtGui.QCheckBox = Check
    qt.QtGui.QTableWidgetItem = qt.QtGui.QTreeWidgetItem = ComponentItem
    qt.QtGui.QAbstractItemView.SelectRows = (
        qt.QtGui.QAbstractItemView.SingleSelection
    ) = 1
    qt.QtCore.Qt.CaseInsensitive = qt.QtCore.Qt.MatchContains = 1
    qt.QtCore.QRectF = Rect
    native = masters.modules["scripting"]._native("fontlab")
    native.MainWindow = lambda: NS(palette=NS(color=lambda *a: qt.QtGui.QColor()))
    masters.state.activated = []
    for name in [
        "_names_dialog",
        "_proof_dialog",
        "_proof_views",
        "inspectors",
        "components",
        "_components_views",
        "_components_dialog",
    ]:
        spec = importlib.util.spec_from_file_location(
            app_module_name(name), app_source_path(app_sources, name)
        )
        module = importlib.util.module_from_spec(spec)
        register_app_module(monkeypatch, name, module)
        spec.loader.exec_module(module)
        masters.modules[name] = module
    api = masters.modules["components"]
    api.glyph_path = lambda layer: NS(boundingRect=lambda: Rect(0, 0, 100, 100))
    qt.QtGui.QPainterPath = lambda: NS(boundingRect=lambda: Rect(0, 0, 0, 0))
    painter = masters.painter

    class Painter:
        Antialiasing = 1

        def __new__(cls, owner):
            return painter

    qt.QtGui.QPainter = Painter
    qt.QtGui.QFontMetrics = lambda font: NS(width=lambda text: len(text) * 6)

    oldfont = masters.font

    def font():
        package, layers = oldfont()
        add_components(package, layers)
        package.activateGlyph = masters.state.activated.append
        masters.state.selected.update({0, 1, 2})
        masters.state.fallback = masters.state.glyphs[1]
        return package, layers

    masters.font = font
    return masters


def add_components(package, layers):
    for rows in layers.values():
        for layer in rows.values():
            for shape in layer.shapes:
                shape.getContours = lambda shape=shape: shape.contours
                for contour in shape.contours:
                    contour.closed = True

    def transform(x=0):
        return NS(
            isIdentity=lambda: True,
            m11=lambda: 1,
            m12=lambda: 0,
            m21=lambda: 0,
            m22=lambda: 1,
            dx=lambda: x,
            dy=lambda: 0,
        )

    for master in package.masters:
        # O references H twice, n has different lists across masters.
        for name, bases in [
            ("O", ["H", "H"]),
            ("n", ["H"] if master == "Bold" else ["O"]),
        ]:
            for base in bases:
                layers[name][master].shapes.append(
                    NS(
                        isComponent=True,
                        shapeData=NS(componentGlyph=base),
                        transform=transform(1.25),
                        contours=[],
                        getContours=list,
                    )
                )


@pytest.fixture(params=["MissingBasesPanel", "CompositesPanel", "WhereUsedPanel"])
def audit(request, studio_host, monkeypatch):  # noqa: F811
    from fontlabapp import fontui
    from fontlabapp.studios._kerning import Tool
    from fontlabapp.studios.component_audit import (
        _shared,
        composites,
        missing_bases,
        where_used,
    )

    package, layers = master_font()
    add_components(package, layers)
    studio_host.package = package
    shell = fontui.app_shell(
        "Component Audit", "tglyph", package=lambda: studio_host.package
    )
    studio_host.qt.owned.append(shell)
    tool = Tool(shell, "Component Audit")
    selected, copied, activated = [], [], []
    tool.select = lambda names: selected.append(list(names))
    package.activateGlyph = activated.append
    backends = _shared.backends()
    monkeypatch.setattr(_shared, "backends", lambda: backends)
    monkeypatch.setattr(backends, "update_all", lambda: None)
    monkeypatch.setattr(
        backends.inspect, "font_glyph_names", lambda: [g.name for g in package.glyphs]
    )
    monkeypatch.setattr(backends.inspect, "current_name", lambda: "H")
    monkeypatch.setattr(composites, "clipboard", copied.append)
    panels = (
        missing_bases.MissingBasesPanel,
        composites.CompositesPanel,
        where_used.WhereUsedPanel,
    )
    cls = next(item for item in panels if item.__name__ == request.param)
    panel = cls(tool)
    studio_host.qt.owned.append(panel.widget)
    return NS(
        panel=panel,
        host=studio_host,
        package=package,
        layers=layers,
        selected=selected,
        copied=copied,
        activated=activated,
        api=backends.inspect,
    )


def test_no_font_and_close(audit):
    panel = audit.panel
    audit.host.package = None
    panel.tool.reload()
    assert panel.subtitle.text() == "Open a font first."
    assert panel.package is None and not panel.grid.rows
    panel.tool.shell.close()
    assert panel.tool.shell.closed


def test_component_audit_rows_and_controls(audit, monkeypatch):
    panel = audit.panel
    panel.tool.reload()
    assert panel.package is audit.package and panel.masters == ["Bold", "Light"]
    if hasattr(panel, "affected"):
        assert panel.result == {} and not panel.select_button.isEnabled()
        with monkeypatch.context() as patch:
            patch.setattr(audit.api, "has_layer", lambda pkg, name, master: name != "H")
            panel.refresh()
            assert list(panel.result) == ["H"] and len(panel.result["H"]) == 5
            assert len(panel.grid.rows) == 6 and panel.affected() == ["O", "n"]
            panel.select_button.click()
            assert audit.selected == [["O", "n"]]
        panel.refresh()
        assert panel.result == {} and not panel.grid.rows
    elif hasattr(panel, "copy_csv"):
        assert len(panel.rows) == 4 and len(panel.visible_rows()) == 2
        panel.scope.setCurrentIndex(1)
        panel.filter.setText("H + H")
        assert len(panel.visible_rows()) == 2
        panel.copy_button.click()
        assert audit.copied == [audit.api.to_csv(panel.visible_rows())]
        assert len(audit.copied[0].splitlines()) == 3
        panel.action(lambda: panel.open_glyph("O"))()
        assert audit.activated == [audit.package.findName("O")]
    else:
        assert panel.result == {
            "H": {"O": [("Bold", False), ("Light", False)], "n": [("Bold", False)]},
            "O": {"n": [("Light", False)]},
        }
        panel.search.setText("H")
        assert panel.rows == ["O", "n"]
        panel.row_chosen("O", "Bold")
        panel.select_button.click()
        assert audit.selected == [["O"], ["O", "n"]]
        panel.search.setText("unknown")
        assert not panel.rows and "No glyph" in panel.status.text()
    assert audit.package.master == "Bold", "Read-only tools must never switch master"


@pytest.mark.parametrize(
    "change",
    [
        "font",
        "closed",
        "master",
        "master_order",
        "membership",
        "component",
        "offset",
        "counts",
        "final_order",
    ],
)
def test_stale_actions_refuse_and_clear_all_results(audit, monkeypatch, change):
    package, layers = audit.package, audit.layers
    panel = audit.panel
    panel.tool.reload()
    assert panel.package is package, panel.tool.status
    if change == "font":
        audit.host.package = NS(id=999, isNull=False)
    elif change == "closed":
        audit.host.package = None
    elif change == "master":
        package.master = "Light"
    elif change == "master_order":
        package.masters.reverse()
    elif change == "membership":
        package.glyphs.reverse()
    elif change == "component":
        layers["O"]["Bold"].shapes[1].shapeData.componentGlyph = "n"
    elif change == "offset":
        layers["O"]["Bold"].shapes[1].transform.dx = lambda: 1.26
    elif change == "counts":
        layers["O"]["Bold"].shapes[0].contours.append(NS())
    elif change == "final_order":
        original = panel.scan

        def mutate(api):
            result = original(api)
            package.glyphs.reverse()
            return result

        monkeypatch.setattr(panel, "scan", mutate)
    if hasattr(panel, "affected"):
        panel.action(panel.select_affected)()
    elif hasattr(panel, "copy_csv"):
        panel.copy_button.click()
    else:
        panel.search.setText("O")
    assert panel.tool.status.startswith("Component Audit:")
    assert panel.result is None and panel.package is None and not panel.grid.rows
    assert not audit.selected and not audit.copied and not audit.activated


@pytest.mark.parametrize(
    "stage",
    ["binding", "id", "masters", "master", "font_glyph_names", "source_values", "scan"],
)
def test_failed_read_leaves_no_results_and_diagnoses_error(audit, monkeypatch, stage):
    panel = audit.panel
    panel.tool.reload()

    def fail(*args):
        raise RuntimeError("injected read failure")

    if stage == "binding":
        monkeypatch.setattr(panel.tool.shell, "package", fail)
    elif stage in {"id", "masters", "master"}:

        class Fault:
            def __getattr__(self, name):
                return fail() if name == stage else getattr(audit.package, name)

        audit.host.package = Fault()
    elif stage == "scan":
        monkeypatch.setattr(panel, "scan", fail)
    else:
        monkeypatch.setattr(audit.api, stage, fail)
    panel.tool.reload()
    assert "injected read failure" in panel.tool.status
    assert not panel.grid.rows and panel.package is None and panel.result is None
    panel.tool.shell.close()
    assert panel.tool.shell.closed


def test_component_order_checks_duplicates_filters_and_rechecks_after_read(
    doctor,  # noqa: F811
    monkeypatch,
):
    from fontlabapp.studios.interpolation_doctor import model

    tab = doctor.tab
    tab.check_box.setCurrentIndex(2)
    for master in doctor.package.masters:
        for glyph, bases in [("O", "HH"), ("n", "H" if master == "Bold" else "O")]:
            for base in bases:
                doctor.layers[glyph][master].shapes.append(
                    NS(isComponent=True, shapeData=NS(componentGlyph=base))
                )
    found = tab.run_check()
    assert found.flagged == ["n"] and found.records[0][0] == "n"
    assert [values[4] for g, m, values in found.records if g == "O" and m] == [
        "H + H"
    ] * 2
    tab.only_bad.setChecked(True)
    assert [g for g, m, values in tab.run_check().records] == ["n"] * 3
    assert tab.activate(tab.table.proxy.index(0, 0)) == ["n"]
    original = model.component_lists

    def read(glyph, names):
        rows = original(glyph, names)
        if glyph.name == "n":
            doctor.layers["n"]["Bold"].shapes[-1].shapeData.componentGlyph = "O"
        return rows

    monkeypatch.setattr(model, "component_lists", read)
    tab.run_check()
    with pytest.raises(ValueError, match="changed"):
        tab.select_bad()
    assert not tab.records and doctor.selected == ["n"]


@pytest.mark.parametrize("kind", [1, 2])
def test_compatibility_empty_selection_stays_empty_with_current_glyph(doctor, kind):  # noqa: F811
    tab = doctor.tab
    tab.check_box.setCurrentIndex(kind)
    tab.whole_font.setChecked(False)
    tab.studio._selection = list
    tab.use_selection()
    assert not tab.names()
    with pytest.raises(ValueError, match="Choose glyphs"):
        tab.run_check()
    assert not tab.records
