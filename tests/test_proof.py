# this_file: tests/test_proof.py
"""Portable tests of the actual Proof menu interfaces and shared outlines."""

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace as NS
from typing import ClassVar

import pytest
from conftest import (
    app_module_name,
    app_namespace,
    app_source_path,
    original_source,
    register_app_module,
)

ROOT = Path(__file__).parents[1]


def test_actual_proof_completion_runs_existing_full_cleanup(load, monkeypatch):
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)
    module = load.module("Glyph Grid")
    dialog = module.main()
    dialog.finished.emit()
    assert dialog.deleted and not dialog._connections, (
        "Completion must run the full owned Close path"
    )
    assert dialog.package is None and dialog._bound_id is None, (
        "Release captured source bindings"
    )
    assert not sys._fontlab_samples, "Remove only the completed owner"


@pytest.mark.parametrize("title", ["Glyph Grid", "Proof Studio"])
def test_requested_proof_menu_exists(title):
    assert (ROOT / "Scripts/Proof" / (title + ".py")).is_file(), (
        "Complete Proof menu missing"
    )


class Signal:
    def __init__(self):
        self.slots = []

    def connect(self, slot):
        self.slots.append(slot)

    def disconnect(self, slot):
        self.slots.remove(slot)

    def emit(self):
        for slot in list(self.slots):
            slot()


class Widget:
    """Owned PythonQt-shaped controls, executing the real menu constructors/slots."""

    instances: ClassVar[list] = []

    _window_flags = 0

    def windowFlags(self) -> int:
        return self._window_flags

    def setWindowFlags(self, flags: int) -> None:
        self._window_flags = flags

    def __init__(self, *args):
        self.instances.append(self)
        self.text = args[0] if args and isinstance(args[0], str) else ""
        self.value, self.currentIndex, self.width, self.height = 0, 0, 720, 600
        self.items, self.enabled, self.closed, self.deleted = [], True, False, False
        self.range, self.readonly, self.blocked = None, False, False
        self.font = NS(
            pointSizeF=lambda: 12, setPointSizeF=lambda n: None, setBold=lambda b: None
        )
        self.palette = NS(color=lambda role: Color(), setColor=lambda *a: None)
        for name in [
            "clicked",
            "textChanged",
            "valueChanged",
            "currentIndexChanged",
            "finished",
            "destroyed",
        ]:
            setattr(self, name, Signal())

    def __getattr__(self, name):
        if name.startswith("set") or name in [
            "addWidget",
            "addLayout",
            "addStretch",
            "update",
            "show",
            "raise_",
        ]:
            return lambda *args: None
        raise AttributeError(name)

    @property
    def currentText(self):
        return self.items[self.currentIndex] if self.items else ""

    def addItem(self, value):
        self.items.append(value)

    def setCurrentIndex(self, value):
        self.currentIndex = value
        if not self.blocked:
            self.currentIndexChanged.emit()

    def blockSignals(self, value):
        previous, self.blocked = self.blocked, value
        return previous

    def clear(self):
        self.items, self.currentIndex, self.text = [], 0, ""
        if not self.blocked:
            self.currentIndexChanged.emit()

    def setText(self, value):
        self.text = value
        self.textChanged.emit()

    def setPlainText(self, value):
        self.text = value

    def setValue(self, value):
        self.value = value
        self.valueChanged.emit()

    def setRange(self, low, high):
        self.range = (low, high)

    def setReadOnly(self, value):
        self.readonly = value

    def setEnabled(self, value):
        self.enabled = value

    def resize(self, width, height):
        self.width, self.height = width, height

    def close(self):
        self.closed = True
        self.closeEvent(None)

    def closeEvent(self, event):
        pass

    def deleteLater(self):
        self.deleted = True


class Color:
    HexArgb = 1

    def __init__(self, *args):
        pass

    def setAlpha(self, value):
        pass

    def name(self, *args):
        return "#202020"


class Box:
    def __init__(self, *values):
        self.values = values

    def left(self):
        return self.values[0]

    def top(self):
        return self.values[1]

    def right(self):
        return self.values[0] + self.values[2]

    def bottom(self):
        return self.values[1] + self.values[3]


class Painter:
    Antialiasing = 1

    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        return lambda *args: self.calls.append((name, args))


@pytest.fixture
def load(monkeypatch, app_sources):
    monkeypatch.setattr(Widget, "instances", [])
    state = NS(package=None, glyphs=[], selected=set(), fallback=None, copied=[])
    frame = NS(inherits=lambda name: name == "YFrameWindow")
    tab = NS(inherits=lambda name: name == "QTabWidget", parentWidget=lambda: frame)
    stack = NS(inherits=lambda name: name == "QStackedWidget", parentWidget=lambda: tab)
    state.font_panel = NS(
        inherits=lambda name: name == "FontWindow", parentWidget=lambda: stack
    )
    native = NS(
        flWorkspace=NS(
            instance=lambda: NS(
                currentPackage=state.package, activeFontPanel=state.font_panel
            )
        ),
        CurrentFont=lambda: NS(glyphs=state.glyphs) if state.package else None,
        CurrentGlyph=lambda: state.fallback,
        MainWindow=lambda: None,
    )
    fl = NS(font=state.glyphs, Selected=lambda i: i in state.selected)
    gui = NS(
        **{
            name: Widget
            for name in [
                "QDialog",
                "QWidget",
                "QVBoxLayout",
                "QHBoxLayout",
                "QGridLayout",
                "QLabel",
                "QLineEdit",
                "QSlider",
                "QComboBox",
                "QSpinBox",
                "QPlainTextEdit",
                "QPushButton",
                "QScrollArea",
            ]
        }
    )
    gui.QColor = Color
    gui.QPalette = NS(Text=1, WindowText=2, Base=3)
    gui.QFrame = NS(NoFrame=0)
    gui.QBrush = lambda *args: args
    gui.QPen = lambda *args: args
    gui.QApplication = NS(clipboard=lambda: NS(setText=state.copied.append))
    painter = Painter()
    gui.QPainter = lambda owner: painter
    core = NS(
        Qt=NS(
            WindowStaysOnTopHint=0x40000,
            Horizontal=1,
            AlignCenter=2,
            AlignRight=4,
            AlignVCenter=8,
            AlignLeft=16,
            AlignBottom=32,
            ScrollBarAlwaysOff=0,
        ),
        QRectF=Box,
        QPointF=lambda *args: args,
    )
    qt = NS(QtCore=core, QtGui=gui)
    natives = {"fontlab": native, "PythonQt": qt, "FL": NS(fl=fl)}
    monkeypatch.setattr("fontlabapp._native", natives.__getitem__)
    monkeypatch.setitem(
        sys.modules, "fly.ap.ui", importlib.import_module("fontlabapp.ui")
    )
    # Load clear_canvas before registering child test modules under this package.
    importlib.import_module("fontlabapp.proof.inspect")
    modules = {}
    for name in [
        "scripting",
        "proof",
        "_names_dialog",
        "_proof_dialog",
        "_proof_views",
    ]:
        spec = importlib.util.spec_from_file_location(
            app_module_name(name), app_source_path(app_sources, name)
        )
        module = importlib.util.module_from_spec(spec)
        register_app_module(monkeypatch, name, module)
        spec.loader.exec_module(module)
        modules[name] = module
    api = modules["scripting"]
    monkeypatch.setitem(
        sys.modules, "fly", NS(ap=app_namespace(fontlab=native, scripting=api), qt=qt)
    )
    monkeypatch.setitem(sys.modules, "fly.ap.core.scripting", api)

    def module(title):
        spec = importlib.util.spec_from_file_location(
            title,
            ROOT / "tests/_glyph_grid_proof_panel.py"
            if title == "Glyph Grid"  # the shared ProofDialog behaviour
            else ROOT / "Scripts/Proof" / (title + ".py"),
        )
        result = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(result)
        return result

    def font():
        widths = {"A": (500, 700), "space": (200, 250), "alternate": (300, 450)}
        glyphs = {}
        for name, advances in widths.items():
            glyphs[name] = NS(
                name=name,
                isNull=False,
                unicodes={"A": [65], "space": [32], "alternate": []}[name],
                findLayer=lambda master, a=advances: NS(
                    isNull=False,
                    path=NS(
                        isEmpty=lambda: False,
                        boundingRect=lambda: Box(-40, -300, 900, 1400),
                    ),
                    advanceWidth=a[["Light", "Bold"].index(master)],
                ),
            )
        state.glyphs[:] = list(glyphs.values())
        state.package = NS(
            id=7,
            isNull=False,
            masters=["Light", "Bold"],
            master="Bold",
            upm=1000,
            ascender_value=800,
            descender_value=-200,
            findName=glyphs.get,
        )
        modules["proof"].layer_path = lambda layer: layer.path
        return state.package

    return NS(
        module=module, state=state, modules=modules, qt=qt, painter=painter, font=font
    )


def test_actual_constructor_preserves_no_font_controls_owned_close_and_registry(
    load, monkeypatch
):
    module = load.module("Glyph Grid")
    dialog = module.GlyphGrid()
    assert "Open a font" in dialog.subtitle.text
    assert dialog._connections, "Original controls must connect guarded real callbacks"
    monkeypatch.setattr(sys, "_fontlab_samples", {module.KEY: dialog}, raising=False)
    dialog.close_button.clicked.emit()
    assert not dialog._connections and dialog.deleted and dialog.closed
    assert sys._fontlab_samples == {}
    assert dialog.grid.on_error is None and dialog.grid.before_draw is None


def test_grid_selection_font_order_fallback_zoom_reload_and_common_frame(load):
    load.font()
    load.state.selected = {2, 0}
    module = load.module("Glyph Grid")
    dialog = module.GlyphGrid()
    assert [g.name for g in dialog.glyphs] == ["A", "alternate"]
    assert dialog.masters == ["Light", "Bold"]
    assert dialog.zoom.range == (48, 240) and dialog.zoom.value == 110
    assert dialog.grid.frame == (-300, 1100)
    assert [r[2] for r in dialog.grid.cells[0][1]] == [500, 700]
    dialog.zoom.setValue(70)
    assert dialog.grid.cell == 70 and dialog.zoom_label.text == "70 px"
    load.state.selected = set()
    load.state.fallback = load.state.glyphs[1]
    dialog.reload_button.clicked.emit()
    assert [g.name for g in dialog.glyphs] == ["space"]
    load.state.fallback = None
    dialog.reload_button.clicked.emit()
    assert dialog.grid.cells == [] and "Select glyphs" in dialog.subtitle.text


@pytest.fixture
def grid_panel(offscreen_panel, monkeypatch):
    """Glyph Grid over real Qt with an owned two-master selection."""

    def layer(width):
        return NS(isNull=False, advanceWidth=width)

    def glyph(name, layers):
        return NS(name=name, findLayer=layers.get)

    package = NS(id=7, masters=["Light", "Bold"])
    state = NS(
        package=package,
        glyphs=[
            glyph("A", {"Light": layer(500), "Bold": layer(700)}),
            glyph("space", {"Light": layer(250)}),
        ],
    )
    dialog = offscreen_panel("Proof/Glyph Grid.py")
    module = sys.modules["_panel_under_test"]
    # The preview needs a Fontport font; the live check covers it.
    monkeypatch.setattr(module.GlyphGrid, "font", property(lambda self: None))

    def current(ident=None):
        found = state.package
        if ident is not None and (found is None or found.id != ident):
            return None
        return found

    monkeypatch.setattr(module, "current_package", current)
    monkeypatch.setattr(module, "selected_glyphs", lambda font: list(state.glyphs))
    return NS(dialog=dialog, state=state, module=module)


def table_rows(table):
    return [
        [table.item(row, column).text() for column in range(table.columnCount())]
        for row in range(table.rowCount())
    ]


def test_grid_help_and_empty_state_without_a_font(offscreen_panel):
    from fly.ap.ui import missing_help

    dialog = offscreen_panel("Proof/Glyph Grid.py")
    assert missing_help(dialog.widget) == []
    assert dialog.reload_button.text() == "Refresh"
    assert dialog.reload_button.isDefault() and dialog.table.isHidden()
    dialog.reload_button.click()
    assert "Open a font" in dialog.subtitle.text() and not dialog.cells
    assert sys._fontlab_samples[sys.modules["_panel_under_test"].KEY] is dialog
    dialog.close_button.click()
    assert dialog.closed and not dialog._connections and not sys._fontlab_samples


def test_grid_reload_reads_selection_order_widths_and_missing_layers(grid_panel):
    dialog = grid_panel.dialog
    dialog.reload_button.click()
    assert table_rows(dialog.table) == [["A", "500", "700"], ["space", "250", "–"]]
    assert dialog.masters == ["Light", "Bold"] and dialog.status.text() == "4 cells"


def test_grid_preview_reads_the_new_font_after_reload(grid_panel, monkeypatch):
    dialog, state = grid_panel.dialog, grid_panel.state
    shown = []

    class Preview:
        font = "first"

        def set_lines(self, lines):
            shown.append((self.font, len(list(lines))))

        def set_font(self, font):
            self.font = font

        def close(self):
            pass

    fonts = ["first"]
    monkeypatch.setattr(
        grid_panel.module.GlyphGrid, "font", property(lambda self: fonts[-1])
    )
    dialog.preview = Preview()
    dialog.reload_button.click()
    state.package, fonts[:] = NS(id=8, masters=["Light", "Bold"]), ["second"]
    dialog.reload_button.click()
    assert shown[-1] == ("second", 2), shown
    dialog.preview = None


def test_grid_refuses_a_switched_font_until_reload_rebinds_it(grid_panel):
    dialog, state = grid_panel.dialog, grid_panel.state
    dialog.reload_button.click()
    state.package = NS(id=8, masters=["Light"])
    with pytest.raises(ValueError, match="original font"):
        dialog.refresh()
    assert not dialog.cells and dialog.table.rowCount() == 0
    dialog.reload_button.click()
    assert dialog._bound_id == 8 and dialog.table.columnCount() == 2
    state.package, state.glyphs = None, []
    dialog.reload_button.click()
    assert not dialog.cells and "Open a font" in dialog.subtitle.text()


@pytest.fixture
def studio_tab(offscreen_panel, monkeypatch):
    from fontlabapp.proof.inspect import model
    from fontlabapp.proof.inspect.views import MasterRows, WaterfallView
    from fontlabapp.studios.proof_studio.generators import Facts, generators
    from fontlabapp.studios.proof_studio.session import Studio
    from fontlabapp.studios.proof_studio.tabs import GeneratorTab
    from PySide6.QtWidgets import QLabel

    for view in (MasterRows, WaterfallView):
        monkeypatch.setattr(view, "width", property(view.width))
    monkeypatch.setattr(model, "layer_path", lambda layer: layer.path)
    widths = {"A": (500, 700), "alternate": (300, 450)}
    masters = ("Light", "Bold")

    def glyph(name):
        return NS(
            isNull=False,
            findLayer=lambda master: NS(
                isNull=False,
                path=object(),
                advanceWidth=widths[name][masters.index(master)],
            ),
        )

    state = NS(
        package=NS(
            id=7,
            masters=masters,
            master="Bold",
            upm=1000,
            descender_value=-200,
            ascender_value=800,
            findName=glyph,
        ),
        copied=[],
    )
    status = QLabel()
    shell = NS(status=status, set_status=status.setText)
    state.facts = Facts({65: "A"}, frozenset(widths), masters, "Bold")
    studio = Studio(shell, package=lambda: state.package, facts=lambda: state.facts)
    tabs = []

    def build(key):
        (generator,) = (g for g in generators() if g.key == key)
        tab = GeneratorTab(
            studio,
            generator.tab,
            generators=(generator,),
            clipboard=state.copied.append,
        )
        tabs.append(tab)
        return tab

    state.studio = studio
    state.build = build
    yield state
    for tab in tabs:
        tab.close()
        for view in tab.canvases.values():
            assert view.before_draw is None and view.on_error is None
        tab.widget.close()


def settle(tab):
    """Let the 250 ms pause after the last typed character pass."""
    assert tab.timer.isActive() and tab.timer.interval() == 250
    tab.timer.stop()
    tab.timer.timeout.emit()


def test_text_masters_use_exact_advances_slash_slots_and_size_controls(studio_tab):
    tab = studio_tab.build("text-by-master")
    fields = tab.inputs["text-by-master"]
    view = tab.canvases["text-by-master"]
    assert fields["text"].text() == "Hamburgefonstiv"
    size = fields["size"]
    assert (size.minimum(), size.maximum(), size.value()) == (12, 160, 48)
    fields["text"].setText("AA/alternate Ł")
    settle(tab)
    assert [(m, w) for m, _, w in view.rows] == [("Light", 1800), ("Bold", 2350)], (
        tab.status
    )
    assert view.rows[0][1][-1] == (None, 500)
    size.setValue(28)
    settle(tab)
    assert view.px_size == 28 and studio_tab.package.master == "Bold"


def test_waterfall_master_missing_boxes_sizes_and_advance_only_line(studio_tab):
    tab = studio_tab.build("waterfall")
    fields = tab.inputs["waterfall"]
    view = tab.canvases["waterfall"]
    assert fields["master"].currentText() == "Bold"
    assert fields["text"].text() == "Hamburgefonstiv 0123"
    assert fields["sizes"].text() == "10 12 14 18 24 32 48 64 96"
    fields["text"].setText("AA/alternate Ł")
    settle(tab)
    assert tab.proof.canvas[0] == ("A", "A", "alternate", None)
    assert view.width_units == 2350
    fields["master"].setCurrentIndex(0)
    assert view.width_units == 1800
    fields["sizes"].setText("4 16, 400 nan 401 3")
    settle(tab)
    assert view.sizes == [4, 16, 400]
    assert studio_tab.package.master == "Bold"


def test_word_finder_exact_filters_case_controls_and_host_free_copy(studio_tab):
    from dataclasses import replace

    studio_tab.facts = replace(
        studio_tab.facts, cmap={i: chr(i) for i in [*range(65, 91), *range(97, 123)]}
    )
    tab = studio_tab.build("word-finder")
    fields = tab.inputs["word-finder"]
    for key, default in [("min_len", 3), ("max_len", 12)]:
        spin = fields[key]
        assert (spin.minimum(), spin.maximum(), spin.value()) == (1, 20, default)
    assert tab.text.isReadOnly()
    fields["must"].setText("z")
    settle(tab)
    words = tab.text.toPlainText().split()
    assert words and all("z" in word for word in words)
    fields["must"].setText("")
    fields["only"].setText("hamburgefonstiv")
    settle(tab)
    words = tab.text.toPlainText().split()
    assert len(words) > 5 and all(set(w) <= set("hamburgefonstiv") for w in words)
    tab.choice.setCurrentIndex(2)
    assert tab.text.toPlainText() == " ".join(words).upper()
    tab.copy()
    assert studio_tab.copied == [tab.text.toPlainText()]
    fields["min_len"].setValue(20)
    fields["max_len"].setValue(1)
    settle(tab)
    assert not tab.text.toPlainText() and tab.copy() is None
    assert len(studio_tab.copied) == 1


@pytest.mark.parametrize("key", ["text-by-master", "waterfall", "word-finder"])
@pytest.mark.parametrize("closed", [False, True])
def test_refresh_rejects_switched_or_closed_font_before_read(studio_tab, key, closed):
    tab = studio_tab.build(key)
    studio_tab.package.findName = lambda name: pytest.fail("Dereferenced stale font")
    studio_tab.package = None if closed else NS(id=8)
    tab.studio.facts = lambda: pytest.fail("Read stale font")
    tab.regenerate()
    assert "font changed" in tab.status
    assert tab.proof is None and tab.copy() is None and not studio_tab.copied
    if key in tab.canvases:
        view = tab.canvases[key]
        assert not getattr(view, "rows", []) and not getattr(view, "run", [])


@pytest.mark.parametrize("closed", [False, True])
def test_actual_refresh_callback_rejects_switched_closed_before_wrapper_read(
    load, closed
):
    package = load.font()
    load.state.selected = {0}
    dialog = load.module("Glyph Grid").GlyphGrid()
    load.state.package = None if closed else NS(id=8, isNull=False)
    # Any dereference of a stale wrapper must fail this test independently.
    package.findName = lambda name: pytest.fail("Dereferenced stale font")
    dialog.zoom.setValue(24)
    assert "original font" in dialog.slot_error
    assert not dialog._snapshot_valid
    assert not dialog.grid.cells
    assert load.state.copied == []


def test_grid_explicit_reload_rebinds_font_or_clears_for_no_font(load):
    load.font()
    load.state.selected = {0}
    dialog = load.module("Glyph Grid").GlyphGrid()
    second = load.font()
    second.id = 9
    dialog.reload_button.clicked.emit()
    assert dialog.package is second and dialog._bound_id == 9 and dialog.grid.cells
    load.state.package = None
    load.state.glyphs.clear()
    dialog.reload_button.clicked.emit()
    assert dialog.package is None and dialog.grid.cells == []
    assert "Open a font" in dialog.subtitle.text


def test_partial_outline_scan_failure_clears_existing_preview_and_can_retry(studio_tab):
    tab = studio_tab.build("text-by-master")
    view = tab.canvases["text-by-master"]
    tab.inputs["text-by-master"]["text"].setText("A")
    settle(tab)
    assert view.rows
    actual = studio_tab.package.findName
    studio_tab.package.findName = lambda name: (_ for _ in ()).throw(
        RuntimeError("native read failed")
    )
    tab.regenerate()
    assert "native read failed" in tab.status and not view.rows
    studio_tab.package.findName = actual
    tab.regenerate()
    assert view.rows


@pytest.mark.parametrize("title", ["Glyph Grid", "MasterRows", "WaterfallView"])
def test_actual_views_draw_real_cached_paths_and_finalize_painter(load, title):
    from fontlabapp.studios.proof_studio.session import paint_canvas

    package = load.font()
    load.state.selected = {0}
    load.qt.QtGui.QPainter.Antialiasing = 1
    if title == "Glyph Grid":
        canvas = load.module(title).GlyphGrid().grid
    else:
        canvas = getattr(load.modules["_proof_views"], title)()
        sizes = (48,) if title == "MasterRows" else ((12, 48), "Bold")
        paint_canvas(canvas, package, (("A", None), *sizes))
    canvas.paintEvent(None)
    assert canvas.paint_error == ""
    fills = [args[0] for name, args in load.painter.calls if name == "fillPath"]
    assert fills and all(hasattr(path, "boundingRect") for path in fills)
    assert load.painter.calls[-1][0] == "end"
    if title != "Glyph Grid":
        assert any(name == "drawRect" for name, _ in load.painter.calls), (
            "Missing-glyph box omitted"
        )
    else:
        assert canvas.painted == 2


@pytest.mark.parametrize("failure", ["draw", "hook", "end", "create"])
def test_paint_boundary_contains_draw_hook_constructor_and_end_failures(load, failure):
    load.font()
    load.state.selected = {0}
    dialog = load.module("Glyph Grid").GlyphGrid()
    view = dialog.grid
    view.draw = lambda painter: (_ for _ in ()).throw(RuntimeError("draw failed"))
    if failure == "hook":
        view.on_error = lambda error: (_ for _ in ()).throw(RuntimeError("hook failed"))
    if failure == "end":
        load.painter.end = lambda: (_ for _ in ()).throw(RuntimeError("end failed"))
    if failure == "create":
        load.qt.QtGui.QPainter = lambda owner: (_ for _ in ()).throw(
            RuntimeError("create failed")
        )
    view.paintEvent(None)
    assert failure in view.paint_error
    if failure in ["draw", "hook"]:
        assert load.painter.calls[-1][0] == "end"
    if failure != "hook":
        assert view.cells == [] and not dialog._snapshot_valid


def test_stale_paint_never_accesses_font_or_painter(studio_tab):
    tab = studio_tab.build("waterfall")
    view = tab.canvases["waterfall"]
    assert view.run
    studio_tab.package = None
    view.paintEvent(None)
    assert "font changed" in view.paint_error and not view.run


@pytest.mark.parametrize("key", ["waterfall", "word-finder", "text-by-master"])
def test_opening_read_failure_keeps_closable_panel_and_recovers(studio_tab, key):
    facts = studio_tab.facts
    studio_tab.facts = None
    tab = studio_tab.build(key)
    assert "Open a font" in tab.status and tab.copy() is None
    studio_tab.facts = facts
    assert tab.regenerate() is not None
    assert not studio_tab.copied


@pytest.mark.parametrize("key", ["waterfall", "word-finder", "text-by-master"])
@pytest.mark.parametrize("switch", [True, False])
def test_failed_initial_read_keeps_binding_and_close_never_retries(
    studio_tab, key, switch
):
    from unittest.mock import Mock

    read = Mock(side_effect=RuntimeError("initial read failed"))
    studio_tab.studio.facts = read
    tab = studio_tab.build(key)
    assert "initial read failed" in tab.status and tab.proof is None
    attempts = read.call_count
    if switch:
        studio_tab.package = NS(id=99)
        assert tab.regenerate() is None and "font changed" in tab.status
    tab.close()
    assert attempts and attempts == read.call_count
    assert not studio_tab.copied


def test_scenario_globals_and_shared_lifecycle_remain_real_interfaces(load):
    module = load.module("Glyph Grid")
    assert (
        module.GlyphGrid._connect is load.modules["_names_dialog"].NamesDialog._connect
    )
    assert (
        module.GlyphGrid.closeEvent
        is load.modules["_proof_dialog"].ProofDialog.closeEvent
    )
    assert "layer_path" in module.GlyphGrid.__init__.__globals__
    assert module.KEY == "proof_glyph_grid"


def test_real_main_replaces_registry_entry_and_shows_owned_dialog(load, monkeypatch):
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)
    module = load.module("Glyph Grid")
    first = module.main()
    second = module.main()
    assert first.closed and first.deleted
    assert sys._fontlab_samples[module.KEY] is second
    assert not first._connections and second._connections
    second.close_button.clicked.emit()
    assert sys._fontlab_samples == {}


def test_font_switch_during_scan_clears_complete_looking_results(studio_tab):
    tab = studio_tab.build("text-by-master")
    actual = studio_tab.package.findName

    def switch(name):
        studio_tab.package = NS(id=9)
        return actual(name)

    studio_tab.package.findName = switch
    tab.inputs["text-by-master"]["text"].setText("A")
    settle(tab)
    assert "font changed" in tab.status and not tab.canvases["text-by-master"].rows


def test_original_embedded_words_and_public_defaults_match_strict_sources(
    load, request
):
    source_root = request.config.getoption("--original-source-root")
    if source_root is None:
        pytest.skip("Original source-byte audit requires --original-source-root")
    import ast

    from fontlabapp.studios.proof_studio.generators import text_by_master, waterfall

    for module, stem in zip(
        [load.module("Glyph Grid"), text_by_master, waterfall, load.modules["proof"]],
        [
            "proof_glyph_grid",
            "proof_text_by_master",
            "proof_waterfall",
            "proof_word_finder",
        ],
    ):
        source = original_source(
            source_root,
            "fontlab-python-examples/_old/part4/fontlab-samples/samples/"
            + stem
            + ".py",
        )
        tree = ast.parse(source.read_text())
        for node in tree.body:
            if isinstance(node, ast.Assign) and node.targets[0].id in {
                *({"TITLE", "KEY"} if stem == "proof_glyph_grid" else set()),
                "DEFAULT_TEXT",
                "DEFAULT_SIZES",
                "ENGLISH",
                "LATIN",
                "CASES",
            }:
                assert getattr(module, node.targets[0].id) == ast.literal_eval(
                    node.value
                ), "Original public default changed"


@pytest.mark.parametrize("failure", ["inactive", "end_false"])
def test_painter_refuses_inactive_device_and_failed_end(load, failure):
    load.font()
    load.state.selected = {0}
    load.qt.QtGui.QPainter.Antialiasing = 1
    dialog = load.module("Glyph Grid").GlyphGrid()
    if failure == "inactive":
        load.painter.isActive = lambda: False
    else:
        load.painter.end = lambda: False
    dialog.grid.paintEvent(None)
    assert dialog.grid.paint_error, "A failed paint device must not publish success"
    assert dialog.grid.cells == [] and not dialog._snapshot_valid


@pytest.mark.parametrize("stage", ["binding", "identity", "selection", "masters"])
def test_complete_constructor_contains_early_reads_then_recovers_and_closes(
    load, monkeypatch, stage
):
    package = load.font()
    load.state.selected = {0}
    module = load.module("Glyph Grid")
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)

    def fail(*args):
        panels = [w for w in Widget.instances if isinstance(w, module.GlyphGrid)]
        assert panels and hasattr(panels[-1], "close_button"), (
            "Native read ran before Close exists"
        )
        assert hasattr(panels[-1], "status"), "Native read ran before status exists"
        raise RuntimeError("early " + stage + " read failed")

    class BrokenPackage:
        def __getattr__(self, name):
            field = {
                "identity": "id",
                "masters": "masters",
            }.get(stage)
            return fail() if name == field else getattr(package, name)

    with monkeypatch.context() as broken:
        if stage == "binding":
            broken.setattr(load.modules["_proof_dialog"], "current_package", fail)
        elif stage in {"identity", "masters"}:
            load.state.package = BrokenPackage()
        else:
            broken.setattr(module, "selected_glyphs", fail)
        dialog = module.main()  # Real constructor + real registry publication.
        assert sys._fontlab_samples[module.KEY] is dialog
        assert "early " + stage + " read failed" in dialog.status.text
        assert not dialog._snapshot_valid
        assert dialog._connections and dialog.close_button
        assert not dialog.grid.cells
        assert load.state.copied == []
    load.state.package = package
    dialog.zoom.setValue(40)
    assert dialog._snapshot_valid, (
        "Original bound font must recover through the actual guarded control"
    )
    dialog.close_button.clicked.emit()
    assert dialog.deleted and dialog.closed and not dialog._connections
    assert sys._fontlab_samples == {}
    assert load.state.copied == []


def test_early_read_failed_panel_closes_without_retrying_native_read(load, monkeypatch):
    load.font()
    module = load.module("Glyph Grid")
    calls = []

    def failed(*args):
        calls.append("read")
        raise RuntimeError("initial read failed")

    monkeypatch.setattr(module, "selected_glyphs", failed)
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)
    dialog = module.main()
    assert isinstance(dialog, module.GlyphGrid)
    assert "initial read failed" in dialog.status.text and not dialog._snapshot_valid
    dialog.close_button.clicked.emit()
    assert calls == ["read"], "Close must not retry a failed native scan"
    assert dialog.deleted and not dialog._connections and sys._fontlab_samples == {}


def test_failed_initial_scan_retains_known_binding_before_automatic_retry(
    load, monkeypatch
):
    load.font()
    module = load.module("Glyph Grid")
    with monkeypatch.context() as broken:
        broken.setattr(
            module,
            "selected_glyphs",
            lambda *args: (_ for _ in ()).throw(RuntimeError("initial read failed")),
        )
        dialog = module.GlyphGrid()
    load.state.package = NS(id=99, isNull=False)
    dialog.zoom.setValue(30)
    assert "original font" in dialog.slot_error and not dialog._snapshot_valid
    assert dialog._bound_id == 7 and dialog.package is None
    load.font().id = 99
    dialog.reload_button.clicked.emit()
    assert dialog._snapshot_valid and dialog._bound_id == 99
    dialog.close_button.clicked.emit()
    assert dialog.deleted
