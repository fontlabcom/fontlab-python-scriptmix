# this_file: tests/test_masters.py
"""Masters checks on the studio tabs and their shared App views."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from _fgpackage_support import fg_package
from _wp03_studio_support import studio_host  # noqa: F401
from conftest import (
    app_module_name,
    app_source_path,
    menu_bytes,
    original_source,
    register_app_module,
)
from test_proof import Box, Color, Signal, Widget
from test_proof import load as proof_load

ROOT = Path(__file__).parents[1]
TOOLS = [
    ("Overview", "Overview"),
    ("Width Chart", "WidthChart"),
    ("Glyph Weight Chart", "WeightChart"),
    ("Compatibility Check", "Compatibility"),
]


class MasterWidget(Widget):
    def __init__(self, *args):
        super().__init__(*args)
        self.cells, self.rowCount, self.columnCount, self.children = {}, 0, 0, []
        self.cellDoubleClicked = Signal()
        self.palette = NS(color=lambda *a: MasterColor(), setColor=lambda *a: None)

    def horizontalHeader(self):
        return self

    def verticalHeader(self):
        return self

    def header(self):
        return self

    def setRowCount(self, n):
        self.rowCount = n
        if not n:
            self.cells.clear()

    def setColumnCount(self, n):
        self.columnCount = n

    def setHorizontalHeaderLabels(self, labels):
        self.headers = list(labels)
        self.columnCount = len(labels)

    def setItem(self, row, column, item):
        self.cells[row, column] = item

    def item(self, row, column):
        return self.cells[row, column]

    def clearSpans(self):
        pass

    def clear(self):
        self.children.clear()

    def setItemText(self, i, value):
        self.items[i] = value

    @property
    def rect(self):
        return Box(0, 0, self.width, self.height)


class MasterColor(Color):
    def hsvHue(self):
        return 200

    def hsvSaturation(self):
        return 180

    def value(self):
        return 200

    def setHsv(self, *args):
        pass


class Item:
    def __init__(self, parent):
        self.texts, self.children, self.bold = {}, [], False
        if isinstance(parent, str):
            self.texts[0] = parent
        else:
            parent.children.append(self)

    def setText(self, *args):
        column, text = args if len(args) == 2 else (0, args[0])
        self.texts[column] = text

    def text(self):
        return self.texts.get(0, "")

    def font(self, *args):
        return NS(setBold=lambda value: setattr(self, "bold", value))

    def __getattr__(self, name):
        if name.startswith("set"):
            return lambda *a: None
        raise AttributeError(name)


class Point:
    def __init__(self, x, y):
        self._x, self._y = x, y

    def x(self):
        return self._x

    def y(self):
        return self._y


@pytest.fixture
def masters(monkeypatch, app_sources):
    base = proof_load.__wrapped__(monkeypatch, app_sources)
    qt = base.qt
    for name in [
        "QDialog",
        "QWidget",
        "QVBoxLayout",
        "QHBoxLayout",
        "QGridLayout",
        "QLabel",
        "QPushButton",
        "QComboBox",
        "QTableWidget",
        "QTreeWidget",
    ]:
        setattr(qt.QtGui, name, MasterWidget)
    qt.QtGui.QColor = MasterColor
    qt.QtGui.QTableWidgetItem = qt.QtGui.QTreeWidgetItem = Item
    qt.QtGui.QAbstractItemView = NS(NoEditTriggers=0, NoSelection=0)
    qt.QtGui.QHeaderView = NS(Stretch=0, ResizeToContents=1)
    qt.QtGui.QPalette = NS(
        Text=1, WindowText=2, Base=3, Active=4, Link=5, Inactive=6, ButtonText=7
    )
    qt.QtGui.QFont = lambda value: NS(
        pointSizeF=lambda: 12, setPointSizeF=lambda v: None, setBold=lambda v: None
    )
    qt.QtGui.QPen = lambda *a: NS(setWidthF=lambda v: None)
    qt.QtCore.QPointF = Point
    qt.QtCore.Qt.AlignHCenter = 64
    qt.QtCore.Qt.NoPen = 0
    base.painter.font = lambda: NS(pointSizeF=lambda: 12)
    base.painter.boundingRect = lambda *a: NS(width=lambda: 60)
    base.modules["scripting"]._native("fontlab").UpdateAll = lambda: None
    fl = base.modules["scripting"]._native("FL").fl
    fl.Unselect = base.state.selected.clear
    fl.Select = lambda i: base.state.selected.add(i)
    # Reload existing shared UI bases under the richer native-shaped Qt controls.
    for name in [
        "_names_dialog",
        "_proof_dialog",
        "_proof_views",
        "masters",
        "_masters_dialog",
        "_masters_views",
    ]:
        spec = importlib.util.spec_from_file_location(
            app_module_name(name), app_source_path(app_sources, name)
        )
        module = importlib.util.module_from_spec(spec)
        register_app_module(monkeypatch, name, module)
        spec.loader.exec_module(module)
        base.modules[name] = module

    def font():
        package, layers = master_font()
        base.state.glyphs[:] = package.glyphs
        base.modules["scripting"]._native("fontlab").FontMetrics = lambda p, m: NS(
            ascender=800, capsHeight=700, xHeight=500, descender=-200
        )
        base.state.package = package
        base.state.selected.update({0, 1, 2})
        return package, layers

    base.font = font
    return base


def master_font():
    layers = {}
    for name in ["H", "O", "n"]:
        layers[name] = {}
        for master, size in [("Bold", 20), ("Light", 10)]:
            pts = [(0, 0), (size, 0), (size, size), (0, size)]
            contour = NS(
                closed=True,
                nodes=lambda pts=pts: [NS(x=x, y=y, isOn=lambda: True) for x, y in pts],
            )
            shape = NS(
                isComponent=False,
                contours=[contour],
                transform=NS(isIdentity=lambda: True),
            )
            layers[name][master] = NS(
                isNull=False,
                autoLayer=False,
                advanceWidth=size * 10,
                shapes=[shape],
                anchors=[NS(name="top")],
            )
    glyphs = {
        name: NS(name=name, isNull=False, unicodes=[ord(name)], findLayer=rows.get)
        for name, rows in layers.items()
    }

    package = NS(
        id=7,
        glyphs=list(glyphs.values()),
        isNull=False,
        masters=["Bold", "Light"],
        master="Bold",
        axes=[NS(shortName="Weight", tag="wght", name="Weight")],
        findName=glyphs.get,
        fgPackage=fg_package(glyphs, lambda: package.glyphs),
        location=lambda m: {"Weight": 0 if m == "Light" else 1},
    )
    for glyph_id, glyph in enumerate(glyphs.values()):
        glyph.id = glyph_id
        glyph.package = package  # a real flGlyph knows its owner package
    package.setMaster = lambda name, *a: setattr(package, "master", name)
    package.italicAngle_value = -10
    return package, layers


@pytest.fixture
def doctor(studio_host, monkeypatch):  # noqa: F811
    from fontlabapp import fontui
    from fontlabapp.studios.interpolation_doctor.session import Doctor
    from fontlabapp.studios.interpolation_doctor.tabs import CheckTab

    package, layers = master_font()
    studio_host.package = package
    shell = fontui.app_shell(
        "Interpolation Doctor", "tglyph", package=lambda: studio_host.package
    )
    studio_host.qt.owned.append(shell)
    selected = []
    studio = Doctor(
        shell,
        selection=lambda: [g.name for g in package.glyphs],
        select=lambda pkg, names: selected.extend(names) or names,
    )
    monkeypatch.setattr(studio.audit, "selected_slots", lambda deadline: None)
    tab = CheckTab(studio)
    studio.reload()
    tab.use_selection()
    return NS(
        tab=tab, package=package, layers=layers, selected=selected, host=studio_host
    )


@pytest.mark.parametrize("kind", [0, 1, 2])
@pytest.mark.parametrize(
    "change",
    [
        "font",
        "closed",
        "master",
        "append",
        "delete",
        "reorder",
        "structure",
        "membership",
    ],
)
def test_check_refuses_stale_selection(doctor, kind, change):
    tab, package = doctor.tab, doctor.package
    tab.check_box.setCurrentIndex(kind)
    tab.whole_font.setChecked(True)
    layer = doctor.layers["H"]["Bold"]
    layer.anchors = []
    base = NS(componentGlyph="O")
    layer.shapes.append(NS(isComponent=True, shapeData=base))
    assert tab.run_check().flagged == ["H"]
    if change == "font":
        doctor.host.package = NS(id=8)
        package.findName = lambda name: pytest.fail("Read a stale glyph")
    elif change == "closed":
        doctor.host.package = None
    elif change == "master":
        package.master = "Light"
    elif change == "append":
        package.masters.append("New")
    elif change == "delete":
        package.masters.pop()
    elif change == "reorder":
        package.masters.reverse()
    elif change == "membership":
        package.glyphs.reverse()
    else:
        layer.anchors = [NS(name="new")]
        base.componentGlyph = "n"
    with pytest.raises(ValueError):
        tab.select_bad()
    assert not doctor.selected and not tab.records and tab.found is None


@pytest.mark.parametrize("change", ["insert", "delete", "reorder"])
def test_whole_font_membership_requires_recheck(doctor, change):
    tab, package = doctor.tab, doctor.package
    doctor.layers["H"]["Bold"].anchors = []
    tab.whole_font.setChecked(True)
    tab.run_check()
    if change == "insert":
        package.glyphs.append(NS(id=8, name="New", findLayer=lambda master: None))
    elif change == "delete":
        package.glyphs.pop()
    else:
        package.glyphs.reverse()
    package.findName = {g.name: g for g in package.glyphs}.get
    with pytest.raises(ValueError, match="changed"):
        tab.select_bad()
    assert not doctor.selected
    found = tab.run_check()
    assert [g for g, m, _ in found.records if m is None] == [
        g.name for g in package.glyphs
    ]
    assert tab.select_bad() == found.flagged


def test_compatibility_whole_font_auto_and_missing_rows(doctor):
    tab = doctor.tab
    doctor.layers["O"]["Light"].autoLayer = True
    doctor.layers["n"].pop("Light")
    tab.targets.load(["H"])
    assert not tab.run_check().flagged
    tab.whole_font.setChecked(True)
    found = tab.run_check()
    assert found.flagged == ["n"]
    rows = {(g, m): values for g, m, values in found.records}
    assert rows["O", "Light"][1] == "auto layer · not compared"
    assert "missing layer" in rows["n", None][-1]


def test_overview_restores_current_and_rechecks_before_switch(studio_host, monkeypatch):  # noqa: F811
    from fontlabapp import fontui
    from fontlabapp.masters.inspect import model
    from fontlabapp.studios._kerning import Tool
    from fontlabapp.studios.vertical_metrics import overview

    package, _ = master_font()
    native = NS(
        FontMetrics=lambda pkg, name: NS(
            ascender=800, capsHeight=700, xHeight=500, descender=-200
        ),
        UpdateAll=lambda: None,
    )
    monkeypatch.setattr(overview, "fontlab", native)
    monkeypatch.setattr(model, "_native", lambda name: native)
    shell = fontui.app_shell("Vertical Metrics", "tmetrics", package=lambda: package)
    studio_host.qt.owned.append(shell)
    tool = Tool(shell, "Vertical Metrics")
    panel = overview.OverviewPanel(tool)
    tool.reload()
    assert package.master == "Bold" and panel.view.rowCount() == 2, tool.status
    assert "(current)" in panel.view.item(0, 0).text()
    package.italicAngle_value = -11
    with pytest.raises(ValueError, match="changed"):
        panel.make_current(1, 0)
    assert package.master == "Bold"
    panel.refresh()
    panel.view.cellDoubleClicked.emit(1, 0)
    assert package.master == "Light"


@pytest.mark.parametrize("ink,limit", [(False, 12), (True, 10)])
def test_original_glyph_limits_and_missing_layer_values(
    studio_host, ink, limit, monkeypatch  # noqa: F811
):
    from fontlabapp import fontui
    from fontlabapp.studios._kerning import Tool
    from fontlabapp.studios._kerning_app import bind_actions, capture_source
    from fontlabapp.studios.advance_widths.chart import ChartPanel

    package, layers = master_font()
    names = [f"g{i}" for i in range(limit + 2)]
    package.findName = {
        name: NS(name=name, isNull=False, findLayer=layers["H"].get) for name in names
    }.get
    studio_host.package = package
    shell = fontui.app_shell(
        "Advance Widths",
        "tmetrics",
        package=capture_source(lambda: studio_host.package),
    )
    studio_host.qt.owned.append(shell)
    tool = Tool(shell, "Advance Widths")
    tool.selected_names = lambda: names
    panel = ChartPanel(tool)
    shell.add_tab(NS(title="Chart", build=lambda owner: panel.widget))
    bind_actions(shell, tool)
    tool.reload()
    panel.ink.setChecked(ink)
    assert list(panel.data) == names[:limit], panel.subtitle.text()
    assert panel.data["g0"] == ([100, 400] if ink else [("Light", 100), ("Bold", 200)])
    layers["H"].pop("Light")
    panel.refresh()
    assert panel.data["g0"] == ([0, 400] if ink else [("Light", None), ("Bold", 200)])
    assert f"first {limit} glyphs shown" in panel.status.text()
    chart = panel.bars if ink else panel.chart
    for changed in (NS(id=99), None):
        studio_host.package = changed
        chart.grab()
        assert "original font" in chart.paint_error and not panel.data
        studio_host.package = package
        shell.refresh_button.click()
        chart.grab()
        assert panel.data and not chart.paint_error

    def fail(painter):
        raise RuntimeError("persistent failure")

    updates = []
    with monkeypatch.context() as broken:
        broken.setattr(chart, "draw", fail)
        broken.setattr(chart, "update", lambda: updates.append(True))
        for _ in range(5):
            chart.grab()
        assert len(updates) == 1, "Failed paints must not keep scheduling more paints"
        assert not panel.data and "persistent failure" in panel.status.text()
    shell.refresh_button.click()
    chart.grab()
    assert panel.data and not chart.paint_error
    released = []
    chart.destroyed.connect(lambda: released.append(True))
    shell.close_button.click()
    assert shell._close_complete and not shell.connections
    qt = studio_host.qt.QtCore
    qt.QCoreApplication.sendPostedEvents(None, qt.QEvent.DeferredDelete)
    assert released == [True]


@pytest.mark.parametrize(
    "title,klass",
    [("Width Chart", "WidthChart"), ("Glyph Weight Chart", "WeightChart")],
)
@pytest.mark.parametrize(
    "failure", ["none", "draw", "hook", "end", "inactive", "create"]
)
def test_actual_original_chart_draws_lines_bars_and_contains_failures(
    masters, title, klass, failure
):
    masters.font()
    views = masters.modules["_masters_views"]
    chart = views.LineChart() if klass == "WidthChart" else views.BarChart()
    chart.masters = ["Light", "Bold"]
    chart.series = chart.groups = [("H", [100, 200])]
    masters.qt.QtGui.QPainter.Antialiasing = 1
    if failure in ["draw", "hook"]:
        chart.draw = lambda p: (_ for _ in ()).throw(RuntimeError("draw failed"))
    if failure == "hook":
        chart.report = lambda text: (_ for _ in ()).throw(RuntimeError("hook failed"))
    if failure == "end":
        masters.painter.end = lambda: (_ for _ in ()).throw(RuntimeError("end failed"))
    if failure == "inactive":
        masters.painter.isActive = lambda: False
    if failure == "create":
        masters.qt.QtGui.QPainter = lambda owner: (_ for _ in ()).throw(
            RuntimeError("create failed")
        )
    chart.paintEvent(None)
    if failure == "none":
        assert not chart._paint_error, chart._paint_error
        commands = [name for name, args in masters.painter.calls]
        assert (
            "drawEllipse" if title == "Width Chart" else "drawRoundedRect"
        ) in commands
        assert "drawText" in commands and commands[-1] == "end"
    else:
        assert (
            "not active" if failure == "inactive" else failure
        ) in chart._paint_error
        if failure not in ["create", "end", "inactive"]:
            assert masters.painter.calls[-1][0] == "end"


def test_external_original_defaults_and_signals_when_requested_then_match(request):
    import ast

    source_root = request.config.getoption("--original-source-root")
    if source_root is None:
        pytest.skip("Original source-byte audit requires --original-source-root")
    for title, klass in TOOLS:
        filename = f"masters_{title.lower().replace(' ', '_')}.py"
        original = (
            "fontlab-python-examples/_old/part4/fontlab-samples/samples/" + filename
        )
        before = ast.parse(original_source(source_root, original).read_text())
        after = ast.parse(menu_bytes(ROOT, f"Scripts/Masters/{title}.py"))

        def constants(tree):
            return {
                n.targets[0].id: ast.literal_eval(n.value)
                for n in tree.body
                if isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name)
                and not isinstance(n.value, ast.Attribute)
                and n.targets[0].id
                in {"TITLE", "KEY", "METRICS", "STEPS", "MAX_GLYPHS", "MAX_SERIES"}
            }

        assert constants(before) == constants(after)

        def connections(tree, klass=klass):
            c = next(
                n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == klass
            )
            return [
                ast.dump(n, include_attributes=False)
                for n in ast.walk(c)
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == "_connect"
            ]

        assert connections(before) == connections(after)


@pytest.mark.parametrize(
    "values",
    [
        (494, 713),
        (499, 713),
        (-713, -494),
        (-713, 494),
        (500, 500),
        (1e300, 1e300),
        (1e300, 1.4e300),
    ],
)
def test_fix2_actual_line_commands_keep_every_data_point_inside_axis(masters, values):
    import math

    chart = masters.modules["_masters_views"].LineChart()
    chart.masters = ["Light", "Bold"]
    chart.series = [("O", list(values))]
    masters.qt.QtGui.QPainter.Antialiasing = 1
    chart.paintEvent(None)
    assert not chart._paint_error, chart._paint_error
    points = [args[0] for name, args in masters.painter.calls if name == "drawEllipse"]
    assert len(points) == len(values)
    assert all(
        math.isfinite(p.y()) and 18 <= p.y() <= chart.height - 34 for p in points
    ), "Actual data points fall outside the drawn axis"


@pytest.mark.parametrize(
    "values",
    [
        (499, 713),
        (499, 625),
        (0, 713),
        (0, 0),
        (500, 500),
        (1e300, 1e300),
        (1e300, 1.4e300),
    ],
)
def test_fix2_actual_bar_commands_keep_every_data_bar_inside_axis(masters, values):
    import math

    chart = masters.modules["_masters_views"].BarChart()
    chart.masters = ["Light", "Bold"]
    chart.groups = [("O", list(values))]
    masters.qt.QtGui.QPainter.Antialiasing = 1
    chart.paintEvent(None)
    assert not chart._paint_error, chart._paint_error
    rectangles = [
        args[0] for name, args in masters.painter.calls if name == "drawRoundedRect"
    ][len(chart.masters) :]
    assert len(rectangles) == len(values)
    assert all(
        math.isfinite(r.top()) and 34 <= r.top() <= r.bottom() <= chart.height - 30
        for r in rectangles
    ), "Actual data bars extend above the drawn axis"
