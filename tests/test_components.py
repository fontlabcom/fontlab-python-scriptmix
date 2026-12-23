# this_file: tests/test_components.py
# SPDX-License-Identifier: Apache-2.0
"""Complete component menus on owned Qt-shaped controls."""

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from conftest import app_module_name, app_source_path, register_app_module
from test_inspectors import Check, Combo
from test_masters import Item, MasterWidget, masters  # noqa: F401
from test_proof import Box, Signal

ROOT = Path(__file__).parents[1]
TOOLS = [
    ("Compatibility", "Compatibility"),
    ("Missing Bases", "MissingBases"),
    ("Report", "ComponentsReport"),
    ("Where Used", "WhereUsed"),
]


@pytest.mark.parametrize("title,klass", TOOLS)
def test_complete_component_menu_exists(title, klass):
    assert (ROOT / "Scripts/Components" / (title + ".py")).is_file()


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

    def module(title):
        spec = importlib.util.spec_from_file_location(
            title, ROOT / "Scripts/Components" / (title + ".py")
        )
        result = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(result)
        return result

    masters.module = module
    oldfont = masters.font

    def font():
        package, layers = oldfont()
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
        package.activateGlyph = masters.state.activated.append
        masters.state.selected.update({0, 1, 2})
        masters.state.fallback = masters.state.glyphs[1]
        return package, layers

    masters.font = font
    return masters


@pytest.mark.parametrize("title,klass", TOOLS)
def test_full_no_font_constructor_and_owned_close(
    components, monkeypatch, title, klass
):
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)
    module = components.module(title)
    dialog = module.main()
    assert isinstance(dialog, getattr(module, klass))
    assert hasattr(dialog, "status") and hasattr(dialog, "close_button")
    assert dialog.subtitle.text == "Open a font first." and dialog.last_error is None
    assert not dialog._snapshot_valid
    connections = list(dialog._connections)
    dialog.close_button.clicked.emit()
    assert dialog.deleted and not dialog._connections and sys._fontlab_samples == {}
    assert all(slot not in signal.slots for signal, slot in connections)


@pytest.mark.parametrize("title,klass", TOOLS)
def test_complete_original_rows_trees_and_controls(components, title, klass):
    package, _layers = components.font()
    dialog = getattr(components.module(title), klass)()
    assert dialog.last_error is None, dialog.last_error
    assert dialog._snapshot_valid and dialog.masters == ["Bold", "Light"]
    if klass == "Compatibility":
        assert dialog.rows == [
            ("O", {"Bold": ["H", "H"], "Light": ["H", "H"]}),
            ("n", {"Bold": ["H"], "Light": ["O"]}),
        ]
        assert dialog.mismatches() == ["n"] and dialog.shown[0][0] == "n"
        dialog.only_bad.setChecked(True)
        assert len(dialog.shown) == 1 and dialog.table.rowCount == 1
        dialog.open_row(0)
        assert components.state.selected == {2}
        dialog.scope.setCurrentIndex(1)
        assert len(dialog.rows) == 2
    elif klass == "MissingBases":
        assert dialog.groups == {} and not dialog.select_button.enabled

        def predicate(name, master):
            return name != "H"

        dialog.rescan(exists=predicate)
        assert list(dialog.groups) == ["H"]
        assert len(dialog.groups["H"]) == 5 and len(dialog.tree.children) == 1
        assert dialog.affected() == ["O", "n"] and dialog._exists is predicate
        dialog.select_affected()
        assert components.state.selected == {1, 2}
        assert dialog._exists is predicate, (
            "Action guards must retain the simulation oracle"
        )
        dialog.rescan()
        assert dialog.groups == {} and dialog._exists is None
    elif klass == "ComponentsReport":
        assert len(dialog.rows) == 4 and len(dialog.visible_rows()) == 2
        dialog.scope.setCurrentIndex(1)
        dialog.filter.setText("H + H")
        assert len(dialog.visible_rows()) == 2
        assert len(dialog.csv_text().splitlines()) == 3
        dialog.copy_csv()
        assert components.state.copied == [dialog.csv_text()]
        dialog.open_glyph(0)
        assert components.state.activated == [package.findName("O")]
    else:
        assert dialog.index == {
            "H": {"O": [("Bold", False), ("Light", False)], "n": [("Bold", False)]},
            "O": {"n": [("Light", False)]},
        }
        dialog.search.setText("H")
        assert dialog.rows == ["O", "n"]
        dialog.pick(0)
        assert components.state.selected == {1}
        dialog.select_all()
        assert components.state.selected == {1, 2}
        dialog.search.setText("unknown")
        assert not dialog.rows and "No glyph" in dialog.status.text
    assert package.master == "Bold", "Read-only tools must never switch master"


def trigger(dialog, klass):
    if klass == "Compatibility":
        dialog.open_row(0)
    elif klass == "MissingBases":
        dialog.select_affected()
    elif klass == "ComponentsReport":
        dialog.copy_csv()
    else:
        dialog.select_all()


@pytest.mark.parametrize("title,klass", TOOLS)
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
    ],
)
def test_stale_actions_refuse_and_clear_all_results(components, title, klass, change):
    package, layers = components.font()
    dialog = getattr(components.module(title), klass)()
    assert dialog.last_error is None, dialog.last_error
    if change == "font":
        components.state.package = NS(id=999, isNull=False)
    elif change == "closed":
        components.state.package = None
    elif change == "master":
        package.master = "Light"
    elif change == "master_order":
        package.masters.reverse()
    elif change == "membership":
        components.state.glyphs.reverse()
    elif change == "component":
        layers["O"]["Bold"].shapes[1].shapeData.componentGlyph = "n"
    elif change == "offset":
        layers["O"]["Bold"].shapes[1].transform.dx = lambda: 1.26
    elif change == "counts":
        layers["O"]["Bold"].shapes[0].contours.append(NS())
    selected = set(components.state.selected)
    with pytest.raises(ValueError):
        trigger(dialog, klass)
    assert not dialog._snapshot_valid and dialog.package is None
    assert (
        not dialog.rows
        and not dialog.groups
        and not dialog.counts
        and dialog._exists is None
    )
    assert components.state.selected == selected and not components.state.copied


@pytest.mark.parametrize("title,klass", TOOLS)
@pytest.mark.parametrize(
    "stage", ["binding", "identity", "masters", "master", "names", "scan"]
)
def test_initial_read_failures_leave_all_controls_diagnosed_and_closable(
    components, monkeypatch, title, klass, stage
):
    package, _layers = components.font()
    module = components.module(title)
    api = components.modules["components"]
    components.modules["_components_dialog"]

    def fail(*a, **kw):
        raise RuntimeError("injected opening read")

    if stage == "binding":
        monkeypatch.setattr(
            components.modules["_proof_dialog"], "current_package", fail
        )
    elif stage == "identity":

        class Fault:
            isNull = False

            @property
            def id(self):
                return fail()

        components.state.package = Fault()
    elif stage in {"masters", "master"}:

        class Fault:
            def __getattr__(self, name):
                if name == stage:
                    return fail()
                return getattr(package, name)

        components.state.package = Fault()
    elif stage == "names":
        monkeypatch.setattr(api, "font_glyph_names", fail)
    else:
        monkeypatch.setattr(api, "source_values", fail)
    dialog = getattr(module, klass)()
    assert dialog.last_error and "injected opening read" in dialog.status.text
    assert hasattr(dialog, "status") and hasattr(dialog, "close_button")
    assert not dialog.rows and not dialog.groups and not dialog.counts
    dialog.close_button.clicked.emit()
    assert dialog.deleted and not dialog._connections


def test_membership_rechecked_after_final_source_read(components, monkeypatch):
    _package, _layers = components.font()
    dialog = components.module("Report").ComponentsReport()
    original = dialog.check_results

    def mutate():
        original()
        components.state.glyphs.reverse()

    monkeypatch.setattr(dialog, "check_results", mutate)
    with pytest.raises(ValueError, match="order changed"):
        dialog.copy_csv()
    assert not dialog.rows and not components.state.copied


@pytest.mark.parametrize("title,klass", TOOLS)
def test_guarded_action_failure_is_diagnosed_and_close_disconnects(
    components, title, klass
):
    package, _layers = components.font()
    dialog = getattr(components.module(title), klass)()
    package.master = "Light"
    if klass == "Compatibility":
        dialog.only_bad.setChecked(True)
    elif klass == "MissingBases":
        dialog.select_button.clicked.emit()
    elif klass == "ComponentsReport":
        dialog.copy_button.clicked.emit()
    else:
        dialog.search.setText("H")
    assert dialog.last_error and not dialog._snapshot_valid
    connections = list(dialog._connections)
    dialog.close_button.clicked.emit()
    assert dialog.deleted and all(
        slot not in signal.slots for signal, slot in connections
    )


def test_explicit_rescan_preserves_domain_and_clears_simulation_on_failure(components):
    package, _layers = components.font()
    dialog = components.module("Missing Bases").MissingBases()

    def predicate(name, master):
        return False

    dialog.rescan(exists=predicate)
    assert dialog._exists is predicate and dialog.groups
    package.master = "Light"
    with pytest.raises(ValueError):
        dialog.select_affected()
    assert dialog._exists is None
    with pytest.raises(ValueError, match="Masters changed"):
        dialog.rescan(exists=predicate)
    assert not dialog.groups and dialog._exists is None


def test_scan_rechecks_source_and_domain_after_last_native_reads(
    components, monkeypatch
):
    _package, layers = components.font()
    dialog = components.module("Compatibility").Compatibility()
    original = components.modules["components"].component_lists

    def read(*args):
        rows = original(*args)
        layers["O"]["Bold"].shapes[1].transform.dx = lambda: 2.25
        return rows

    sys.modules.get("Compatibility")
    # Menu helper aliases are deliberately independent of the API namespace.
    dialog.rescan.__wrapped__.__globals__["component_lists"] = read
    with pytest.raises(ValueError, match="changed during scan"):
        dialog.rescan()
    assert not dialog.rows and not dialog._snapshot_valid


@pytest.mark.parametrize(
    "title,klass,alias",
    [
        ("Compatibility", "Compatibility", "component_lists"),
        ("Missing Bases", "MissingBases", "missing"),
        ("Report", "ComponentsReport", "report"),
        ("Where Used", "WhereUsed", "usage_index"),
    ],
)
def test_original_scan_helper_alias_faults_are_contained_after_controls(
    components, monkeypatch, title, klass, alias
):
    components.font()
    module = components.module(title)

    def fail(*args, **kwargs):
        raise RuntimeError("original helper failed")

    monkeypatch.setattr(module, alias, fail)
    dialog = getattr(module, klass)()
    assert dialog.last_error == "RuntimeError: original helper failed"
    assert (
        not dialog.rows and not dialog.counts and not dialog.groups and not dialog.index
    )
    dialog.close_button.clicked.emit()
    assert dialog.deleted and not dialog._connections


def test_compatibility_empty_selection_stays_empty_with_current_glyph(components):
    components.font()
    components.state.selected.clear()
    assert components.state.fallback.name == "O"
    dialog = components.module("Compatibility").Compatibility()
    assert dialog.last_error is None
    assert dialog.selection == []
    assert dialog.scope.items[1] == "Selected glyphs (0)"
    dialog.scope.setCurrentIndex(1)
    assert dialog.rows == [] and dialog.shown == []


class FalseyNativeGlyph:
    """Measured native current glyph: valid/name-present, but bool returns false."""

    name = "A"
    isNull = False

    def __bool__(self):
        return False


def test_compatibility_falsey_current_A_keeps_empty_selection(components):
    package, _layers = components.font()
    base = package.findName("H")
    base.name = "A"
    lookup = package.findName
    package.findName = lambda name: base if name == "A" else lookup(name)
    components.state.selected.clear()
    components.state.fallback = FalseyNativeGlyph()
    assert (
        not bool(components.state.fallback)
        and components.state.fallback.isNull is False
    )
    compatibility = components.module("Compatibility").Compatibility()
    assert compatibility.selection == []
    compatibility.scope.setCurrentIndex(1)
    assert compatibility.rows == []
