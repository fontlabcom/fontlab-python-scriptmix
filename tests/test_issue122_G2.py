# this_file: tests/test_issue122_G2.py
# SPDX-License-Identifier: Apache-2.0
"""Independent G2 host doubles and real installed-App API checks.

Native doubles are local to this file. Raw glyph insertion is rejected.
Host-free checks do not establish FontLab Undo/Redo or saved-font behaviour.
"""

import ast
import importlib
import inspect
import itertools
import math
import runpy
import sys
from pathlib import Path
from types import ModuleType
from types import SimpleNamespace as NS
from typing import Any, ClassVar

import pytest
from _embedded_masks import embed
from _figure_settings_support import settings_factory
from _message_box_support import assert_owned_message, message_box_type
from _wp03_studio_support import studio_host  # noqa: F401
from _wp05_outline_routes import route_path
from conftest import (
    app_names_used,
    check_real_app_names,
    resolve_app_sources,
)

ROOT = Path(__file__).resolve().parents[1]
PATHS = [
    "Cleanup/Start From Scratch.py",
    "Components/Decompose Serif Components.py",
    "Components/Make Lower Unicase.py",
    "Components/Set Default Figures.py",
    "Contours/Retract Handles.py",
    "Contours/Simplify Selected Nodes.py",
]
STUDIOS = {
    PATHS[1]: "component_studio.decompose",
    PATHS[2]: "derived_glyphs.unicase",
    PATHS[3]: "derived_glyphs.default_figures",
}
STANDALONE = [path for path in PATHS if path not in STUDIOS]
ISOLATED = ("fly", "fontlabapp", "echopy", "fontpr")
IDS = itertools.count(1)
SMOOTH = 0x30
Spec = tuple
SIGNALS = {
    "finished",
    "destroyed",
    "clicked",
    "textChanged",
    "toggled",
    "valueChanged",
    "currentIndexChanged",
    "itemChanged",
    "timeout",
}


def patch_app(
    monkeypatch: pytest.MonkeyPatch, module: Any, name: str, double: Any
) -> None:
    """Reject App doubles whose calling convention differs from the real App."""

    def parameters(function: Any) -> list[tuple]:
        return [
            (p.name, p.kind, p.default)
            for p in inspect.signature(function).parameters.values()
        ]

    assert parameters(getattr(module, name)) == parameters(double), (
        f"App signature mismatch: {module.__name__}.{name}"
    )
    monkeypatch.setattr(module, name, double)


class Signal:
    def __init__(self) -> None:
        self.slots: list[Any] = []

    def connect(self, slot: Any) -> None:
        self.slots.append(slot)

    def disconnect(self, slot: Any) -> None:
        self.slots.remove(slot)

    def emit(self, *args: Any) -> None:
        for slot in list(self.slots):
            slot(*args)


class Widget:
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.enabled = True
        self.text = ""

    def __getattr__(self, name: str) -> Any:
        if name in SIGNALS:
            signal = Signal()
            setattr(self, name, signal)
            return signal
        if name.startswith(
            ("set", "add", "insert", "block", "show", "raise", "resize")
        ):
            return lambda *args, **kwargs: None
        raise AttributeError(name)

    def setEnabled(self, flag: bool) -> None:
        self.enabled = flag

    def setText(self, text: str) -> None:
        self.text = text

    def verticalHeader(self) -> "Widget":
        return Widget()

    def horizontalHeader(self) -> "Widget":
        return Widget()


class Font:
    def pointSizeF(self) -> float:
        return 10.0

    def __getattr__(self, name: str) -> Any:
        return lambda *args: None


class Color:
    HexArgb = 1

    def __init__(self, value: Any = 0) -> None:
        self.value = value.value if isinstance(value, Color) else value

    def lightness(self) -> int:
        return 128 if not isinstance(self.value, int) else self.value

    def name(self, fmt: Any = None) -> str:
        return "#808080" if not isinstance(self.value, str) else self.value

    def setAlpha(self, value: int) -> None:
        pass


class Palette:
    Active, Inactive, Base, Text, WindowText, Link = range(6)

    def color(self, *args: Any) -> Color:
        return Color(100)

    def setColor(self, *args: Any) -> None:
        pass


class Label(Widget):
    def __init__(self, text: str = "", *args: Any) -> None:
        super().__init__()
        self.text = text
        self.font = Font()


class LineEdit(Widget):
    def __init__(self, text: str = "") -> None:
        super().__init__()
        self.text = text

    def setText(self, text: str) -> None:
        self.text = text
        self.textChanged.emit(text)


class PlainText(Widget):
    def __init__(self) -> None:
        super().__init__()
        self.plain = ""

    def setPlainText(self, text: str) -> None:
        self.plain = text
        self.textChanged.emit()

    def toPlainText(self) -> str:
        return self.plain


class CheckBox(Widget):
    def __init__(self, text: str = "") -> None:
        super().__init__()
        self.checked = False

    def setChecked(self, flag: bool) -> None:
        self.checked = flag
        self.toggled.emit(flag)

    def isChecked(self) -> bool:
        return self.checked


class Combo(Widget):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[str] = []
        self.currentIndex = -1

    @property
    def currentText(self) -> str:
        return self.items[self.currentIndex] if self.items else ""

    def addItem(self, text: str) -> None:
        self.items.append(text)
        self.currentIndex = max(self.currentIndex, 0)

    def addItems(self, texts: list[str]) -> None:
        for text in texts:
            self.addItem(text)

    def clear(self) -> None:
        self.items, self.currentIndex = [], -1

    def setItemText(self, index: int, text: str) -> None:
        self.items[index] = text

    def setCurrentIndex(self, index: int) -> None:
        self.currentIndex = index
        self.currentIndexChanged.emit(index)


class Button(Widget):
    def __init__(self, text: str = "") -> None:
        super().__init__()
        self.label = text


class Item:
    def __init__(self, text: str = "") -> None:
        self._text, self._data, self._state = text, None, 0
        self.foreground = None

    def setForeground(self, brush: Any) -> None:
        self.foreground = brush

    def text(self) -> str:
        return self._text

    def setData(self, role: int, value: Any) -> None:
        self._data = value

    def data(self, role: int) -> Any:
        return self._data

    def setCheckState(self, state: int) -> None:
        self._state = state

    def checkState(self) -> int:
        return self._state

    def __getattr__(self, name: str) -> Any:
        return lambda *args, **kwargs: None


class ListWidget(Widget):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[Item] = []

    @property
    def count(self) -> int:
        return len(self.items)

    def item(self, row: int) -> Item:
        return self.items[row]

    def addItem(self, item: Item) -> None:
        self.items.append(item)

    def clear(self) -> None:
        self.items = []


class Table(Widget):
    def hide(self) -> None:
        self.hidden = True

    def __init__(self, rows: int = 0, columns: int = 0) -> None:
        super().__init__()
        self.cells: dict[tuple[int, int], Item] = {}
        self.rows = rows

    def setRowCount(self, rows: int) -> None:
        self.rows = rows
        self.cells = {k: v for k, v in self.cells.items() if k[0] < rows}

    def setItem(self, row: int, column: int, item: Item) -> None:
        self.cells[(row, column)] = item

    def row_texts(self) -> list[list[str]]:
        columns = max((c for _, c in self.cells), default=-1) + 1
        return [
            [self.cells[(r, c)].text() for c in range(columns)]
            for r in range(self.rows)
        ]

    def colors(self) -> list[Any]:
        """Foreground colour value of the last cell of each row."""
        columns = max((c for _, c in self.cells), default=-1) + 1
        return [
            self.cells[(r, columns - 1)].foreground.color().value
            for r in range(self.rows)
        ]


class Timer(Widget):
    def __init__(self, *args: Any) -> None:
        super().__init__()
        self.starts, self.active = 0, False

    def start(self, *args: Any) -> None:
        self.starts += 1
        self.active = True

    def stop(self) -> None:
        self.active = False


class Dialog(Widget):
    registry: ClassVar[list[Any]] = []

    def __init__(self, parent: Any = None) -> None:
        super().__init__()
        self.deleted = self.shown = False
        self.palette = Palette()
        self.core_closed = 0
        Dialog.registry.append(self)

    def saveGeometry(self):
        return b"owned"

    def restoreGeometry(self, value):
        self.restored_geometry = value
        return value == b"owned"

    def closeEvent(self, event: Any) -> None:
        self.core_closed += 1

    def close(self) -> bool:
        self.closeEvent(object())
        return True

    def show(self) -> None:
        self.shown = True

    def deleteLater(self) -> None:
        self.deleted = True


class Transform:
    """QTransform(m11, m12, m21, m22, dx, dy)."""

    def __init__(
        self,
        m11: float = 1.0,
        m12: float = 0.0,
        m21: float = 0.0,
        m22: float = 1.0,
        dx: float = 0.0,
        dy: float = 0.0,
    ) -> None:
        self.values = (m11, m12, m21, m22, dx, dy)
        self.affine = True  # False: a perspective transform

    def m11(self) -> float:
        return self.values[0]

    def m12(self) -> float:
        return self.values[1]

    def m21(self) -> float:
        return self.values[2]

    def m22(self) -> float:
        return self.values[3]

    def dx(self) -> float:
        return self.values[4]

    def dy(self) -> float:
        return self.values[5]

    def isAffine(self) -> bool:
        return self.affine


def make_qt() -> ModuleType:
    qt = ModuleType("PythonQt")
    core = NS(
        QPointF=lambda x, y: NS(x=lambda: x, y=lambda: y),
        QDateTime=NS(currentDateTimeUtc=lambda: "UTC stamp"),
        QTimer=Timer,
        Qt=NS(
            Horizontal=1,
            AlignRight=2,
            ScrollBarAlwaysOff=3,
            ItemIsEnabled=4,
            ItemIsUserCheckable=8,
            UserRole=32,
            Checked=2,
            Unchecked=0,
            CaseInsensitive=0,
            MatchContains=1,
        ),
    )
    gui = NS(
        QDialog=Dialog,
        QLabel=Label,
        QLineEdit=LineEdit,
        QPlainTextEdit=PlainText,
        QCheckBox=CheckBox,
        QComboBox=Combo,
        QPushButton=Button,
        QTableWidget=Table,
        QTableWidgetItem=Item,
        QListWidget=ListWidget,
        QListWidgetItem=Item,
        QVBoxLayout=Widget,
        QHBoxLayout=Widget,
        QGridLayout=Widget,
        QCompleter=Widget,
        QFontDatabase=NS(FixedFont=0, systemFont=lambda kind: Font()),
        QPalette=Palette,
        QColor=Color,
        QBrush=lambda color: NS(color=lambda: color),
        QTransform=Transform,
        QAbstractItemView=NS(NoEditTriggers=0, NoSelection=0),
        QHeaderView=NS(Stretch=0, ResizeToContents=1),
    )
    core.QSettings = settings_factory()
    qt.QtCore, qt.QtGui = core, gui
    return qt


class Node:
    def __init__(self, x: float, y: float, state: int) -> None:
        self.x, self.y, self.nodeState = x, y, state


class ComponentContour:
    def __init__(self, nodes: list[Node]) -> None:
        self._nodes = nodes

    def nodes(self) -> list[Node]:
        return list(self._nodes)


class Builder:
    def __init__(self, world: "World") -> None:
        self.world = world

    def update(self) -> bool:
        self.world.events.append(("builder-update",))
        return self.world.builder_ok


class ShapeData:
    def __init__(self, world: "World", base: str, note: str) -> None:
        self.world, self._base, self._note = world, base, note
        self.id = next(IDS)
        self.referenceCount, self.componentLayer = 1, ""
        self.builder = Builder(world)

    @property
    def componentGlyph(self) -> str:
        return self._base

    @componentGlyph.setter
    def componentGlyph(self, name: str) -> None:
        if self.world.fail_write:
            raise RuntimeError("boom write")
        if not self.world.ignore_writes:
            self._base = name

    @property
    def note(self) -> str:
        return self._note

    @note.setter
    def note(self, text: str) -> None:
        self._note = text


class Shape:
    def __init__(
        self,
        world: "World",
        base: str | None = None,
        dx: float = 0.0,
        dy: float = 0.0,
        contours: list[list[tuple[float, float, int]]] | None = None,
        note: str = "",
        locked: bool = False,
        matrix: tuple[float, float, float, float] = (1, 0, 0, 1),
    ) -> None:
        self.world, self.id, self.owner = world, next(IDS), None
        self.isComponent = base is not None
        self.shapeData = ShapeData(world, base or "", note)
        self._transform = Transform(*matrix, dx, dy)
        self.contours = [
            ComponentContour([Node(*n) for n in c]) for c in (contours or [])
        ]
        self._locked = locked
        self.marker = f"shape-{self.id}"
        self.shapeData.marker = f"data-{self.id}"
        self.shapeData.builder.marker = f"builder-{self.id}"
        self.name = ""  # element name; ejectTo copies drop it
        self.excluded, self.opacity, self.selected = False, 1.0, False
        self.other_composite = False  # a composite shape that is not a component

    def clone(self) -> "Shape":
        return Shape(
            self.world,
            self.shapeData.componentGlyph,
            self.transform.dx(),
            self.transform.dy(),
            locked=self._locked,
        )

    @property
    def isComposite(self) -> bool:
        return self.isComponent or self.other_composite

    @property
    def transform(self) -> Transform:
        return self._transform

    @transform.setter
    def transform(self, value: Transform) -> None:
        if self.world.fail_write:
            raise RuntimeError("boom write")
        if not self.world.ignore_writes:
            self._transform = value

    @property
    def contentLocked(self) -> bool:
        return self._locked

    @contentLocked.setter
    def contentLocked(self, flag: bool) -> None:
        if self.world.fail_write:
            raise RuntimeError("boom write")
        if not self.world.ignore_writes:
            self._locked = flag

    def changed(self) -> None:
        pass

    @property
    def includesList(self) -> list["Shape"]:
        if not self.shapeData.componentGlyph:
            return []  # FontLab: a plain outline includes no other element
        return self.world.layer(self.shapeData.componentGlyph, self.owner.master).shapes

    def ejectTo(self) -> list["Shape"]:
        """Copies with the transform applied; like FontLab, they lose raw flags and notes."""
        dx, dy = self._transform.dx(), self._transform.dy()
        copies = []
        for part in self.includesList:
            if part.isComponent:
                copy = Shape(
                    self.world,
                    part.shapeData.componentGlyph,
                    part.transform.dx() + dx,
                    part.transform.dy() + dy,
                )
            else:
                copy = Shape(
                    self.world,
                    contours=[
                        [(n.x + dx, n.y + dy, n.nodeState & ~SMOOTH) for n in c.nodes()]
                        for c in part.contours
                    ],
                )
                copy._locked = part._locked
            copies.append(copy)
        return copies


class Layer:
    isNull = False

    def __init__(
        self, world: "World", glyph: str, master: str, advance: float, auto: bool
    ) -> None:
        self.world, self.glyph, self.master, self.name = world, glyph, master, master
        self.marker = f"{glyph}/{master}"
        self.advanceWidth, self.autoLayer = advance, auto
        self.anchors: list[Any] = []
        self._shapes: list[Shape] = []

    @property
    def shapes(self) -> list[Shape]:
        return list(self._shapes)

    def add(self, shape: Shape) -> Shape:
        shape.owner = self
        self._shapes.append(shape)
        return shape

    def removeShape(self, shape: Shape) -> None:
        if self.world.fail_write:
            raise RuntimeError("boom write")
        self._shapes = [s for s in self._shapes if s.id != shape.id]

    def insertShape(self, index: int, shape: Shape) -> Shape:
        shape.owner = self
        self._shapes.insert(index, shape)
        return shape

    def changed(self) -> None:
        self.world.events.append(("changed", self.marker))

    def update(self) -> bool:
        return self.world.update_ok

    def checkInitHistoryState(self, index: int) -> None:
        self.world.events.append(("init", self.marker))


class Glyph:
    isNull = False

    def __init__(self, world: "World", name: str) -> None:
        self.world, self.name = world, name
        self.by_master: dict[str, Layer] = {}
        self._modified = "before"

    @property
    def layers(self) -> list[Layer]:
        return list(self.by_master.values())

    def findLayer(self, master: str) -> Layer | None:
        return self.by_master.get(master)

    def findLayerCreate(self, master: str) -> Layer:
        layer = Layer(self.world, self.name, master, 0, False)
        self.by_master[master] = layer
        self.world.events.append(("layer-created", f"{self.name}/{master}"))
        return layer

    def checkInitHistoryState(self, index: int) -> None:
        self.world.events.append(("init", self.name))

    @property
    def lastModified(self) -> Any:
        return self._modified

    @lastModified.setter
    def lastModified(self, value: Any) -> None:
        self._modified = value
        self.world.events.append(("stamp", self.name))


class World:
    """One owned font: masters, glyphs, selection, history log, data tools."""

    def __init__(self, masters: tuple[str, ...] = ("Light", "Bold")) -> None:
        self.masters, self.master = list(masters), masters[0]
        self.glyphs: dict[str, Glyph] = {}
        self.selected: list[str] = []
        self.events: list[Any] = []
        self.calls: list[Any] = []
        self.ignore_writes = self.fail_write = self.fail_notify = False
        self.no_font = False
        self.builder_ok = self.update_ok = True
        self.pending: list[int] = []  # flGlyph.updatedFgGlyphs()
        self.stored: dict[str, Any] = {}  # get_glyph answers that replace the default
        self.build_errors: dict[tuple[str, str], Any] = {}
        self.package = NS(
            id=7,
            fgId=70,
            isNull=False,
            masters=self.masters,
            master=self.master,
            findName=lambda name: self.glyphs.get(name),
        )

    def glyph(
        self,
        name: str,
        shapes: dict[str, list[Spec]] | None = None,
        anchors: dict[str, list[tuple]] | None = None,
        auto: tuple[str, ...] = (),
        select: bool = True,
        advances: dict[str, float] | None = None,
        masters: tuple[str, ...] | None = None,
    ) -> Glyph:
        glyph = self.glyphs.setdefault(name, Glyph(self, name))
        for master in masters or self.masters:
            layer = Layer(
                self, name, master, (advances or {}).get(master, 500), master in auto
            )
            for pin in (anchors or {}).get(master, []):
                layer.anchors.append(
                    NS(
                        name=pin[0],
                        point=NS(x=lambda v=pin[1]: v, y=lambda v=pin[2]: v),
                    )
                )
            for spec in (shapes or {}).get(master, []):
                layer.add(self.make(spec))
            glyph.by_master[master] = layer
        if select:
            self.selected.append(name)
        return glyph

    def make(self, spec: Spec) -> Shape:
        if spec[0] == "c":
            _, base, dx, dy, *rest = spec
            options = rest[0] if rest else {}
            return Shape(self, base, dx, dy, **options)
        _, contours, *rest = spec
        return Shape(self, contours=contours, **(rest[0] if rest else {}))

    def layer(self, glyph: str, master: str | None = None) -> Layer:
        return self.glyphs[glyph].by_master[master or self.master]

    def notifications(self) -> list[Any]:
        return [e for e in self.events if e[0] == "notify"]

    def history(self) -> list[Any]:
        """The history-relevant events only: init, stamp, notify (markers)."""
        return [
            e[:3] if e[0] == "notify" else e
            for e in self.events
            if e[0] in {"init", "stamp", "notify"}
        ]

    # -- data tools (fontpr)
    def call(self, tool: str, **args: Any) -> Any:
        self.calls.append((tool, args))
        if tool == "set_glyph":
            assert args["create"] is True and args["font_id"] == self.package.fgId
            name, data = args["glyph_name"], args["glyph_data"]
            assert name not in self.glyphs, (
                "set_glyph must never replace an existing glyph"
            )
            glyph = add_glyph(self, name)
            self.codes[name] = data.get("unicodes", [])
            for record in data["layers"]:
                layer = glyph.findLayer(record["name"])
                layer.advanceWidth = record["advanceWidth"]
                for element in record.get("elements", []):
                    shape = Shape(self, element["component"]["glyphName"])
                    layer.add(shape)
            if hasattr(self, "after_create"):
                self.after_create(glyph)
            self.events.append(("add-glyph", name))
            return {"status": "ok", "created": True}
        if tool == "get_glyph":
            return self.stored.get(args["glyph_name"]) or self.vfj(args["glyph_name"])
        if tool == "build_glyph":
            return self.build(args)
        raise AssertionError(tool)

    def vfj(self, name: str) -> dict:
        layers = []
        for master, layer in self.glyphs[name].by_master.items():
            elements = []
            for shape in layer.shapes:
                element: dict[str, Any] = (
                    {"component": {"glyphName": shape.shapeData.componentGlyph}}
                    if shape.isComponent
                    else {"elementData": {"contours": []}}
                )
                if shape._locked:
                    element["locked"] = True
                elements.append(element)
            layers.append({"name": master, "elements": elements})
        return {"name": name, "layers": layers}

    def build(self, args: dict) -> Any:
        key = (args["glyph_name"], args["layer_name"])
        if key in self.build_errors and not args["dry_run"]:
            error = self.build_errors[key]
            if isinstance(error, Exception):
                raise error
            return error
        glyph = self.glyphs.get(args["glyph_name"])
        if glyph is not None and glyph.findLayer(args["layer_name"]) is None:
            raise RuntimeError("Target layer not found.")
        parts = [
            p.split("@")[0] for p in args["recipe"][1:].replace("&", "+").split("+")
        ]
        resolved = [{"glyph_name": p} for p in parts]
        if args["dry_run"]:
            return {"status": "validated", "resolved_components": resolved}
        created = glyph is None
        if created:
            glyph = self.glyph(
                args["glyph_name"], masters=(args["layer_name"],), select=False
            )
        self.events.append(("build", args["glyph_name"], args["layer_name"]))
        return {"status": "ok", "created": created, "resolved_components": resolved}


class OutlineNode:
    def __init__(self, contour: "OutlineContour", x: float, y: float, on: bool) -> None:
        self.contour, self._x, self._y, self.on = contour, float(x), float(y), bool(on)

    def _write(self, name: str, value: float) -> None:
        world = self.contour.world
        if world.fail_write:
            raise RuntimeError("boom write")
        if world.round_writes:
            value = math.floor(float(value) + 0.5)
        if not world.ignore_writes:
            setattr(self, name, float(value))

    @property
    def x(self) -> float:
        return self._x

    @x.setter
    def x(self, value: float) -> None:
        self._write("_x", value)

    @property
    def y(self) -> float:
        return self._y

    @y.setter
    def y(self, value: float) -> None:
        self._write("_y", value)

    def isOn(self) -> bool:
        return self.on

    def convertToLine(self) -> bool:
        return self.contour.convert_to_line(self)


class OutlineContour:
    def __init__(
        self, world: "World", points: Spec, closed: bool = True, tt: bool = False
    ) -> None:
        self.world, self.closed, self.isTT = world, closed, tt
        self._nodes = [OutlineNode(self, x, y, on) for x, y, on in points]

    def nodes(self) -> list[OutlineNode]:
        return list(self._nodes)

    @property
    def nodesCount(self) -> int:
        return len(self._nodes)

    def xy(self) -> list[tuple[float, float, bool]]:
        return [(n.x, n.y, n.on) for n in self._nodes]

    def _guard(self) -> bool:
        if self.world.fail_write:
            raise RuntimeError("boom write")
        return not self.world.ignore_writes

    def reverse(self) -> None:
        if self._guard():
            self._nodes = self._nodes[:1] + self._nodes[1:][::-1]

    def setStartPoint(self, index: int) -> bool:
        if not self.closed or not 0 < index < len(self._nodes):
            return False
        if not self._nodes[index].on:
            return False
        if self._guard():
            self._nodes = self._nodes[index:] + self._nodes[:index]
        return True

    def insertOutlineNodeTo(self, t: float) -> OutlineNode:
        """Split segment int(t) at t - int(t), as FontLab does (de Casteljau)."""
        self._guard()
        k, u = int(t), t - int(t)
        on = [i for i, n in enumerate(self._nodes) if n.on]
        start, end = on[k], on[(k + 1) % len(on)]
        span = (end - start) % len(self._nodes) or len(self._nodes)
        between = [(start + j) % len(self._nodes) for j in range(1, span)]
        p = [(self._nodes[i].x, self._nodes[i].y) for i in (start, *between, end)]

        def lerp(a: tuple, b: tuple) -> tuple:
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

        assert len(p) == 4, "the fake splits cubic curves only"
        p01, p12, p23 = lerp(p[0], p[1]), lerp(p[1], p[2]), lerp(p[2], p[3])
        p012, p123 = lerp(p01, p12), lerp(p12, p23)
        mid = lerp(p012, p123)
        fresh = [
            OutlineNode(self, *p01, False),
            OutlineNode(self, *p012, False),
            OutlineNode(self, *mid, True),
            OutlineNode(self, *p123, False),
            OutlineNode(self, *p23, False),
        ]
        if self.world.ignore_writes:
            return fresh[2]
        first = between[0]
        assert between == [first, first + 1], "the fake needs an unwrapped curve"
        self._nodes[first : first + 2] = fresh
        return fresh[2]

    def convert_to_line(self, node: OutlineNode) -> bool:
        if not self._guard():
            return True
        index = self._nodes.index(node)
        count = len(self._nodes)
        prev = next(
            (index - j) % count
            for j in range(1, count)
            if self._nodes[(index - j) % count].on
        )
        doomed = {(prev + j) % count for j in range(1, (index - prev) % count)}
        self._nodes = [n for i, n in enumerate(self._nodes) if i not in doomed]
        self.world.events.append(("to-line", len(doomed)))
        return True


@pytest.fixture
def components_world(monkeypatch: pytest.MonkeyPatch) -> World:
    """Install fake native modules; reset fly, fontlabapp and echopy around the test."""
    w = World()
    qt = make_qt()
    fontlab = ModuleType("fontlab")
    fontlab.flWorkspace = NS(
        instance=lambda: NS(currentPackage=None if w.no_font else w.package)
    )

    def notify(title: str, items: list, *flags: bool) -> None:
        if w.fail_notify:
            raise RuntimeError("boom notify")
        w.events.append(
            (
                "notify",
                title,
                [getattr(i, "marker", None) or i.name for i in items],
                items,
                flags,  # (True,) asks for deep history
            )
        )

    fontlab.flItems = lambda: NS(notifyChangesApplied=notify)
    fontlab.flNode = NS(NodeKind={"SmoothMask": SMOOTH})
    fontlab.CurrentGlyph = lambda: w.glyphs[w.selected[0]] if w.selected else None
    fontlab.CurrentFont = lambda: NS(glyphs=[NS(name=n, unicodes=[]) for n in w.glyphs])
    fontlab.MainWindow = lambda: NS(palette=Palette())
    fontlab.UpdateAll = lambda: w.events.append(("update-all",))
    fontlab.flGlyph = NS(updatedFgGlyphs=lambda: tuple(w.pending))

    def names() -> list[str]:
        return list(w.glyphs)

    fl = NS(Selected=lambda index: names()[index] in w.selected)

    class FLFont:
        def __len__(self) -> int:
            return len(w.glyphs)

        def __getitem__(self, index: int) -> Any:
            return NS(name=names()[index])

    fl.font = FLFont()
    native = ModuleType("FL")
    native.fl = fl
    # Isolate from other test files in the same run: they may have left spec-copied
    # `fontlabapp.*` modules or fakes behind. Snapshot, import the real packages afresh,
    # and put the snapshot back afterwards (monkeypatch restores what it deleted).
    for key in [k for k in sys.modules if k.split(".")[0] in ISOLATED]:
        monkeypatch.delitem(sys.modules, key)
    echopy = ModuleType("echopy")
    echopy.__path__ = []  # a package, so `echopy.fontpr` resolves from sys.modules
    fontpr = ModuleType("echopy.fontpr")
    fontpr.call = w.call
    echopy.fontpr = fontpr
    for name, module in (
        ("PythonQt", qt),
        ("fontlab", fontlab),
        ("FL", native),
        ("echopy", echopy),
        ("echopy.fontpr", fontpr),
        ("fontpr", fontpr),
    ):
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.setattr(
        sys,
        "meta_path",
        [f for f in sys.meta_path if not getattr(f, "_fontlab_fly_alias", False)],
    )
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)
    Dialog.registry.clear()
    yield w
    for key in [k for k in sys.modules if k.split(".")[0] in ISOLATED]:
        del sys.modules[key]


Contour = OutlineContour


@pytest.fixture
def contours_world(components_world: Any) -> Any:
    components_world.round_writes = False
    return components_world


def current_path(relative: str) -> Path:
    """Resolve the current implementation for static checks."""
    if relative in STUDIOS:
        return (
            resolve_app_sources()
            / "studios"
            / (STUDIOS[relative].replace(".", "/") + ".py")
        )
    return (
        route_path(Path(relative).stem)
        if relative.startswith("Contours/")
        else ROOT / "Scripts" / relative
    )


def load(relative: str) -> dict[str, Any]:
    if relative in STUDIOS:
        module = importlib.import_module("fontlabapp.studios." + STUDIOS[relative])
        return vars(module)
    name = (
        "fontlabapp.fontui.outline_routes.g2_test"
        if relative.startswith("Contours/")
        else "g2_test"
    )
    return runpy.run_path(str(current_path(relative)), run_name=name)


@pytest.fixture
def components(components_world: Any, monkeypatch: pytest.MonkeyPatch) -> Any:
    """Reuse the owned component native double; extend only test-local objects."""
    w = components_world
    sys.modules["fontlab"].ShapeType = {"ShapeSticker\t": 4}

    def refuse_raw(glyph: Any) -> None:
        raise AssertionError("Raw glyph insertion is forbidden.")

    w.package.addGlyph = refuse_raw
    w.package.name = "owned font"
    w.package.info = NS(familyName=w.package.name)
    w.package.marker = "package"
    w.package.checkInitHistoryState = lambda index: w.events.append(("init", "package"))
    container = NS(
        marker="kerning container",
        checkInitHistoryState=lambda i: w.events.append(("init", "kerning")),
    )
    w.package.kerningContainer = lambda: container
    masters_container = NS(marker="masters container")
    w.package.mastersContainer = lambda: masters_container
    w.groups = {master: {} for master in w.masters}
    w.package.kerning = lambda master: NS(groups=w.groups[master])
    qt = sys.modules["PythonQt"]
    original = qt.QtGui.QDialog
    forbidden = {
        "layout",
        "font",
        "size",
        "move",
        "update",
        "render",
        "statusBar",
        "parent",
        "width",
        "height",
    }

    class StrictDialog(original):
        def __setattr__(self, name: str, value: Any) -> None:
            if name in forbidden:
                raise AttributeError(f"native widget member: {name}")
            super().__setattr__(name, value)

    qt.QtGui.QDialog = StrictDialog
    qt.QtCore.Qt.AlignVCenter = 4
    qt.QtCore.Qt.WindowStaysOnTopHint = 0x40000
    w.answers = []
    w.questions = []

    class StandardButtons:
        def __init__(self, value: int) -> None:
            self.value = value

    def question(*args: Any) -> int:
        if not isinstance(args[3], StandardButtons):
            raise TypeError("buttons must be StandardButtons, not int")
        w.questions.append(args)
        return w.answers.pop(0) if w.answers else 0

    qt.QtGui.QMessageBox = message_box_type(question=question)
    qt.QtGui.QMessageBox.StandardButtons = StandardButtons
    w.qt = qt
    import fly.ap.glyphs.catalog.model as catalog
    import fly.ap.core.history.glyphs as history  # noqa: PLR0402

    patch_app(
        monkeypatch,
        history,
        "scan_auto_facts",
        lambda package: history.auto_facts(
            (
                glyph.name,
                layer.autoLayer,
                tuple(
                    shape.shapeData.componentGlyph
                    for shape in layer.shapes
                    if shape.isComponent
                ),
            )
            for glyph in w.glyphs.values()
            for layer in glyph.layers
        ),
    )
    w.codes = {}
    patch_app(
        monkeypatch,
        catalog,
        "capture",
        lambda *, deadline=None: NS(
            rows=tuple(
                (name, " ".join(f"U+{cp:04X}" for cp in w.codes.get(name, [])), "")
                for name in w.glyphs
            )
        ),
    )
    return w


@pytest.fixture
def derived(components, studio_host, monkeypatch):  # noqa: F811
    """Exercise App's real tabs and table against G2's font and question box."""
    from fontlabapp.studios._kerning import Tool
    from fontlabapp.studios.derived_glyphs import _shared, default_figures, unicase

    monkeypatch.setattr(_shared, "Qt", components.qt)

    def open_panel(relative=PATHS[3], settings=None, *, bind=False):
        store = (
            settings
            if settings is not None
            else components.qt.QtCore.QSettings("FontLab", "ScriptDefaultFigures")
        )
        monkeypatch.setattr(default_figures, "settings", lambda: store)
        shell = studio_host.qt.modules.appshell.AppShell(
            "Derived Glyphs",
            package=lambda: None if components.no_font else components.package,
        )
        studio_host.qt.owned.append(shell)
        tool = Tool(shell, "Derived Glyphs")
        tool.reload()
        kind = (
            unicase.UnicasePanel
            if relative == PATHS[2]
            else default_figures.DefaultFiguresPanel
        )
        panel = kind(tool)
        if bind:
            from fontlabapp.studios.derived_glyphs import outline

            outline.bind(
                shell,
                tool,
                panel,
                "Unicase" if relative == PATHS[2] else "Default figures",
            )
        else:
            shell.tabs.addTab(panel.widget, panel.ACTION)
            panel.refresh()
        return panel

    return open_panel


def add_glyph(w: Any, name: str, code: int | None = None) -> Any:
    glyph = w.glyph(name, select=False)
    glyph.isNull = False
    glyph.mark = 23
    glyph.id = id(glyph)
    if code is not None:
        w.codes[name] = [code]
    for layer in glyph.layers:
        layer.id = id(layer)
        layer.isNull = False
        layer.recipe = ""
        layer.isLocked = False
        layer.isMaskLayer = layer.isService = False
        layer.guidelines = ["guide"]
        layer.metricsLeft = layer.metricsRight = layer.metricsWidth = "expression"
        layer.getMaskLayer = lambda create: None
        layer.getImgLayer = lambda create: None
        layer.clearAnchors = lambda layer=layer: layer.anchors.clear()
        layer.removeAllShapes = lambda layer=layer: layer._shapes.clear()
        layer.addShape = layer.add
        layer.resetMetricsLeft = lambda layer=layer: setattr(layer, "metricsLeft", "")
        layer.resetMetricsRight = lambda layer=layer: setattr(layer, "metricsRight", "")
        layer.resetMetricsWidth = lambda layer=layer: setattr(layer, "metricsWidth", "")
        layer.update = lambda: True
    return glyph


def prototype(w: Any, base: str = "a") -> Any:
    glyph = add_glyph(w, "prototype")
    shape = Shape(w, base)
    glyph.layers[0].add(shape)
    return shape


def test_headers_public_words_and_annotations() -> None:
    relative = "Cleanup/Start From Scratch.py"
    source = (ROOT / "Scripts" / relative).read_text()
    tree = ast.parse(source, feature_version=(3, 11))
    assert f"this_file: Scripts/{relative}" in source
    doc = ast.get_docstring(tree)
    assert "Pedro Arilla" in doc and "Apache-2.0" in doc
    assert all(
        word not in doc.lower()
        for word in ("archived", "unresolved", "draft", "issue 122")
    )
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            assert node.returns is not None, node.name
            assert all(arg.annotation for arg in node.args.args if arg.arg != "self"), (
                node.name
            )


def test_real_app_imports() -> None:
    """Check the real Fly aliases against the App installed by the gate."""
    check_real_app_names(
        app_names_used([ROOT / "Scripts" / name for name in STANDALONE])
    )


@pytest.mark.parametrize("selected", [False, True])
@pytest.mark.parametrize("closed", [False, True])
def test_retraction_exact_coordinates_and_open_ends(
    contours_world: Any, selected: bool, closed: bool
) -> None:
    ns = load(PATHS[4])
    contour = Contour(
        contours_world,
        [(0, 0, 1), (25, 30, 0), (70, 40, 0), (100, 0, 1)],
        closed=closed,
    )
    for i, node in enumerate(contour.nodes()):
        node.selected = i == 3
    targets = ns["moves"](contour, selected)
    assert [(x, y) for _, x, y in targets] == (
        [(100, 0)] if selected else [(0, 0), (100, 0)]
    )
    editor = ns["RetractEditor"]()
    editor.write(NS(), [targets])
    assert editor.check([(NS(name="Light"), [targets])]) == []
    assert len(contour.nodes()) == 4


def test_retract_closing_segment_and_quadratic(contours_world: Any) -> None:
    ns = load(PATHS[4])
    contour = Contour(
        contours_world, [(10, 20, 1), (60, 50, 1), (50, 60, 0), (20, 30, 0)]
    )
    assert [(x, y) for _, x, y in ns["moves"](contour, False)] == [(60, 50), (10, 20)]
    contour.isTT = True
    assert ns["moves"](contour, False) == []
    assert ns["moves"](Contour(contours_world, []), False) == []


@pytest.mark.parametrize("closed,expected", [(True, [1, 3, 5]), (False, [1, 3, 5])])
def test_simplify_exact_alternation(
    contours_world: Any, closed: bool, expected: list[int]
) -> None:
    ns = load(PATHS[5])
    contour = Contour(contours_world, [(i, i % 2, 1) for i in range(7)], closed=closed)
    for node in contour.nodes():
        node.selected = True
    assert ns["removals"](contour) == expected
    contour.removeAt = lambda index: contour._nodes.pop(index)
    ns["SimplifyEditor"]().write(NS(), [(contour, expected, 4)])
    assert [node.x for node in contour.nodes()] == [0, 2, 4, 6]


@pytest.mark.parametrize("count", [0, 1, 2, 3, 4])
def test_simplify_keeps_minimum_polygon(contours_world: Any, count: int) -> None:
    ns = load(PATHS[5])
    contour = Contour(contours_world, [(i, 0, 1) for i in range(count)])
    for node in contour.nodes():
        node.selected = True
    removed = ns["removals"](contour)
    assert len(removed) <= max(0, count - 3)


def test_simplify_curves_kept(contours_world: Any) -> None:
    contour = Contour(contours_world, [(0, 0, 1), (1, 1, 0), (2, 1, 0), (3, 0, 1)])
    for node in contour.nodes():
        node.selected = True
    assert load(PATHS[5])["removals"](contour) == []


def test_serif_prefix_and_other_parts_preserved(
    components: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    for name in ("SerifLeft", "SerifRight", "serifLower", "stem"):
        glyph.layers[0].add(Shape(w, name))
    ns = load(PATHS[1])
    patch_app(
        monkeypatch,
        ns["writer"],
        "copy_problem",
        lambda package, owner, shape, master: "",
    )
    rows = ns["changes"](w.package, glyph, "Light", glyph.layers[0])
    assert [row.name for row in rows] == ["SerifLeft", "SerifRight"]
    assert all(row.edit is not None for row in rows)


@pytest.mark.parametrize("option,suffix", list(enumerate(("lf", "osf", "tf", "tosf"))))
def test_default_figure_mapping(components: Any, option: int, suffix: str) -> None:
    ns = load(PATHS[3])
    for name in ns["DIGITS"]:
        add_glyph(components, name)
        add_glyph(components, name + "." + suffix)
    assert ns["mappings"](components.package, option) == [
        (n, n + "." + suffix) for n in ns["DIGITS"]
    ]


@pytest.mark.parametrize("option", [-1, 4, 999])
def test_default_figures_invalid_and_missing(components: Any, option: int) -> None:
    ns = load(PATHS[3])
    with pytest.raises(ValueError):
        ns["mappings"](components.package, option)
    with pytest.raises(ValueError, match="Missing"):
        ns["mappings"](components.package, 0)
    assert components.notifications() == []


def test_unicase_uses_unicode_instead_of_name_guess(components: Any) -> None:
    w = components
    add_glyph(w, "customLower", 0x61)
    add_glyph(w, "customUpper", 0x41)
    add_glyph(w, "germandbls", 0xDF)
    assert load(PATHS[2])["mappings"](w.package) == [("customUpper", "customLower")]


def test_group_membership_copies_both_sides(components: Any) -> None:
    from fontlabapp.studios.derived_glyphs import _component_sets

    w = components
    w.groups["Light"] = {
        "base": (["a", "b"], "KernLeft"),
        "target": (["A", "B"], "KernRight"),
        "fea": (["A"], "FeaClass"),
    }
    planned = _component_sets.group_plan(w.package, [("A", "a")])
    assert planned["Light"] == {
        "base": (["a", "b", "A"], "KernLeft"),
        "target": (["B"], "KernRight"),
    }
    assert w.groups["Light"]["target"][0] == ["A", "B"], "preview must not write"


def test_component_preflight_cycles_and_autos(components: Any) -> None:
    from fontlabapp.studios.derived_glyphs import _component_sets

    w = components
    a, upper = add_glyph(w, "a"), add_glyph(w, "A")
    a.layers[0].add(Shape(w, "A"))
    with pytest.raises(ValueError, match="circular"):
        _component_sets.prepare(w.package, [("A", "a")])
    a.layers[0].shapes.clear()
    upper.layers[0].autoLayer = True
    with pytest.raises(ValueError, match="auto"):
        _component_sets.prepare(w.package, [("A", "a")])
    assert w.notifications() == []


@pytest.mark.parametrize("relative", [PATHS[2]])
def test_component_write_one_deep_notification(
    components: Any, monkeypatch: pytest.MonkeyPatch, relative: str
) -> None:
    w = components
    add_glyph(w, "a")
    upper = add_glyph(w, "A")
    for layer in upper.layers:
        layer.add(Shape(w, "old"))
    ns = load(relative)
    for layer in w.package.findName("a").layers:
        layer.advanceWidth = 650
    prototype(w)
    count = ns["apply_pairs"](w.package, [("A", "a")])
    assert count == 2
    calls = w.notifications()
    assert len(calls) == 1 and calls[0][4] == (True,)
    assert calls[0][3][-3:] == [*upper.layers, upper], (
        "layers and glyph share one notification"
    )
    assert all(layer.advanceWidth == 650 for layer in upper.layers)
    assert all(
        [s.shapeData.componentGlyph for s in layer.shapes] == ["a"]
        for layer in upper.layers
    )


@pytest.mark.parametrize("relative", [PATHS[2]])
def test_pending_updates_allow_component_write(
    components: Any, monkeypatch: pytest.MonkeyPatch, relative: str, capsys
) -> None:
    w = components
    add_glyph(w, "a")
    add_glyph(w, "A")
    ns = load(relative)
    prototype(w)
    w.pending = [5]
    ns["apply_pairs"](w.package, [("A", "a")])
    assert w.pending == [5] and w.notifications()
    output = capsys.readouterr().out
    assert (
        "(5,)" in output
        and "Queued glyph ids:" in output
        and "1 other glyph" in output
        and "modification dates" in output
    )


def test_reset_scope_and_exact_fields(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    glyph.layers[0].anchors = ["top"]
    ns = load(PATHS[0])
    jobs = ns["scope"](w.package, ["A", "A"], False, False)
    assert jobs == [(glyph, glyph.layers[0])]
    assert ns["clean"](w.package, jobs, {"anchors", "guides", "marks", "metrics"}) == 1
    first, second = glyph.layers
    assert (first.anchors, first.guidelines, first.advanceWidth, glyph.mark) == (
        [],
        [],
        600,
        0,
    )
    assert second.advanceWidth == 500 and second.guidelines == ["guide"]
    assert len(w.notifications()) == 1
    assert w.notifications()[0][3][-1] is glyph


@pytest.mark.parametrize("failure", ["empty", "unknown", "locked", "auto", "pending"])
def test_reset_refusals_before_history(components: Any, failure: str, capsys) -> None:
    w = components
    glyph = add_glyph(w, "A")
    ns = load(PATHS[0])
    options = {"anchors"}
    if failure == "empty":
        options = set()
    elif failure == "unknown":
        options = {"not-a-field"}
    elif failure == "locked":
        glyph.layers[0].isLocked = True
    elif failure == "auto":
        glyph.layers[0].autoLayer = True
    else:
        w.pending = [7]
    if failure == "pending":
        ns["clean"](w.package, [(glyph, glyph.layers[0])], options)
        assert w.pending == [7] and w.notifications()
        output = capsys.readouterr().out
        assert (
            "(7,)" in output
            and "Queued glyph ids:" in output
            and "1 other glyph" in output
            and "modification dates" in output
        )
        return
    with pytest.raises(ValueError):
        ns["clean"](w.package, [(glyph, glyph.layers[0])], options)
    assert not w.notifications()


def test_reset_partial_failure_has_undo_hint(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")

    def fail() -> None:
        raise RuntimeError("injected failure")

    glyph.layers[0].clearAnchors = fail
    with pytest.raises(
        RuntimeError, match="Native changes may remain; use Edit > Undo"
    ):
        load(PATHS[0])["clean"](w.package, [(glyph, glyph.layers[0])], {"anchors"})
    assert len(w.notifications()) == 1


@pytest.mark.parametrize("relative", PATHS[:1] + PATHS[2:4])
def test_custom_panel_lifetime_and_native_members(
    components: Any, relative: str, request
) -> None:
    if relative in STUDIOS:
        panel = request.getfixturevalue("derived")(relative)
        shell = panel.tool.shell
        assert shell.connections
        shell.close()
        assert shell.closed and panel.grid.closed and not shell.connections
        return
    ns = load(relative)
    window = ns["panel_type"]()()
    assert window._connections
    event = NS(accept=lambda: None)
    window.closeEvent(event)
    assert window._connections == []


@pytest.mark.parametrize("relative", PATHS)
def test_panel_classes_do_not_shadow_native_members(relative: str) -> None:
    tree = ast.parse(current_path(relative).read_text())
    prohibited = {
        "render",
        "size",
        "layout",
        "update",
        "font",
        "move",
        "statusBar",
        "parent",
        "width",
        "height",
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and "Panel" in node.name:
            assert (
                not {
                    child.name
                    for child in node.body
                    if isinstance(child, ast.FunctionDef)
                }
                & prohibited
            )


@pytest.mark.parametrize("relative", [PATHS[2]])
def test_component_write_checks_groups_and_preserves_outline_policy(
    components: Any, monkeypatch: pytest.MonkeyPatch, relative: str
) -> None:
    w = components
    add_glyph(w, "a")
    upper = add_glyph(w, "A")
    outline = Shape(w, contours=[[(0, 0, 1), (100, 0, 1), (100, 100, 1)]])
    upper.layers[0].add(outline)
    w.groups["Light"] = {
        "lower": (["a"], "KernBothSide"),
        "upper": (["A", "B"], "KernRight"),
    }
    ns = load(relative)
    for layer in w.package.findName("a").layers:
        layer.advanceWidth = 520
    prototype(w)
    assert ns["apply_pairs"](w.package, [("A", "a")]) == 2
    assert (
        inspect.signature(ns["apply_pairs"]).parameters["replace_contours"].default
        is True
    )
    assert outline not in upper.layers[0].shapes
    assert w.groups["Light"]["lower"] == (["a", "A"], "KernBothSide")
    assert w.groups["Light"]["upper"] == (["B"], "KernRight")
    assert len(w.notifications()) == 1


@pytest.mark.parametrize("relative", [PATHS[2]])
def test_component_failure_and_readback_diagnose_undo(
    components: Any, monkeypatch: pytest.MonkeyPatch, relative: str
) -> None:
    w = components
    add_glyph(w, "a")
    upper = add_glyph(w, "A")
    ns = load(relative)
    prototype(w)
    upper.layers[0].update = lambda: False
    with pytest.raises(
        RuntimeError, match="Native changes may remain; use Edit > Undo"
    ):
        ns["apply_pairs"](w.package, [("A", "a")])
    assert len(w.notifications()) == 1


def test_reset_groups_keeps_feature_classes(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    w.groups["Light"] = {"left": (["A", "B"], "KernLeft"), "fea": (["A"], "FeaClass")}
    ns = load(PATHS[0])
    ns["clean"](w.package, [(glyph, glyph.layers[0])], {"groups"})
    assert w.groups["Light"] == {
        "left": (["B"], "KernLeft"),
        "fea": (["A"], "FeaClass"),
    }
    assert len(w.notifications()) == 1 and w.notifications()[0][4] == (True,)


@pytest.mark.parametrize("with_view", [False, True])
def test_reset_auxiliary_removal_keeps_master_carrier(
    components: Any, with_view: bool
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    auxiliary = glyph.findLayerCreate("Light@ backup")
    auxiliary.id, auxiliary.isNull = id(auxiliary), False
    auxiliary.isMaskLayer = auxiliary.isService = auxiliary.isLocked = False
    auxiliary.getMaskLayer = auxiliary.getImgLayer = lambda create: None
    glyph.removeLayer = lambda layer: glyph.by_master.pop(layer.name)
    if with_view:
        component = Shape(w, "a")
        embed(glyph, auxiliary, [component])
    ns = load(PATHS[0])
    jobs = ns["scope"](w.package, ["A"], False, True)
    assert len(jobs) == 2
    ns["clean"](w.package, jobs, {"auxiliary"})
    assert glyph.findLayer("Light@ backup") is None
    objects = w.notifications()[0][3]
    assert objects[-2:] == [glyph.layers[0], glyph]
    if with_view:
        assert objects[0] is component
    else:
        assert len(objects) == 2


def test_reset_auxiliary_preview_tracks_embedded_mask_changes(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    layer = glyph.findLayerCreate("Light@ backup")
    layer.id, layer.isMaskLayer, layer.guidelines = id(layer), False, []
    layer.getMaskLayer = lambda create: None
    view = embed(glyph, layer, [Shape(w)])
    fingerprint = load(PATHS[0])["fingerprint"]
    args = w.package, [(glyph, layer)], {"auxiliary"}
    before = fingerprint(*args)
    view.shapes[:] = [Shape(w)]
    assert fingerprint(*args) != before


def test_reset_when_mask_added_after_preview_then_plan_changes(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    layer = glyph.layers[0]
    fingerprint = load(PATHS[0])["fingerprint"]
    args = w.package, [(glyph, layer)], {"backgrounds"}
    before = fingerprint(*args)
    embed(glyph, layer, [Shape(w)])
    assert fingerprint(*args) != before


@pytest.mark.parametrize("single", [True, False])
def test_reset_embedded_background_keeps_owner(components: Any, single: bool) -> None:
    w = components
    glyph = add_glyph(w, "A")
    if single:
        del glyph.by_master["Bold"]
    layer = glyph.layers[0]
    layer.anchors = ["top"]
    outline = layer.add(Shape(w))
    component = Shape(w, "a")
    embed(glyph, layer, [component])
    clean = load(PATHS[0])["clean"]
    assert clean(w.package, [(glyph, layer)], {"backgrounds"}) == 1
    assert layer.getMaskLayer(False) is None
    assert glyph.layers[0] is layer
    assert layer.shapes == [outline] and layer.anchors == ["top"]
    assert len(w.notifications()) == 1
    objects = w.notifications()[0][3]
    assert component in objects and objects[-2] is layer and objects[-1] is glyph


@pytest.mark.parametrize("flag", ["autoLayer", "isLocked"])
def test_reset_embedded_background_refuses_protected_owner(
    components: Any, flag: str
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    for layer in glyph.layers:
        embed(glyph, layer)
    setattr(glyph.layers[-1], flag, True)
    jobs = [(glyph, layer) for layer in glyph.layers]
    with pytest.raises(ValueError, match="automatic or locked"):
        load(PATHS[0])["clean"](w.package, jobs, {"backgrounds"})
    assert all(layer.hasEmbeddedMask for layer in glyph.layers)
    assert not w.notifications()


@pytest.mark.parametrize("with_view", [False, True])
def test_reset_separate_background_removes_only_masks(
    components: Any, with_view: bool
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    layer = glyph.layers[0]
    mask = glyph.findLayerCreate("mask.Light")
    mask.id, mask.isLocked = id(mask), False
    mask.isMaskLayer = mask.isService = True
    layer.getMaskLayer = lambda create: glyph.findLayer(mask.name)
    glyph.removeLayer = lambda item: glyph.by_master.pop(item.name)
    if with_view:
        layer.glyph = glyph
        mask.getMaskLayer = lambda create: layer
        embed(glyph, layer, [Shape(w)])
    load(PATHS[0])["clean"](w.package, [(glyph, layer)], {"backgrounds"})
    assert layer.getMaskLayer(False) is None
    assert glyph.layers[0] is layer
    assert w.notifications()[0][3] == [layer, glyph]


def test_reset_shared_mask_scope_refuses(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    mask = NS(id=98765, isNull=False, autoLayer=False, isLocked=False)
    for layer in glyph.layers:
        layer.getMaskLayer = lambda create: mask
    with pytest.raises(ValueError, match="shared backgrounds"):
        load(PATHS[0])["clean"](w.package, [(glyph, glyph.layers[0])], {"backgrounds"})
    assert not w.notifications()


@pytest.mark.parametrize("relative", [PATHS[4], PATHS[5]])
def test_outline_apply_uses_real_history_one_notification(
    contours_world: Any, relative: str
) -> None:
    w = contours_world
    glyph = w.glyph("A")
    layer = glyph.layers[0]
    ns = load(relative)
    contour = Contour(w, [(i * 10, 0, 1) for i in range(7)])
    for node in contour.nodes():
        node.selected = True
    if relative == PATHS[4]:
        node = contour.nodes()[1]
        edits, editor = [[(node, 0.0, 0.0)]], ns["RetractEditor"]()
    else:
        contour.removeAt = lambda index: contour._nodes.pop(index)
        edits, editor = [(contour, [1, 3, 5], 4)], ns["SimplifyEditor"]()
    result = ns["writer"].apply_work(
        [(glyph, layer, edits)],
        ns["TITLE"],
        ns["writer"].history.auto_facts(()),
        editor,
    )
    assert result["layers"] == 1
    assert len(w.notifications()) == 1
    assert w.notifications()[0][3] == [layer, glyph]


@pytest.mark.parametrize("relative", PATHS[:1] + PATHS[2:4])
def test_no_font_panel_refuses_cleanly(components: Any, relative: str, request) -> None:
    components.no_font = True
    if relative in STUDIOS:
        panel = request.getfixturevalue("derived")(relative)
        assert not panel.apply_button.isEnabled() and "font" in panel.subtitle.text().lower()
        assert not components.notifications()
        return
    window = load(relative)["panel_type"]()()
    window.execute()
    assert "font" in window.status.text.lower()
    assert not components.notifications()


@pytest.mark.parametrize("relative", STANDALONE)
@pytest.mark.parametrize("error_type", [ValueError, RuntimeError, TimeoutError])
def test_main_reports_startup_failure(
    components: Any,
    monkeypatch: pytest.MonkeyPatch,
    relative: str,
    error_type: type[Exception],
) -> None:
    ns = load(relative)
    parent = sys.modules["fontlab"].MainWindow()
    monkeypatch.setattr(sys.modules["fontlab"], "MainWindow", lambda: parent)
    seen = []
    sys.modules["PythonQt"].QtGui.QMessageBox = message_box_type(
        warning=lambda *args: seen.append(args)
    )

    def fail(dialog_type: type, key: str) -> None:
        raise error_type("injected startup failure")

    patch_app(monkeypatch, ns["scripting"], "show_script_dialog", fail)
    assert ns["main"]() is None
    assert seen[0][-1] == "injected startup failure"
    box = assert_owned_message(sys.modules["PythonQt"].QtGui.QMessageBox)
    assert box.title == ns["TITLE"]
    assert box.parent is parent
    assert not components.notifications()


@pytest.mark.parametrize(
    "problem", ["missing", "locked", "base-auto", "empty", "masters"]
)
def test_prepare_additional_refusals(components: Any, problem: str) -> None:
    from fontlabapp.studios.derived_glyphs import _component_sets

    w = components
    lower, upper = add_glyph(w, "a"), add_glyph(w, "A")
    pairs = [("A", "a")]
    if problem == "missing":
        lower.by_master.pop("Bold")
    elif problem == "locked":
        upper.layers[0].isLocked = True
    elif problem == "base-auto":
        dependent = add_glyph(w, "Aacute")
        dependent.layers[0].autoLayer = True
        dependent.layers[0].add(Shape(w, "A"))
    elif problem == "empty":
        pairs = []
    else:
        w.package.masters = []
    with pytest.raises(ValueError):
        _component_sets.prepare(w.package, pairs)
    assert not w.notifications()


@pytest.mark.parametrize("masters_only,expected", [(False, 3), (True, 2)])
def test_sticker_scope_preserves_other_shapes(
    components: Any, masters_only: bool, expected: int
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    auxiliary = glyph.findLayerCreate("Light@ backup")
    auxiliary.id, auxiliary.isLocked = id(auxiliary), False
    auxiliary.isMaskLayer = False
    auxiliary.getMaskLayer = lambda create: None
    for layer in glyph.layers:
        sticker, outline = Shape(w), Shape(w, contours=[])
        sticker.shapeType, outline.shapeType = 4, 1
        sticker.sticker = NS(text="note")
        layer.add(sticker)
        layer.add(outline)
    from fly.ap.masters.layers import stickers

    plan = stickers.preview(w.package, ["A"], masters_only)
    assert len(plan.rows) == expected
    assert stickers.remove(plan) == {
        "pending_note": "",
        "pending_updates": (),
        "stickers": expected,
        "layers": expected,
    }
    assert all(
        any(shape.shapeType == 1 for shape in layer.shapes) for layer in glyph.layers
    )
    assert len(w.notifications()) == 1


@pytest.mark.parametrize("kinds", [[1, 4, 8], ["ShapeC", "ShapeSticker", "ShapeImage"]])
def test_reset_stickers_option_preserves_images_and_contours(
    components: Any, kinds: list[Any]
) -> None:
    """FontLab 9.2 gives the type as text, older versions as a number."""
    w = components
    glyph = add_glyph(w, "A")
    for kind in kinds:
        shape = Shape(w)
        shape.shapeType = kind
        glyph.layers[0].add(shape)
    load(PATHS[0])["clean"](w.package, [(glyph, glyph.layers[0])], {"stickers"})
    assert [shape.shapeType for shape in glyph.layers[0].shapes] == [
        kinds[0],
        kinds[2],
    ]


def test_reset_dialog_help_and_empty_selection(components: Any) -> None:
    from PySide6 import QtCore, QtWidgets
    from fly.ap.ui import missing_help

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    qt = sys.modules["PythonQt"]
    qt.QtCore, qt.QtGui = QtCore, QtWidgets
    w = components
    add_glyph(w, "A")
    add_glyph(w, "B")
    ns = load(PATHS[0])
    panel = ns["panel_type"]()()
    try:
        panel.show()
        app.processEvents()
        assert missing_help(panel) == []
        assert all(label.statusTip() for label in panel.findChildren(QtWidgets.QLabel))
        assert panel.focusWidget() is not None
        assert "Select glyphs" in panel.status.text()
        panel.switches["anchors"].click()
        panel.inspect_scope()
        assert not panel.clear_button.isEnabled()
        w.selected = ["A"]
        panel.inspect_scope()
        assert panel.clear_button.isEnabled()
        assert panel.clear_button.text() == "Clear anchors"
        assert "anchors" in panel.clear_button.statusTip()
        assert "1 glyph," in panel.status.text()
        panel.layer_choice.setCurrentIndex(1)
        assert not panel.clear_button.isEnabled()
        for control in panel.switches.values():
            control.setChecked(True)
        panel.inspect_scope()
        app.processEvents()
        assert panel.clear_button.height() >= panel.clear_button.sizeHint().height()
        assert missing_help(panel) == []
        for label in ns["OPTIONS"].values():
            assert label.lower() in " ".join(panel.clear_button.text().split())
            assert label.lower() in panel.clear_button.statusTip()
        w.selected = []
        panel.inspect_scope()
        assert not panel.clear_button.isEnabled()
        assert "Select glyphs" in panel.status.text()
        assert not w.notifications()
    finally:
        panel.close()


def test_reset_without_font_explains_how_to_start(components: Any) -> None:
    components.no_font = True
    panel = load(PATHS[0])["panel_type"]()()
    assert "Open a font" in panel.status.text
    assert not panel.clear_button.enabled
    assert not components.questions and not components.notifications()


@pytest.mark.parametrize("answer", [0, 16, -1])
def test_reset_requires_preview_then_default_no_confirmation(
    components: Any, answer: int
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    ns = load(PATHS[0])
    panel = ns["panel_type"]()()
    panel.glyph_choice.setCurrentIndex(1)
    panel.switches["marks"].setChecked(True)
    panel.execute()
    assert not w.notifications() and not w.questions
    panel.inspect_scope()
    assert panel.clear_button.enabled
    w.answers.append(answer)
    panel.execute()
    assert not w.notifications()
    assert (
        "owned font" in w.questions[-1][2] and "1 glyph, 1 layer" in w.questions[-1][2]
    )
    assert "Clear colour marks" in w.questions[-1][2]
    assert w.questions[-1][-1] == 0
    assert_owned_message(sys.modules["PythonQt"].QtGui.QMessageBox)
    w.answers.append(1)
    panel.execute()
    assert len(w.notifications()) == 1 and glyph.mark == 0
    assert not panel.clear_button.enabled


def test_reset_changed_scope_and_confirmation_race_refuse(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    ns = load(PATHS[0])
    panel = ns["panel_type"]()()
    panel.glyph_choice.setCurrentIndex(1)
    panel.switches["marks"].setChecked(True)
    panel.inspect_scope()
    panel.switches["metrics"].setChecked(True)
    panel.execute()
    assert not w.notifications()
    panel.inspect_scope()

    def question(*args: Any) -> int:
        glyph.layers[0].anchors.append("changed")
        return 1

    sys.modules["PythonQt"].QtGui.QMessageBox.question = question
    panel.execute()
    assert not w.notifications() and "changed" in panel.status.text.lower()


def test_reset_metadata_allows_auto_composite_bases(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    auto = add_glyph(w, "Aacute")
    auto.layers[0].autoLayer = True
    auto.layers[0].add(Shape(w, "A"))
    assert (
        load(PATHS[0])["clean"](w.package, [(glyph, glyph.layers[0])], {"marks"}) == 1
    )
    assert glyph.mark == 0 and len(w.notifications()) == 1


def test_simplify_selection_maps_to_other_master(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    for layer in glyph.layers:
        shape = Shape(w)
        shape.shapeData.referenceCount = 1
        contour = Contour(w, [(i, 0, 1) for i in range(7)])
        for node in contour.nodes():
            node.selected = layer.name == "Light"
        shape.contours = [contour]
        layer.add(shape)
    ns = load(PATHS[5])
    rows = ns["changes"](glyph.layers[1], glyph.layers[0])
    assert rows[0].edit[1] == [1, 3, 5]


@pytest.mark.parametrize(
    "lower,extra,upper,expected",
    [("i", "ı", "I", "i"), ("s", "ſ", "S", "s"), ("σ", "ς", "Σ", "σ")],
)
def test_unicase_keeps_first_canonical_mapping(
    components: Any, lower: str, extra: str, upper: str, expected: str
) -> None:
    w = components
    add_glyph(w, extra, ord(extra))
    add_glyph(w, upper, ord(upper))
    add_glyph(w, lower, ord(lower))
    rows = load(PATHS[2])["survey"](w.package)
    assert [(r.target, r.source) for r in rows if not r.note] == [(upper, expected)]
    assert any(r.source == extra and "kept" in r.note for r in rows)


def test_unicase_missing_uppercase_is_listed_not_invented(components: Any) -> None:
    add_glyph(components, "micro", 0xB5)
    rows = load(PATHS[2])["survey"](components.package)
    assert len(rows) == 1 and rows[0].note and not rows[0].target


def test_unicase_duplicate_unicode_keeps_first_name(components: Any) -> None:
    w = components
    add_glyph(w, "a.alt", 0x61)
    add_glyph(w, "A", 0x41)
    add_glyph(w, "a", 0x61)
    rows = load(PATHS[2])["survey"](w.package)
    assert [(row.target, row.source) for row in rows if not row.note] == [("A", "a")]
    assert any(row.source == "a.alt" and row.note.startswith("kept") for row in rows)


@pytest.mark.parametrize("answer", [0, 16, -1])
def test_unicase_preview_confirmation_and_race(
    components: Any, derived, monkeypatch: pytest.MonkeyPatch, answer: int
) -> None:
    w = components
    add_glyph(w, "a", 0x61)
    add_glyph(w, "A", 0x41)
    prototype(w)
    ns = load(PATHS[2])
    calls = []
    monkeypatch.setitem(
        ns,
        "apply_pairs",
        lambda *a, **kw: calls.append(a) or 2,
    )
    panel = derived(PATHS[2])
    assert not panel.apply_button.isEnabled()
    panel.apply()
    assert not calls and not w.questions
    panel.preview()
    w.answers.append(answer)
    panel.apply()
    assert_owned_message(w.qt.QtGui.QMessageBox)
    assert not calls and w.questions[-1][-1] == 0
    assert "owned font" in w.questions[-1][2] and "1 glyph," in w.questions[-1][2]
    w.answers.append(1)
    panel.apply()
    assert len(calls) == 1 and not panel.apply_button.isEnabled()
    panel.preview()

    def race(*args: Any) -> int:
        add_glyph(w, "b", 0x62)
        add_glyph(w, "B", 0x42)
        return 1

    w.qt.QtGui.QMessageBox.question = race
    panel.apply()
    assert len(calls) == 1 and "changed" in panel.status.text().lower()


def test_figure_contour_switch_defaults_off_and_preserves_anchors(
    components: Any, derived, monkeypatch: pytest.MonkeyPatch
) -> None:
    w = components
    ns = load(PATHS[3])
    for name in ns["DIGITS"]:
        add_glyph(w, name)
        add_glyph(w, name + ".lf")
    prototype(w, "zero.lf")
    calls = []
    monkeypatch.setitem(
        ns, "write_components", lambda *args, **kwargs: calls.append(kwargs) or 20
    )
    panel = derived()
    assert not panel.replace_contours.isChecked()
    for enabled in (False, True):
        panel.replace_contours.setChecked(enabled)
        assert panel.apply()
        assert calls[-1]["replace_contours"] is enabled
        assert not calls[-1]["clear_anchors"] and not calls[-1]["allow_rebuild"]
        assert calls[-1]["report"] == []
        assert calls[-1]["disclosure"] == {"pending_updates": (), "pending_note": ""}
    assert len(calls) == 2


@pytest.mark.parametrize("relative", PATHS[2:4])
def test_component_tools_keep_existing_targets_without_prototype(
    components: Any, relative: str
) -> None:
    w = components
    add_glyph(w, "a")
    target = add_glyph(w, "A")
    # Existing targets must stay untouched without a measured safe prototype.
    ns = load(relative)
    kept = []
    assert ns["apply_pairs"](w.package, [("A", "a")], kept=kept) == 0
    assert len(kept) == 1 and "A: kept" in kept[0] and "no plain" in kept[0]
    assert all(not layer.shapes for layer in target.layers)
    assert not w.notifications()


def test_no_script_uses_raw_glyph_insertion() -> None:
    for relative in PATHS:
        tree = ast.parse(current_path(relative).read_text())
        assert not any(
            isinstance(node, ast.Attribute) and node.attr == "addGlyph"
            for node in ast.walk(tree)
        )


def test_native_fake_constructors_reject_optional_positionals(components: Any) -> None:
    def node(point: Any, *, nodeType: str = "on") -> Any:
        return NS(point=point, nodeType=nodeType)

    def contour(nodes: list[Any], *, closed: bool = True) -> Any:
        return NS(nodes=nodes, closed=closed)

    sys.modules["fontlab"].flNode = node
    sys.modules["fontlab"].flContour = contour
    with pytest.raises(TypeError):
        sys.modules["fontlab"].flNode((0, 0), "off")
    with pytest.raises(TypeError):
        sys.modules["fontlab"].flContour([], True)


@pytest.mark.parametrize("relative", PATHS[2:4])
def test_first_components_created_in_add_glyph_data(
    components: Any, relative: str
) -> None:
    w = components
    source = add_glyph(w, "a")
    for layer in source.layers:
        layer.advanceWidth = 620
    assert load(relative)["apply_pairs"](w.package, [("A", "a")]) == 2
    target = w.package.findName("A")
    assert target is not None
    for layer in target.layers:
        assert layer.advanceWidth == 620
        assert [s.shapeData.componentGlyph for s in layer.shapes] == ["a"]
        assert all(s.shapeData.componentLayer == "" for s in layer.shapes)
    additions = [args for tool, args in w.calls if tool == "set_glyph"]
    assert len(additions) == 1 and additions[0]["create"] is True
    assert all(
        layer["elements"][0]["component"]["glyphName"] == "a"
        for layer in additions[0]["glyph_data"]["layers"]
    )
    assert not w.notifications(), (
        "Components in Add Glyph data need no extra outline step"
    )


def test_missing_prototype_keeps_existing_but_creates_other_targets(
    components: Any,
) -> None:
    w = components
    add_glyph(w, "a")
    upper = add_glyph(w, "A")
    kept = []
    assert (
        load(PATHS[2])["apply_pairs"](w.package, [("A", "a"), ("new", "a")], kept=kept)
        == 2
    )
    assert len(kept) == 1 and kept[0].startswith("A: kept;")
    assert all(not layer.shapes for layer in upper.layers)
    assert w.package.findName("new") is not None
    assert not w.notifications()


def test_existing_components_use_real_app_builder_and_one_commit(
    components: Any,
) -> None:
    w = components
    add_glyph(w, "a")
    upper = add_glyph(w, "A")
    original = prototype(w)
    assert load(PATHS[2])["apply_pairs"](w.package, [("A", "a")]) == 2
    assert len(w.notifications()) == 1
    assert all(layer.shapes[0].id != original.id for layer in upper.layers)
    assert all(
        layer.shapes[0].shapeData.componentLayer == layer.name for layer in upper.layers
    )
    assert original.shapeData.componentLayer == "", "Prototype must stay untouched"


def test_mixed_new_and_existing_components_commit_after_add_glyph(
    components: Any,
) -> None:
    w = components
    add_glyph(w, "a")
    add_glyph(w, "A")
    prototype(w)
    assert load(PATHS[2])["apply_pairs"](w.package, [("A", "a"), ("new", "a")]) == 4
    actions = [event[0] for event in w.events]
    assert actions.index("add-glyph") < actions.index("notify")
    assert actions.count("notify") == 1


def test_new_digit_creation_sets_unicode_through_real_app(components: Any) -> None:
    w = components
    ns = load(PATHS[3])
    for name in ns["DIGITS"]:
        add_glyph(w, name + ".lf")
    assert ns["apply_pairs"](w.package, ns["mappings"](w.package)) == 20
    assert all(
        w.codes[name] == [ord("0") + index] for index, name in enumerate(ns["DIGITS"])
    )
    assert len([call for call in w.calls if call[0] == "set_glyph"]) == 10
    assert not w.notifications()


def test_app_double_signature_check_rejects_variadic_capture(
    components: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    import fly.ap.glyphs.catalog.model as catalog

    with pytest.raises(AssertionError, match="signature mismatch"):
        patch_app(monkeypatch, catalog, "capture", lambda **kw: None)


def test_component_scripts_do_not_clone_or_retarget_components_privately() -> None:
    for relative in PATHS[2:4]:
        tree = ast.parse(current_path(relative).read_text())
        assert not any(
            isinstance(n, ast.Attribute) and n.attr == "clone" for n in ast.walk(tree)
        )
        assert not any(
            isinstance(n, ast.Assign)
            and any(
                isinstance(t, ast.Attribute)
                and t.attr in {"componentGlyph", "componentLayer"}
                for t in n.targets
            )
            for n in ast.walk(tree)
        )


def test_component_preview_never_clones_native_shapes(components: Any) -> None:
    w = components
    add_glyph(w, "a", 0x61)
    add_glyph(w, "A", 0x41)
    shape = prototype(w)

    def refuse_clone() -> Any:
        raise AssertionError("Preview must not clone components")

    shape.clone = refuse_clone
    ns = load(PATHS[2])
    rows = ns["component_rows"](w.package, ns["survey"](w.package))
    assert len(rows) == 1 and not rows[0].note
    assert not w.notifications()


def test_new_target_auto_candidates_need_explicit_consent(components: Any) -> None:
    w = components
    add_glyph(w, "a")
    auto = add_glyph(w, "other.sc")
    auto.layers[0].autoLayer = True
    ns = load(PATHS[2])
    kept = []
    assert ns["apply_pairs"](w.package, [("a.sc", "a")], kept=kept) == 0
    assert "may rebuild auto other.sc" in kept[0]
    assert w.package.findName("a.sc") is None
    assert ns["apply_pairs"](w.package, [("a.sc", "a")], allow_rebuild=True) == 2
    assert w.package.findName("a.sc") is not None
    assert not w.notifications(), "Never notify an auto layer"


def test_locked_target_kept_while_other_existing_target_changes(
    components: Any,
) -> None:
    w = components
    add_glyph(w, "a")
    locked = add_glyph(w, "A")
    locked.layers[0].isLocked = True
    eligible = add_glyph(w, "B")
    prototype(w)
    kept = []
    assert (
        load(PATHS[2])["apply_pairs"](w.package, [("A", "a"), ("B", "a")], kept=kept)
        == 2
    )
    assert len(kept) == 1 and "A" in kept[0] and "locked" in kept[0]
    assert all(not layer.shapes for layer in locked.layers)
    assert all(
        layer.shapes[0].shapeData.componentGlyph == "a" for layer in eligible.layers
    )
    assert len(w.notifications()) == 1


def test_new_target_groups_share_one_metadata_commit_after_add(components: Any) -> None:
    w = components
    add_glyph(w, "a")
    w.groups["Light"] = {"left": (["a"], "KernLeft")}
    assert load(PATHS[2])["apply_pairs"](w.package, [("new", "a")]) == 2
    assert w.groups["Light"]["left"] == (["a", "new"], "KernLeft")
    assert len(w.notifications()) == 1
    assert w.notifications()[0][3][-2:] == [
        w.package.findName("new").findLayer("Light"),
        w.package.findName("new"),
    ]
    assert [e[0] for e in w.events].index("add-glyph") < [e[0] for e in w.events].index(
        "notify"
    )


def test_figure_panel_explains_both_undo_steps(components: Any, derived) -> None:
    panel = derived(bind=True)
    button = panel.tool.shell.apply_button
    assert "Each new glyph has its own Undo step" in button.statusTip()
    assert "existing digits and kerning classes take one more" in button.statusTip()


@pytest.mark.parametrize("relative", PATHS[2:4])
@pytest.mark.parametrize("consent", [False, True])
def test_add_glyph_diagnostics_and_consent_reach_component_results(
    components: Any, relative: str, consent: bool
) -> None:
    w = components
    add_glyph(w, "a")
    upper = add_glyph(w, "A")
    auto = add_glyph(w, "onehalf")
    auto.layers[0].autoLayer = True
    prototype(w)
    w.after_create = lambda glyph: setattr(auto.layers[0], "advanceWidth", 777)
    report = []
    ns = load(relative)
    if consent:
        assert (
            ns["apply_pairs"](
                w.package, [("A", "a"), ("new", "a")], allow_rebuild=True, report=report
            )
            == 4
        )
        assert any(
            "Auto glyph onehalf · Light changed after the write" in text
            for text in report
        )
        assert any("new" in text and "glyph" in text for text in report)
        assert len(w.notifications()) == 1
        notified = w.notifications()[0][3]
        assert all(layer not in notified for layer in w.package.findName("new").layers)
        assert all(layer in notified for layer in upper.layers)
        assert all(layer not in notified for layer in auto.layers)
    else:
        with pytest.raises(RuntimeError) as error:
            ns["apply_pairs"](w.package, [("A", "a"), ("new", "a")], report=report)
        assert "Auto glyph onehalf · Light changed after the write" in str(error.value)
        assert "new glyphs that exist now: new" in str(error.value)
        assert "Native changes may remain; use Edit > Undo." in str(error.value)
        assert not w.notifications()
        assert all(not layer.shapes for layer in upper.layers)


@pytest.mark.parametrize("relative", PATHS[2:4])
def test_commit_refusal_after_add_glyph_names_the_new_glyph(
    components: Any, relative: str
) -> None:
    w = components
    add_glyph(w, "a")
    add_glyph(w, "A")
    prototype(w)

    def new_auto(glyph: Any) -> None:
        auto = add_glyph(w, "newAuto")
        auto.layers[0].autoLayer = True
        auto.layers[0].add(Shape(w, "A"))

    w.after_create = new_auto
    with pytest.raises(RuntimeError) as error:
        load(relative)["apply_pairs"](w.package, [("A", "a"), ("new", "a")])
    assert "new glyphs that exist now: new" in str(error.value)
    assert "Edit > Undo" in str(error.value)
    assert w.package.findName("new") is not None
    assert not w.notifications()


@pytest.mark.parametrize("relative", PATHS[2:4])
def test_component_consent_releases_existing_auto_bases(
    components: Any, relative: str
) -> None:
    w = components
    add_glyph(w, "a")
    add_glyph(w, "A")
    auto = add_glyph(w, "Aacute")
    auto.layers[0].autoLayer = True
    auto.layers[0].add(Shape(w, "A"))
    prototype(w)
    ns = load(relative)
    assert ns["apply_pairs"](w.package, [("A", "a")]) == 0
    assert ns["apply_pairs"](w.package, [("A", "a")], allow_rebuild=True) == 2
    assert len(w.notifications()) == 1
    assert all(layer not in w.notifications()[0][3] for layer in auto.layers)


def sticker_panel(w: Any, *, whole: bool = True, masters: bool = True) -> Any:
    w.package.fgPackage = NS(glyphs=w.glyphs.values())
    panel = load(PATHS[0])["panel_type"]()()
    panel.glyph_choice.setCurrentIndex(int(whole))
    panel.master_choice.setCurrentIndex(1)
    panel.switches["stickers"].setChecked(True)
    panel.layer_choice.setCurrentIndex(int(not masters))
    return panel


def test_sticker_table_masks_unassociated_skips_and_actual_counts(
    components: Any,
) -> None:
    from fly.ap.ui import missing_help
    from PySide6 import QtCore, QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    qt = sys.modules["PythonQt"]
    qt.QtCore, qt.QtGui = QtCore, QtWidgets
    w = components
    glyph = add_glyph(w, "A")
    w.selected = ["A"]

    def sticker() -> Shape:
        shape = Shape(w)
        shape.shapeType = 4
        return shape

    light, bold = glyph.layers
    view = embed(glyph, light, [sticker(), sticker()])
    sketch = glyph.findLayerCreate("Sketch")
    sketch.id, sketch.isMaskLayer, sketch.isLocked = id(sketch), False, False
    sketch.getMaskLayer = lambda create: None
    separate = glyph.findLayerCreate("mask.Bold")
    separate.id, separate.isMaskLayer, separate.isLocked = id(separate), True, False
    bold.getMaskLayer = lambda create: separate
    for layer in (light, sketch, separate):
        layer.add(sticker())
    light.isLocked = True
    panel = sticker_panel(w, whole=False, masters=False)
    try:
        assert panel.layer_choice.currentText() == "All layers including backgrounds"
        panel.inspect_scope()
        assert missing_help(panel) == []
        assert panel.table.rowCount() == 4
        assert [
            [panel.table.item(row, col).text() for col in range(4)] for row in range(4)
        ] == [
            ["A", "Light", "1", "locked layer"],
            ["A", "Light (background)", "2", "locked layer"],
            ["A", "Sketch", "1", "Delete"],
            ["A", "mask.Bold", "1", "Delete"],
        ]
        panel.execute()
        assert panel.status.text() == "Removed 2 stickers from 2 layers."
        assert len(w.notifications()) == 1
        assert not separate.shapes and not sketch.shapes
        assert len(view.shapes) == 2 and len(light.shapes) == 1
        panel.inspect_scope()
        assert not panel.clear_button.isEnabled()
        light.isLocked = False
        panel.inspect_scope()
        panel.execute()
        assert panel.status.text() == "Removed 3 stickers from 2 layers."
        assert not view.shapes and not light.shapes
        assert len(w.notifications()) == 2
        panel.switches["marks"].setChecked(True)
        assert panel.layer_choice.currentText() == "All foreground layers"
        assert not panel.clear_button.isEnabled() and panel.table.isHidden()
    finally:
        panel.close()
        app.processEvents()


def test_sticker_confirmation_scope_change_refuses_and_combined_uses_one_step(
    components: Any,
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    sticker = glyph.layers[0].add(Shape(w))
    sticker.shapeType = 4
    panel = sticker_panel(w)
    panel.inspect_scope()

    def change_scope(*args: Any) -> int:
        panel.switches["guides"].setChecked(True)
        return 1

    box = sys.modules["PythonQt"].QtGui.QMessageBox
    box.question = change_scope
    panel.execute()
    assert not w.notifications() and sticker in glyph.layers[0].shapes
    assert "scope changed" in panel.status.text
    panel.inspect_scope()
    box.question = lambda *a: 1
    panel.execute()
    assert len(w.notifications()) == 1 and not glyph.layers[0].shapes
    assert all(not layer.guidelines for layer in glyph.layers)


@pytest.mark.parametrize("answer", [0, 16, -1])
def test_whole_font_stickers_require_preview_and_default_no_confirmation(
    components: Any,
    answer: int,
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    shape = Shape(w)
    shape.shapeType = 4
    glyph.layers[0].add(shape)
    panel = sticker_panel(w)
    panel.execute()
    assert not w.questions and shape in glyph.layers[0].shapes
    panel.inspect_scope()
    w.answers.append(answer)
    panel.execute()
    assert shape in glyph.layers[0].shapes and not w.notifications()
    assert w.questions[-1][-1] == 0
    assert_owned_message(sys.modules["PythonQt"].QtGui.QMessageBox)
    assert all(
        text in w.questions[-1][2]
        for text in ["owned font", "1 glyph", "1 layer", "1 sticker"]
    )
    w.answers.append(1)
    panel.execute()
    assert shape not in glyph.layers[0].shapes and len(w.notifications()) == 1


def test_sticker_confirmation_replans_after_answer(components: Any) -> None:
    w = components
    glyph = add_glyph(w, "A")
    first = Shape(w)
    first.shapeType = 4
    glyph.layers[0].add(first)
    panel = sticker_panel(w)
    panel.inspect_scope()

    def race(*args: Any) -> int:
        second = Shape(w)
        second.shapeType = 4
        glyph.layers[0].add(second)
        return 1

    sys.modules["PythonQt"].QtGui.QMessageBox.question = race
    panel.execute()
    assert not w.notifications() and "changed" in panel.status.text.lower()
    assert len(glyph.layers[0].shapes) == 2


def test_combined_and_sticker_only_cleanup_use_metadata_policy_for_auto_bases(
    components: Any,
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    auto = add_glyph(w, "Aacute")
    auto.layers[0].autoLayer = True
    auto.layers[0].add(Shape(w, "A"))
    from fly.ap.masters.layers import stickers

    for combined in (True, False):
        sticker = Shape(w)
        sticker.shapeType = 4
        glyph.layers[0].add(sticker)
        if combined:
            assert load(PATHS[0])["clean"](
                w.package, [(glyph, glyph.layers[0])], {"stickers", "marks"}
            ) == 1
        else:
            assert stickers.remove(stickers.preview(w.package, ["A"], True))["stickers"] == 1
        assert sticker not in glyph.layers[0].shapes


def test_confirmation_native_double_rejects_int_flags(components: Any) -> None:
    box = sys.modules["PythonQt"].QtGui.QMessageBox
    with pytest.raises(TypeError, match="StandardButtons"):
        box.question(None, "title", "text", box.Yes | box.No, box.No)


def test_figures_runs_without_file_or_sibling_dependency(components: Any) -> None:
    w = components
    add_glyph(w, "a")
    source = (ROOT / "Scripts/Contours/Derived Glyphs.py").read_text()
    assert "runpy" not in source and "__file__" not in source
    assert load(PATHS[3])["apply_pairs"](w.package, [("new", "a")]) == 2


@pytest.mark.parametrize(
    "character,expected",
    [
        ("ª", "no separate uppercase"),
        ("º", "no separate uppercase"),
        ("ß", "multi-character uppercase"),
    ],
)
def test_unicase_precise_case_mapping_notes(
    components: Any, character: str, expected: str
) -> None:
    add_glyph(components, "letter", ord(character))
    rows = load(PATHS[2])["survey"](components.package)
    assert len(rows) == 1 and expected in rows[0].note


@pytest.mark.parametrize("relative", PATHS[2:4])
def test_new_auto_base_after_creation_is_not_declared_in_outline_commit(
    components: Any, relative: str
) -> None:
    w = components
    add_glyph(w, "a")
    upper = add_glyph(w, "A")
    prototype(w)

    def new_auto(glyph: Any) -> None:
        auto = add_glyph(w, "newAuto")
        auto.layers[0].autoLayer = True
        auto.layers[0].add(Shape(w, "new"))

    w.after_create = new_auto
    assert load(relative)["apply_pairs"](w.package, [("A", "a"), ("new", "a")]) == 4
    notified = w.notifications()[0][3]
    assert upper in notified
    assert w.package.findName("new") not in notified
    assert all(layer not in notified for layer in w.package.findName("new").layers)


def test_figure_panel_preserves_consented_rebuild_report_for_user(
    components: Any, derived,
) -> None:
    w = components
    ns = load(PATHS[3])
    for name in ns["DIGITS"]:
        add_glyph(w, name + ".lf")
    add_glyph(w, "zero")
    auto = add_glyph(w, "onehalf")
    auto.layers[0].autoLayer = True
    prototype(w, "zero.lf")
    w.after_create = lambda glyph: setattr(auto.layers[0], "advanceWidth", 777)
    panel = derived()
    panel.consent.setChecked(True)
    panel.apply()
    assert "new glyphs that exist now: one" in panel.status.text()
    assert "Auto glyph onehalf · Light changed after the write" in panel.status.text()
    assert len(w.notifications()) == 1
    assert (
        w.package.findName("zero").layers[0].shapes[0].shapeData.componentGlyph
        == "zero.lf"
    )


def test_selected_sticker_delete_does_not_require_whole_font_confirmation(
    components: Any,
) -> None:
    w = components
    glyph = add_glyph(w, "A")
    w.selected = ["A"]
    sticker = Shape(w)
    sticker.shapeType = 4
    glyph.layers[0].add(sticker)
    panel = sticker_panel(w, whole=False)
    panel.inspect_scope()
    assert panel.table.row_texts() == [["A", "Light", "1", "Delete"]]
    w.selected = []
    panel.execute()
    assert sticker in glyph.layers[0].shapes and not w.notifications()
    w.selected = ["A"]
    panel.inspect_scope()
    panel.execute()
    assert sticker not in glyph.layers[0].shapes and not w.questions


@pytest.mark.parametrize("relative", PATHS[2:4])
def test_component_panel_with_queued_id_writes_and_shows_one_note(
    components: Any, relative: str, derived
) -> None:
    w = components
    if relative == PATHS[2]:
        add_glyph(w, "a", 0x61)
        add_glyph(w, "A", 0x41)
        prototype(w)
    else:
        for digit in load(relative)["DIGITS"]:
            add_glyph(w, digit)
            add_glyph(w, digit + ".lf")
        prototype(w, "zero.lf")
    panel = derived(relative)
    w.pending = [5]
    if relative == PATHS[2]:
        panel.preview()
        w.answers.append(1)
    assert panel.apply(), panel.status.text()
    assert w.notifications() and w.pending == [5]
    note = "FontLab may also update the modification dates of 1 other glyph."
    assert panel.status.text().count(note) == 1
    if relative == PATHS[2]:
        assert panel.last_result["pending_updates"] == (5,)
        assert panel.last_result["pending_note"] == note


@pytest.mark.parametrize("relative", STANDALONE)
@pytest.mark.parametrize("stage", ["setWindowFlags", "exec", "clickedButton"])
def test_warning_failure_deletes_box_without_font_edit(
    components: Any, monkeypatch: pytest.MonkeyPatch, relative: str, stage: str
) -> None:
    ns = load(relative)
    kind = sys.modules["PythonQt"].QtGui.QMessageBox
    failure = LookupError("injected message failure")

    def fail(*args: Any) -> None:
        raise failure

    monkeypatch.setattr(kind, stage, fail)

    def fail_start(dialog_type: type, key: str) -> None:
        raise RuntimeError("startup refused")

    patch_app(monkeypatch, ns["scripting"], "show_script_dialog", fail_start)
    with pytest.raises(LookupError) as caught:
        ns["main"]()
    assert caught.value is failure
    assert kind.instances[-1].events.count("delete") == 1
    assert not components.notifications()


@pytest.mark.parametrize("option", range(4))
@pytest.mark.parametrize(
    "entry_point,replace_contours",
    [
        ("apply_pairs", None),
        ("apply_pairs", False),
        ("apply_pairs", True),
        ("write_components", None),
    ],
)
def test_figures_when_applied_then_contours_are_removed_only_by_opt_in(
    components: Any, option: int, entry_point: str, replace_contours: bool | None
) -> None:
    """Exercise all ten figures on both masters through the real figure writer."""
    w = components
    ns = load(PATHS[3])
    suffix = ("lf", "osf", "tf", "tosf")[option]
    originals = []
    for index, name in enumerate(ns["DIGITS"]):
        target = add_glyph(w, name, ord("0") + index)
        base = add_glyph(w, f"{name}.{suffix}")
        for layer_index, layer in enumerate(target.layers):
            outline = layer.add(
                Shape(w, contours=[[(0, 0, 1), (100, 0, 1), (100, 100, 1)]])
            )
            old_component = layer.add(Shape(w, f"{name}.{suffix}"))
            layer.anchors = [(f"anchor-{name}-{layer_index}", 20, 40)]
            base.layers[layer_index].advanceWidth = 500 + index + layer_index / 2
            originals.append(
                (
                    layer,
                    outline,
                    old_component,
                    list(layer.anchors),
                    base.layers[layer_index].advanceWidth,
                )
            )
    prototype(w, f"zero.{suffix}")
    for master in w.package.masters:
        w.groups[master] = {"figures": ([f"zero.{suffix}"], "KernBothSide")}
    codes_before = {name: tuple(codes) for name, codes in w.codes.items()}
    options = {} if replace_contours is None else {"replace_contours": replace_contours}
    assert (
        ns[entry_point](w.package, ns["mappings"](w.package, option), **options) == 20
    )
    for layer, outline, old_component, anchors, width in originals:
        assert (outline in layer.shapes) is (replace_contours is not True), (
            "Only explicit replacement may remove own contours"
        )
        if replace_contours is not True:
            assert [
                (node.x, node.y, node.nodeState) for node in outline.contours[0].nodes()
            ] == [(0, 0, 1), (100, 0, 1), (100, 100, 1)], (
                "Retained contour geometry and node flags stay exact"
            )
        assert layer.anchors == anchors, (
            "Figure conversion must preserve anchors in both modes"
        )
        assert old_component not in layer.shapes, (
            "The old component is replaced in both modes"
        )
        current = [shape for shape in layer.shapes if shape.isComponent]
        assert (
            len(current) == 1
            and current[0].shapeData.componentGlyph == f"{layer.glyph}.{suffix}"
        )
        assert layer.advanceWidth == width, (
            "Each master keeps the chosen source advance"
        )
    assert {name: tuple(codes) for name, codes in w.codes.items()} == codes_before, (
        "Existing digit Unicode assignments stay unchanged"
    )
    assert all(
        w.groups[m]["figures"] == ([f"zero.{suffix}", "zero"], "KernBothSide")
        for m in w.package.masters
    )
    assert len(w.notifications()) == 1, (
        "Existing targets still use the shared history batch"
    )


def test_migrated_simplify_direct_module_entry_opens_retained_panel(
    contours_world, monkeypatch
):
    import fontlabapp.core.scripting as scripting

    opened = []
    monkeypatch.setattr(
        scripting, "show_script_dialog", lambda panel, key: opened.append((panel, key))
    )
    namespace = runpy.run_module(
        "fontlabapp.fontui.outline_routes.simplify_selected_nodes", run_name="__main__"
    )
    assert opened == [(namespace["SimplifyPanel"], "contours_simplify_selected_nodes")]


@pytest.mark.parametrize("master_only", [True, False])
def test_reset_whole_font_backgrounds_preview_confirm_and_batch(
    components, monkeypatch, master_only
):
    from fly.ap.masters.background.clear import model, native
    from fly.ap.qt import dialogs
    from PySide6 import QtCore, QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    qt = sys.modules["PythonQt"]
    qt.QtCore, qt.QtGui = QtCore, QtWidgets
    rows = tuple(
        model.Layer(1, "A", i, name, i == 1, False, False, False, None, embedded=True)
        for i, name in enumerate(("Regular", "unassociated"), 1)
    )
    facts = model.Snapshot((1,), ("Regular",), rows, ())
    calls = []
    monkeypatch.setattr(native.Backend, "capture", lambda self: facts)

    def apply(self, source, masters, *, disclosure):
        calls.append((source, masters))
        return {"backgrounds": len(model.plan(source, masters)), "layers": 1}

    monkeypatch.setattr(native.Backend, "apply", apply)
    answers = iter([QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.Yes])
    monkeypatch.setattr(dialogs, "run_standard_message_box", lambda *a: next(answers))
    panel = load(PATHS[0])["panel_type"]()()
    try:
        panel.glyph_choice.setCurrentIndex(1)
        panel.master_choice.setCurrentIndex(1)
        panel.layer_choice.setCurrentIndex(int(not master_only))
        panel.switches["backgrounds"].setChecked(True)
        panel.inspect_scope()
        assert panel.table.rowCount() == (1 if master_only else 2)
        assert panel.clear_button.isEnabled()
        panel.execute()
        assert not calls
        panel.execute()
        assert calls == [(facts, master_only)]
        assert not components.notifications()
        assert not panel.clear_button.isEnabled() and panel.table.isHidden()
        count = "1 background" if master_only else "2 backgrounds"
        assert panel.status.text() == f"Removed {count} from 1 layer."

        def change_scope(*args):
            panel.switches["marks"].setChecked(True)
            return QtWidgets.QMessageBox.Yes

        monkeypatch.setattr(dialogs, "run_standard_message_box", change_scope)
        panel.inspect_scope()
        panel.execute()
        assert calls == [(facts, master_only)] and "scope changed" in panel.status.text()
        assert not panel.clear_button.isEnabled() and panel.table.isHidden()
    finally:
        panel.close()
        app.processEvents()
