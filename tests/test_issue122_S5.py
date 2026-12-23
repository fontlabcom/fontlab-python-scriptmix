# this_file: tests/test_issue122_S5.py
# SPDX-License-Identifier: Apache-2.0
"""Test Anchor Studio, Anchor Transfer and Mark Attachment offscreen."""

import importlib
import math
import sys
from types import ModuleType
from types import SimpleNamespace as NS
from typing import Any

import pytest
from _fgpackage_support import fg_package
from _wp03_studio_support import studio_host  # noqa: F401


class Pin:
    def __init__(
        self, world: "World", name: str, x: float, y: float, appearance: int = 0
    ) -> None:
        self.world, self.name, self.appearance, self.anchor = (
            world,
            name,
            appearance,
            True,
        )
        self._point = (x, y)
        self.marker = f"pin-{name}"

    @property
    def point(self) -> Any:
        x, y = self._point
        return NS(x=lambda: x, y=lambda: y)

    @point.setter
    def point(self, value: Any) -> None:
        if self.world.fail_write:
            raise RuntimeError("boom write")
        if self.world.ignore_writes:
            return
        x, y = value.x(), value.y()
        if self.world.strong_rounding:
            x, y = float(round(x)), float(round(y))
        self._point = (x, y)


class Layer:
    isNull = isLocked = False

    def __init__(
        self,
        world: "World",
        glyph: str,
        master: str,
        advance: float,
        box: tuple,
        auto: bool,
    ) -> None:
        self.world, self.glyph, self.master = world, glyph, master
        self.name = master
        self.id = id(self)
        self.marker = f"{glyph}/{master}"
        self.advanceWidth, self.autoLayer = advance, auto
        self.box = box
        self.anchors: list[Pin] = []
        self.shapes: list[Any] = []

    @property
    def boundingBox(self) -> Any:
        x, y, w, h = self.box
        return NS(x=lambda: x, y=lambda: y, width=lambda: w, height=lambda: h)

    def addAnchor(self, pin: Pin) -> None:
        self.anchors.append(pin)

    def removeAnchor(self, pin: Pin) -> None:
        self.anchors = [p for p in self.anchors if p is not pin]

    def checkInitHistoryState(self, index: int) -> None:
        self.world.events.append(("init", f"{self.glyph}/{self.master}"))


class Glyph:
    isNull = isLocked = False

    def __init__(self, world: "World", name: str) -> None:
        self.world, self.name = world, name
        self.by_master: dict[str, Layer] = {}
        self._modified = "before"

    @property
    def layers(self) -> list[Layer]:
        return list(self.by_master.values())

    def findLayer(self, master: str) -> Layer | None:
        return self.by_master.get(master)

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
    """One owned font: masters, glyphs, selection, history log."""

    def __init__(self, masters: tuple[str, ...] = ("Light", "Bold")) -> None:
        self.masters, self.master = list(masters), masters[0]
        self.glyphs: dict[str, Glyph] = {}
        self.selected: list[str] = []
        self.events: list[Any] = []
        self.ignore_writes = self.strong_rounding = False
        self.fail_write = self.fail_notify = False
        self.no_font = False
        self.pending: list[int] = []  # flGlyph.updatedFgGlyphs()
        self.metrics = {
            "Light": NS(xHeight=480.4, capsHeight=700, ascender=720, descender=-200),
            "Bold": NS(xHeight=520, capsHeight=710, ascender=730, descender=-210),
        }
        self.package = NS(
            id=7,
            isNull=False,
            masters=self.masters,
            master=self.master,
            italicAngle_value=-10.0,
            findName=lambda name: self.glyphs.get(name),
            fgPackage=fg_package(self.glyphs),
        )

    def glyph(
        self,
        name: str,
        advance: float = 500,
        box: tuple = (50, 0, 400, 700),
        anchors: dict[str, list[tuple]] | None = None,
        auto: tuple[str, ...] = (),
        components: dict[str, str] | None = None,
        select: bool = True,
        advances: dict[str, float] | None = None,
    ) -> Glyph:
        glyph = self.glyphs.setdefault(name, Glyph(self, name))
        for master in self.masters:
            layer = Layer(
                self,
                name,
                master,
                (advances or {}).get(master, advance),
                box,
                master in auto,
            )
            for pin in (anchors or {}).get(master, []):
                layer.anchors.append(Pin(self, *pin))
            if components and master in components:
                layer.shapes = [
                    NS(
                        isComponent=True,
                        shapeData=NS(componentGlyph=components[master]),
                    )
                ]
            glyph.by_master[master] = layer
        if select:
            self.selected.append(name)
        return glyph

    def layer(self, glyph: str, master: str | None = None) -> Layer:
        return self.glyphs[glyph].by_master[master or self.master]

    def points(self, glyph: str, master: str | None = None) -> dict[str, tuple]:
        return {p.name: p._point for p in self.layer(glyph, master).anchors}

    def notifications(self) -> list[Any]:
        return [e for e in self.events if e[0] == "notify"]


def native_world(monkeypatch):
    """Supply owned, explicit layer and history objects to the App helpers."""
    w = World()

    fontlab = ModuleType("fontlab")
    fontlab.flWorkspace = NS(
        instance=lambda: NS(currentPackage=None if w.no_font else w.package)
    )
    fontlab.flPinPoint = lambda point: Pin(w, "", point.x(), point.y())

    def notify(title: str, items: list) -> None:
        if w.fail_notify:
            raise RuntimeError("boom notify")
        w.events.append(
            (
                "notify",
                title,
                [getattr(i, "marker", None) or i.name for i in items],
                items,
            )
        )

    fontlab.flItems = lambda: NS(notifyChangesApplied=notify)
    fontlab.CurrentGlyph = lambda: w.glyphs[w.selected[0]] if w.selected else None
    fontlab.CurrentFont = lambda: NS(glyphs=[NS(name=n, unicodes=[]) for n in w.glyphs])
    fontlab.FontMetrics = lambda package, master: w.metrics[master]

    fontlab.UpdateAll = lambda: w.events.append(("update-all",))
    fontlab.flGlyph = NS(updatedFgGlyphs=lambda: tuple(w.pending))

    def names():
        return list(w.glyphs)

    fl = NS(
        font=NS(),
        Selected=lambda index: names()[index] in w.selected,
    )

    class FLFont:
        def __len__(self) -> int:
            return len(w.glyphs)

        def __getitem__(self, index: int) -> Any:
            return NS(name=names()[index])

    fl.font = FLFont()
    native = ModuleType("FL")
    native.fl = fl
    for name, module in (("fontlab", fontlab), ("FL", native)):
        monkeypatch.setitem(sys.modules, name, module)
    return w


@pytest.fixture(name="world")
def anchor_world(monkeypatch, studio_host):  # noqa: F811
    w = native_world(monkeypatch)
    from fontlabapp.studios.anchor_studio import session
    from fontlabapp.studios.anchor_transfer import app as transfer_app
    from fontlabapp.studios.anchor_transfer import transfer
    from fontlabapp.studios.mark_attachment import app as attachment_app

    monkeypatch.setattr(transfer, "catalog_names", lambda: list(w.glyphs))
    monkeypatch.setattr(transfer, "font_rows", lambda: ())
    # Each window can retain its original Tool class across App module reloads.
    for tool in {transfer_app.Tool, attachment_app._kerning_app.Tool}:
        monkeypatch.setattr(tool, "selected_names", lambda self: list(w.selected))
    monkeypatch.setattr(session, "_selection", lambda: list(w.selected))
    monkeypatch.setattr(session, "_font_names", lambda: list(w.glyphs))

    def panel(name):
        key = "anchor_studio" if name.endswith("Tab") else "anchor_transfer"
        if name == "MarkPreviewPanel":
            key = "mark_attachment"
        studio = importlib.import_module(f"fontlabapp.studios.{key}")
        shell = studio.show(
            package=lambda: None if w.no_font else w.package,
            font=dict,
            preview=lambda *_: None,
        )
        studio_host.qt.owned.append(shell)
        if key == "anchor_studio":
            tool = shell.anchor_studio
        elif key == "mark_attachment":
            tool = shell.kerning_tool
        else:
            tool = shell.anchor_transfer_tool
        w.shell = shell
        return next(v.__self__ for v in tool.views if type(v.__self__).__name__ == name)

    w.panel = panel
    return w


def test_round_panel_when_applied_then_exact_values_and_one_undo_step(world):
    world.glyph(
        "a",
        anchors={
            "Light": [("top", 203, 698.4), ("bottom", 251, -4)],
            "Bold": [("top", 210, 702)],
        },
    )
    world.glyph("b", anchors={"Light": [("top", 300, 700)]})
    panel = world.panel("AlignTab")
    panel.step.setValue(10)
    assert panel.run("round anchors", panel.round_planner()), world.shell.status.text()
    assert world.points("a") == {"top": (200, 700), "bottom": (250, 0)}
    assert world.points("a", "Bold") == {"top": (210, 702)}
    assert world.points("b") == {"top": (300, 700)}
    assert [e[0] for e in world.events] == ["init", "init", "stamp", "notify", "stamp"]
    assert world.notifications()[0][2] == ["a/Light", "a"]


def test_mirror_panel_when_applied_then_target_master_gets_scaled_anchors_once(world):
    world.glyph(
        "a",
        anchors={"Light": [("top", 11, 610.5)]},
        advances={"Light": 500, "Bold": 750},
    )
    panel = world.panel("MastersPanel")
    assert panel.apply(), world.shell.status.text()
    assert world.points("a", "Bold") == {"top": (17, 611)}
    assert world.notifications()[0][2] == ["a/Bold", "a"]


def test_require_safe_when_existing_anchor_moves_to_origin_then_refuses(
    world: World,
) -> None:
    world.glyph("a", anchors={"Light": [("top", 5, 5)]})
    from fontlabapp.anchors import writer

    layer = world.layer("a")
    with pytest.raises(ValueError, match="Redo"):
        writer.require_safe(
            [(world.glyphs["a"], layer, [("set", "top", (0, 0))])],
            writer.history.scan_auto_facts(world.package),
        )
    # A NEW anchor at 0, 0 and a move that stays off the origin are fine.
    writer.require_safe(
        [(world.glyphs["a"], layer, [("set", "new", (0, 0)), ("set", "top", (0, 1))])],
        writer.history.scan_auto_facts(world.package),
    )


def test_require_safe_when_glyph_is_base_of_auto_composite_then_refuses_with_names(
    world: World,
) -> None:
    world.glyph("a", anchors={"Light": [("top", 250, 700)]})
    world.glyph("agrave", components={"Light": "a"}, select=False)
    world.glyph(
        "agravedot", auto=("Light",), components={"Light": "agrave"}, select=False
    )
    from fontlabapp.anchors import writer

    work = [(world.glyphs["a"], world.layer("a"), [("remove", "top", None)])]
    with pytest.raises(ValueError, match="agravedot"):
        writer.require_safe(work, writer.history.scan_auto_facts(world.package))
    other = [(world.glyphs["agrave"], world.layer("agrave"), [("remove", "top", None)])]
    with pytest.raises(ValueError, match="agravedot"):
        writer.require_safe(other, writer.history.scan_auto_facts(world.package))
    world.glyph("b", select=False)
    ok = [(world.glyphs["b"], world.layer("b"), [("remove", "top", None)])]
    writer.require_safe(ok, writer.history.scan_auto_facts(world.package))


def test_collect_when_layer_is_auto_then_listed_skipped_and_never_written(
    world: World,
) -> None:
    glyph = world.glyph(
        "a",
        anchors={"Light": [("top", 250, 700)], "Bold": [("top", 260, 700)]},
        auto=("Bold",),
    )
    from fontlabapp.anchors import writer

    def planner(g: Any, master: str, layer: Any) -> list:
        return [writer.Change("top", "old", "new", ("remove", "top", None))]

    plan = writer.collect([glyph], ["Light", "Bold"], planner)
    assert plan.skipped == ["a/Bold"]
    assert [layer.master for _, layer, _ in plan.work] == ["Light"], (
        "auto layer must not enter the write list"
    )
    assert ("a · Bold" in [label for label, _ in plan.rows]) and plan.rows[-1][
        1
    ].new == "auto layer, skipped"


def test_snap_when_halves_and_negatives_then_round_half_up(world: World) -> None:
    from fontlabapp.studios.anchor_studio.model import snap

    assert [snap(v, 10) for v in (15, -15, -5, 5, 4, 14.5)] == [20, -10, 0, 10, 0, 10]
    assert snap(14.5, 1) == 15 and snap(-14.5, 1) == -14, (
        "halves round up, also with step 1"
    )


def test_metric_value_when_attribute_then_master_value_rounded_half_up(
    world: World,
) -> None:
    from fontlabapp.studios.anchor_studio import model

    assert model.metric_value(world.metrics["Light"], "xHeight") == 480
    assert model.metric_value(world.metrics["Bold"], "xHeight") == 520
    assert model.metric_value(world.metrics["Bold"], None) == 0, "baseline"


def test_snap_changes_when_heights_differ_then_only_y_changes(world: World) -> None:
    world.glyph(
        "a", anchors={"Light": [("top", 250.5, 700), ("bottom", 250, 0), ("x", 1, 490)]}
    )
    from fontlabapp.studios.anchor_studio import model
    from fontlabapp.studios.anchor_studio.session import facts_of

    changes = model.snap_changes(facts_of(world.layer("a")), ["top", "x"], 490)
    assert [(c.name, c.old, c.new, c.edit) for c in changes] == [
        ("top", "250.5, 700", "250.5, 490", ("set", "top", (250.5, 490))),
    ], "x kept as stored; anchors already at the height produce no row"


def test_target_x_when_italic_advance_then_slanted_line_through_baseline_point(
    world: World,
) -> None:
    world.glyph("a", advance=500)
    from fontlabapp.studios.anchor_studio import model
    from fontlabapp.studios.anchor_studio.session import facts_of

    layer = facts_of(world.layer("a"))
    assert round(model.target_x(layer, "advance", 0.5, -10, 700), 2) == 373.43
    assert model.half_up(model.target_x(layer, "advance", 0.5, -10, 700)) == 373
    assert (
        model.target_x(layer, "advance", 0.0, 0, 700) == 0
        and model.target_x(layer, "advance", 1.0, 0, 0) == 500
    )
    assert model.target_x(layer, "advance", 0.5, 10, 700) == pytest.approx(
        250 - math.tan(math.radians(10)) * 700
    )


def test_target_x_when_ink_box_then_centre_line_and_none_for_empty(
    world: World,
) -> None:
    world.glyph("a", box=(50, 0, 400, 700))
    world.glyph("e", box=(0, 0, 0, 0))
    from fontlabapp.studios.anchor_studio import model
    from fontlabapp.studios.anchor_studio.session import facts_of

    assert model.target_x(facts_of(world.layer("a")), "ink", 0.5, 0, 700) == 250
    assert (
        model.half_up(model.target_x(facts_of(world.layer("a")), "ink", 0.5, -10, 700))
        == 312
    )
    assert model.target_x(facts_of(world.layer("e")), "ink", 0.5, 0, 700) is None


def test_target_point_when_edges_and_offsets_then_exact_integers(world: World) -> None:
    from fontlabapp.studios.anchor_studio import model

    box = (50, 0, 450, 700)
    assert model.target_point(box, "top", 20) == (250, 720)
    assert model.target_point(box, "bottom", 10) == (250, -10)
    assert model.target_point((50, 0, 451, 700), "top", 0) == (251, 700), (
        "centre rounds half up"
    )


def test_mirror_changes_when_scaled_then_x_follows_advance_ratio_half_up(
    world: World,
) -> None:
    world.glyph(
        "a",
        advances={"Light": 500, "Bold": 750},
        anchors={"Light": [("top", 125, 700), ("bottom", 250, 0)]},
    )
    from fontlabapp.studios.anchor_transfer import transfer as model

    source, target = world.layer("a", "Light"), world.layer("a", "Bold")
    rows = model.mirror_changes(source, target, True, False)
    assert [(c.name, c.old, c.new) for c in rows] == [
        ("top", "–", "188, 700"),
        ("bottom", "–", "375, 0"),
    ]
    plain = model.mirror_changes(source, target, False, False)
    assert [c.new for c in plain] == ["125, 700", "250, 0"]


def test_mirror_changes_when_only_missing_or_equal_then_skips(world: World) -> None:
    world.glyph(
        "a",
        advances={"Light": 500, "Bold": 500},
        anchors={
            "Light": [("top", 125, 700), ("bottom", 250, 0)],
            "Bold": [("top", 1, 1), ("bottom", 250, 0)],
        },
    )
    from fontlabapp.studios.anchor_transfer import transfer as model

    source, target = world.layer("a", "Light"), world.layer("a", "Bold")
    assert [
        (c.name, c.old, c.new)
        for c in model.mirror_changes(source, target, True, False)
    ] == [("top", "1, 1", "125, 700")]
    assert model.mirror_changes(source, target, True, True) == [], (
        "only-missing leaves existing anchors alone"
    )


def test_mirror_changes_when_source_names_repeat_then_blocked(world: World) -> None:
    world.glyph("a", anchors={"Light": [("top", 1, 1), ("top", 2, 2)]})
    from fontlabapp.studios.anchor_transfer import transfer as model

    rows = model.mirror_changes(
        world.layer("a", "Light"), world.layer("a", "Bold"), True, False
    )
    assert rows and rows[0].problem.startswith("several anchors named top")


def test_renamer_when_plain_regex_empty_or_bad_then_expected(world: World) -> None:
    from fontlabapp.studios.anchor_studio.model import renamer

    assert renamer("top", "up", False)("top_top") == "up_up"
    assert renamer("^(top|bottom)$", r"\1_alt", True)("bottom") == "bottom_alt"
    assert renamer("", "x", False)("top") == "top"
    with pytest.raises(ValueError, match="Pattern error"):
        renamer("(", "x", True)


def test_rename_changes_when_clash_empty_or_merge_then_rows_carry_problems(
    world: World,
) -> None:
    world.glyph(
        "a",
        anchors={
            "Light": [("top", 1, 1), ("bottom", 2, 2), ("a1", 3, 3), ("a2", 4, 4)]
        },
    )
    from fontlabapp.studios.anchor_studio import model
    from fontlabapp.studios.anchor_studio.session import facts_of

    layer = facts_of(world.layer("a"))
    plain = model.rename_changes(layer, model.renamer("bottom", "top", False))
    assert [(c.name, c.edit, c.problem) for c in plain] == [
        ("bottom", None, "top is already used on this layer")
    ]
    empty = model.rename_changes(layer, model.renamer("^top$", "", True))
    assert empty[0].problem == "the new name is empty" and empty[0].edit is None
    merge = model.rename_changes(layer, model.renamer(r"\d", "", True))
    assert sorted(c.problem for c in merge) == ["several anchors would become a"] * 2
    fine = model.rename_changes(layer, model.renamer("top", "upper", False))
    assert [(c.name, c.new, c.edit, c.problem) for c in fine] == [
        ("top", "upper", ("rename", 0, "upper"), "")
    ]


def test_round_panel_when_many_rows_then_preview_and_edit_are_complete(world):
    pins = [(f"p{i}", 10 * i + 3, 7) for i in range(600)]
    world.glyph("a", anchors={"Light": pins})
    panel = world.panel("AlignTab")
    panel.preview(panel.round_planner(), action="round anchors")
    assert len(panel.table.rows) == 600
    assert panel.run("round anchors", panel.round_planner())
    assert world.points("a")["p599"] == (5990, 10)
    assert world.points("a")["p0"] == (0, 10)
    assert len(world.notifications()) == 1


def test_round_named_axis_and_pending_updates(world):
    world.glyph("a", anchors={"Light": [("top", 203, 698.4), ("bottom", 251, -4)]})
    tab = world.panel("AlignTab")
    tab.round_names.setText("top")
    tab.do_y.setChecked(False)
    world.pending.append(41)
    assert tab.run("round anchors", tab.round_planner())
    assert world.points("a") == {"top": (200, 698.4), "bottom": (251, -4)}
    assert (
        world.pending == [41]
        and "modification dates of 1 other glyph" in world.shell.status.text()
    )
    assert ("update-all",) not in world.events


@pytest.mark.parametrize(
    "reason",
    ["origin", "duplicate", "auto", "dependant", "font", "master", "missing", "stale"],
)
def test_round_refuses_unsafe_or_stale_previews(world, reason):
    pins = [("top", 3, 4)] if reason == "origin" else [("top", 11, 12)]
    world.glyph(
        "a",
        anchors={"Light": pins * 2 if reason == "duplicate" else pins},
        auto=("Bold",) if reason == "auto" else (),
    )
    if reason == "dependant":
        world.glyph("accent", components={"Light": "a"}, auto=("Light",), select=False)
    tab = world.panel("AlignTab")
    tab.preview(tab.round_planner(), action="round anchors")
    if reason == "font":
        world.package.id = 42
    elif reason == "master":
        world.package.master = "Bold"
    elif reason == "missing":
        del world.glyphs["a"]
    elif reason == "stale":
        world.layer("a").anchors[0]._point = (100, 110)
    assert not tab.guard(lambda: tab.run("round anchors", tab.round_planner()))
    assert not world.events


@pytest.mark.parametrize("flag", ["ignore_writes", "fail_write", "fail_notify"])
def test_native_failure_is_reported_after_history_starts(world, flag):
    world.glyph("a", anchors={"Light": [("top", 7, 12)]})
    tab = world.panel("AlignTab")
    setattr(world, flag, True)
    assert not tab.run("round anchors", tab.round_planner())
    assert "Partly applied" in world.shell.status.text()
    assert "Undo" in world.shell.status.text() or flag == "ignore_writes"


def test_snap_and_centre_use_font_angle_and_each_master_height(world):
    world.glyph(
        "a",
        anchors={
            "Light": [("top", 250, 700), ("bottom", 250, 0), ("ogonek", 9, 9)],
            "Bold": [("top", 260, 710)],
        },
    )
    tab = world.panel("AlignTab")
    assert tab.angle.value() == -10
    assert tab.run("centre anchors", tab.centre_planner())
    assert world.points("a") == {
        "top": (373, 700),
        "bottom": (250, 0),
        "ogonek": (9, 9),
    }
    tab.angle.setValue(-9)
    tab.all_masters.setChecked(True)
    tab.use_selection()
    assert tab.angle.value() == -9 and "One angle" in tab.angle_warning.text()
    tab.snap_offset.setValue(10)
    assert tab.run("snap anchors", tab.snap_planner())
    assert world.points("a")["top"] == (373, 490)
    assert world.points("a", "Bold")["top"] == (260, 530)
    assert world.notifications()[-1][2] == ["a/Light", "a/Bold", "a"]


def test_place_preserves_existing_appearance_and_sets_new_pin_style(world):
    world.glyph("a", anchors={"Light": [("top", 100, 100, 9)]})
    world.glyph("b")
    world.glyph("empty", box=(0, 0, 0, 0))
    tab = world.panel("PlaceTab")
    for name, _, box, offset in tab.anchor_rows:
        box.setChecked(True)
        if name == "top":
            offset.setValue(20)
    assert tab.run("place anchors", tab.planner())
    assert (
        world.points("a")
        == world.points("b")
        == {
            "top": (250, 720),
            "bottom": (250, 0),
            "_top": (250, 0),
            "_bottom": (250, 700),
        }
    )
    assert world.layer("a").anchors[0].appearance == 9
    assert [pin.appearance for pin in world.layer("b").anchors] == [5, 6, 6, 5]
    assert all(pin.anchor for pin in world.layer("b").anchors)
    assert not world.points("empty")
    assert len(world.notifications()) == 1


def test_rename_and_delete_across_masters_recount_and_preserve_style(world):
    world.glyph(
        "a",
        anchors={
            "Light": [("top", 250, 700, 5), ("bottom", 250, 0, 6)],
            "Bold": [("top", 260, 700, 5)],
        },
    )
    world.glyph("b", anchors={"Light": [("top", 1, 1)]}, select=False)
    tab = world.panel("RenameTab")
    tab.all_masters.setChecked(True)
    assert tab.list_names() == {"bottom": [1, 0], "top": [2, 0]}
    tab.scope.setCurrentIndex(1)
    tab.find.setText("top")
    tab.replace.setText("upper")
    tab.preview(tab.rename_planner(), action="rename anchors")
    assert tab.run("rename anchors", tab.rename_planner())
    assert world.points("a") == {"upper": (250, 700), "bottom": (250, 0)}
    assert world.points("a", "Bold") == {"upper": (260, 700)}
    assert world.points("b") == {"upper": (1, 1)}
    assert [p.appearance for p in world.layer("a").anchors] == [5, 6]
    assert tab.list_names() == {"bottom": [1, 0], "upper": [3, 0]}
    assert tab.run("delete anchors", tab.studio.delete_planner(["upper"]))
    assert world.points("a") == {"bottom": (250, 0)}
    assert not world.points("b") and not world.points("a", "Bold")
    assert len(world.notifications()) == 2


def test_selection_above_opening_limit_still_applies_all_glyphs(world):
    for i in range(510):
        world.glyph(f"glyph{i}", anchors={"Light": [("top", 17, 699)]})
    tab = world.panel("AlignTab")
    assert len(tab.names()) == 510
    assert len(tab.preview(tab.round_planner(), action="round anchors")) == 510
    assert tab.run("round anchors", tab.round_planner())
    assert all(world.points(name) == {"top": (20, 700)} for name in world.selected)
    assert len(world.notifications()) == 1


@pytest.mark.parametrize(
    "target", ["AlignTab", "PlaceTab", "RenameTab", "CleanupTab", "MastersPanel"]
)
def test_open_without_a_font_or_selection_keeps_history_clean(world, target):
    world.no_font = True
    panel = world.panel(target)
    if target == "MastersPanel":
        assert (
            not panel.apply_button.isEnabled()
            and "Open a font" in panel.subtitle.text()
        )
    else:
        assert "Open a font" in panel.write_note.text()
    world.shell.close()
    world.no_font = False
    panel = world.panel(target)
    if target == "MastersPanel":
        assert not panel.apply_button.isEnabled()
    else:
        assert (
            not panel.use_selection() and "Select glyphs" in world.shell.status.text()
        )
    assert not world.events


def settle(tab):
    """Let the 250 ms pause after the last typed character pass."""
    assert tab.timer.isActive() and tab.timer.interval() == 250
    tab.timer.stop()
    tab.timer.timeout.emit()


@pytest.mark.parametrize("find,replace", [("(", ""), ("(top)", r"\2")])
def test_bad_rename_pattern_or_template_prevents_writes(world, find, replace):
    world.glyph("a", anchors={"Light": [("top", 1, 1)]})
    tab = world.panel("RenameTab")
    tab.regex.setChecked(True)
    tab.find.setText(find)
    tab.replace.setText(replace)
    settle(tab)
    assert "Pattern error" in world.shell.status.text()
    with pytest.raises(ValueError, match="Pattern error"):
        tab.rename_planner()
    assert "Pattern error" in world.shell.status.text()
    assert not tab.records and not tab.rename_button.isEnabled()
    assert not world.events


def test_automatic_layers_are_counted_separately(world):
    world.glyph(
        "a",
        anchors={"Light": [("top", 1, 1), ("bottom", 2, 2)], "Bold": [("top", 3, 3)]},
        auto=("Bold",),
    )
    world.glyph("b", anchors={"Light": [("top", 1, 1)]})
    tab = world.panel("RenameTab")
    tab.all_masters.setChecked(True)
    assert tab.list_names() == {"bottom": [1, 0], "top": [2, 1]}
    tab.all_masters.setChecked(False)
    assert tab.list_names() == {"bottom": [1, 0], "top": [2, 0]}


def test_deletion_removes_every_named_pin_in_one_step(world):
    from PythonQt import QtCore

    world.glyph(
        "a", anchors={"Light": [("top", 1, 1), ("top", 5, 5), ("bottom", 2, 2)]}
    )
    world.glyph("b", anchors={"Light": [("top", 1, 1)]})
    tab = world.panel("RenameTab")
    assert tab.list_names() == {"bottom": [1, 0], "top": [2, 0]}
    with pytest.raises(ValueError, match="Tick"):
        tab.delete_planner()
    tab.census_list.item(1).setCheckState(QtCore.Qt.Checked)
    assert tab.ticked() == ["top"]
    assert tab.run("delete anchors", tab.delete_planner())
    assert world.points("a") == {"bottom": (2, 2)} and not world.points("b")
    assert world.notifications()[0][2] == ["a/Light", "b/Light", "a", "b"]
    assert len(world.notifications()) == 1 and tab.census_list.count() == 1
    assert "Deleted 3 anchors on 2 layers." in world.shell.status.text()
    assert not tab.studio.plan(tab.studio.delete_planner(["nope"]))[0].changes


def test_strong_rounding_keeps_the_requested_axis_change(world):
    world.glyph("a", anchors={"Light": [("top", 203, 698.4)]})
    world.strong_rounding = True
    tab = world.panel("AlignTab")
    tab.do_y.setChecked(False)
    assert tab.run("round anchors", tab.round_planner()), world.shell.status.text()
    assert world.points("a") == {"top": (200.0, 698.0)}


def test_mirror_excludes_source_even_when_checked(world):
    world.glyph("a", anchors={"Bold": [("top", 300, 700)]})
    tab = world.panel("MastersPanel")
    tab.source.setCurrentIndex(1)
    tab.targets.set_rows([("Light",), ("Bold",)], [True, True])
    tab.refresh()
    assert tab.masters() == ["Light"] and tab.apply()
    assert world.points("a") == {"top": (300, 700)}
    assert world.notifications()[0][2] == ["a/Light", "a"]


def test_rename_clash_is_visible_and_blocking(world):
    world.glyph("a", anchors={"Light": [("top", 1, 1), ("bottom", 2, 2)]})
    tab = world.panel("RenameTab")
    tab.find.setText("bottom")
    tab.replace.setText("top")
    settle(tab)
    assert tab.accepted[0].blocked
    assert not tab.rename_button.isEnabled()
    assert "top is already used" in tab.records[0][-1][-1]
    assert not tab.run("rename anchors", tab.rename_planner())
    assert "already used" in world.shell.status.text() and not world.events


def test_rename_selected_scope_previews_after_the_pause_then_writes_both_masters(world):
    world.glyph(
        "a",
        anchors={
            "Light": [("top", 250, 700, 5), ("bottom", 250, 0, 6)],
            "Bold": [("top", 260, 700, 5)],
        },
    )
    panel = world.panel("RenameTab")
    panel.find.setText("top")
    panel.replace.setText("upper")
    assert not panel.records and not panel.rename_button.isEnabled()
    settle(panel)
    assert [(g, m, c[1], c[3]) for g, m, c in panel.records] == [
        ("a", "Light", "top", "upper")
    ]
    panel.all_masters.setChecked(True)
    panel.preview(panel.rename_planner(), action="rename anchors")
    assert [m for _, m, _ in panel.records] == ["Light", "Bold"]
    panel.rename_button.click()
    assert world.points("a") == {"upper": (250, 700), "bottom": (250, 0)}
    assert world.points("a", "Bold") == {"upper": (260, 700)}
    assert [pin.appearance for pin in world.layer("a").anchors] == [5, 6]
    assert [e[0] for e in world.events] == ["init"] * 3 + ["stamp", "notify", "stamp"]
    assert world.notifications()[0][1:3] == (
        "Anchor Studio: rename anchors a",
        ["a/Light", "a/Bold", "a"],
    )


def test_rename_whole_font_waits_for_typing_then_lists_blocked_rows_first(world):
    world.glyph("a", anchors={"Light": [("top", 1, 1)]})
    world.glyph("b", anchors={"Light": [("top", 2, 2)]}, select=False)
    world.glyph("aacute", auto=("Light",), components={"Light": "a"}, select=False)
    panel = world.panel("RenameTab")
    panel.scope.setCurrentIndex(1)
    panel.find.setText("top")
    panel.replace.setText("t")
    assert (
        panel.timer.isActive()
        and panel.timer.isSingleShot()
        and panel.timer.interval() == 250
    )
    assert not panel.records and not panel.rename_button.isEnabled()
    panel.timer.timeout.emit()
    assert (
        panel.records[0][0] == "a" and "base of auto aacute" in panel.records[0][-1][-1]
    )
    assert [(g, c[3]) for g, _, c in panel.records if c[1] == "top"] == [
        ("a", "t"),
        ("b", "t"),
    ]
    assert "aacute" in world.shell.status.text() and not panel.rename_button.isEnabled()
    panel.replace.setText("up")
    assert panel.timer.isActive()
    world.shell.close()
    panel.timer.timeout.emit()
    assert not panel.records and not world.events


@pytest.mark.parametrize("stage", ["write", "notify"])
def test_failed_rename_after_history_started_gives_undo_hint(world, monkeypatch, stage):
    from fontlabapp.studios.anchor_studio import session

    world.glyph("a", anchors={"Light": [("top", 203, 698)]})
    panel = world.panel("RenameTab")
    panel.find.setText("top")
    panel.replace.setText("up")

    def broken(*args):
        raise RuntimeError("boom write")

    if stage == "write":
        monkeypatch.setattr(session, "write", broken)
    else:
        world.fail_notify = True
    assert not panel.run("rename anchors", panel.rename_planner())
    assert "boom" in world.shell.status.text() and "Undo" in world.shell.status.text()


def test_unreadable_selection_keeps_rename_unavailable(world, monkeypatch):
    from fontlabapp.studios.anchor_studio import session

    def broken():
        raise OSError("selection unreadable")

    monkeypatch.setattr(session, "_selection", broken)
    panel = world.panel("RenameTab")
    assert "selection unreadable" in world.shell.status.text()
    assert not panel.records and not world.events
    world.shell.close()
    assert world.shell.closed
