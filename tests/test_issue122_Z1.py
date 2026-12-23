# this_file: tests/test_issue122_Z1.py
# SPDX-License-Identifier: Apache-2.0
"""Vertical Metrics, Zones tab. Exercise the real panel and native refusal types
over an offscreen shell with a recording backend. This covers call order and
messages, not native FontLab writes, Undo or reopen.
"""

from __future__ import annotations

import runpy
import sys
from types import SimpleNamespace as NS
from typing import Any

import pytest
from _cov_a_support import ROOT
from _wp03_studio_support import studio_host  # noqa: F401
from conftest import app_names_used, check_real_app_names

ZONES = "Metrics/Alignment Zones.py"
#: (bottom, top) extents per glyph and master.
OUTLINES = {
    "Regular": {"H": (0, 700), "O": (-12, 712), "x": (0, 500), "o": (-10, 510)},
    "Bold": {"H": (0, 700), "O": (-15, 716), "x": (0, 520), "o": (-14, 534)},
}


def test_scripts_when_real_app_imported_then_every_used_name_exists(tmp_path):
    from _wp03_metrics_tabs import historical_text

    paths = []
    for index, original in enumerate((ZONES, "Font Info/Master Metrics Table.py")):
        target = tmp_path / f"historical-{index}.py"
        target.write_text(historical_text(ROOT / "Scripts" / original))
        paths.append(target)
    used = app_names_used(paths)
    assert {
        "fly.ap.metrics.zones.editor",
        "fly.ap.metrics.zones.native",
        "fly.ap.metrics.master_writer",
    } <= set(used), f"scripts: expected App names, got {sorted(used)}"
    check_real_app_names(used)


# ---------------------------------------------------------------- Alignment Zones
@pytest.fixture
def alignment_studio(studio_host, monkeypatch):  # noqa: F811
    """Build the actual Zones tab; only native capture/write are recording doubles."""
    from fontlabapp import fontui
    from fontlabapp.metrics.zones import data, native
    from fontlabapp.studios._kerning import Tool
    from fontlabapp.studios.vertical_metrics import app, zones

    studio_host.package = Package(
        {name: dict(outlines) for name, outlines in OUTLINES.items()},
        {"Regular": (((500, 12, "x-height"),), ((0, 15, "baseline"),))},
    )
    backend = Backend(studio_host, data)
    captures, requested, opened = [], [], []

    def capture(package_id):
        captures.append(package_id)
        return backend.capture()

    def writer(package_id, *, title):
        requested.append((package_id, title))
        return backend

    monkeypatch.setattr(native, "capture", capture)
    monkeypatch.setattr(native, "backend", writer)

    def open_panel():
        shell = fontui.app_shell(
            "Vertical Metrics", "tmetrics", package=lambda: studio_host.package
        )
        studio_host.qt.owned.append(shell)
        tool = Tool(shell, "Vertical Metrics", font=lambda: None)
        shell.kerning_tool = tool
        panel = zones.ZonesPanel(tool)
        shell.add_tab(NS(title="Zones", build=lambda owner: panel.widget))
        tool.reload()
        app.configure(shell)
        shell.show()
        opened.append(NS(shell=shell, panel=panel, tool=tool))
        return shell

    monkeypatch.setitem(
        sys.modules,
        "fly.ap.studios.vertical_metrics.app",
        NS(show_vertical_metrics=open_panel),
    )
    return NS(
        host=studio_host,
        open=open_panel,
        backend=backend,
        captures=captures,
        requested=requested,
        opened=opened,
        package=studio_host.package,
    )


def test_alignment_zones_main_when_run_then_shared_panel_gets_native_backend(
    alignment_studio,
):
    env = alignment_studio
    module = runpy.run_path(
        str(ROOT / "Scripts/Metrics/Vertical Metrics.py"), run_name="inspection"
    )
    assert env.opened == [] and env.captures == [], (
        "Menu discovery must not read a font"
    )
    shell = module["main"]()
    opened = env.opened[0]
    assert shell is opened.shell and env.captures == [env.package.id]
    assert opened.panel.editor.snapshot.package_id == env.package.id
    assert env.requested == [], "Opening the Zones tab must not prepare a writer"
    from PythonQt import QtGui

    add = next(
        button
        for button in opened.panel.widget.findChildren(QtGui.QPushButton)
        if button.text() == "Add top"
    )
    add.click()
    assert shell.apply_button.isEnabled(), (
        "Staging a zone enables the shared bottom action"
    )
    shell.apply_button.click()
    assert env.requested == [(env.package.id, "Vertical Metrics: set zones of Regular")]
    assert len(env.backend.applied) == 1, (
        "The shared Zones tab owns one native write batch"
    )


def test_alignment_zones_when_run_as_script_then_panel_opens(alignment_studio):
    runpy.run_path(
        str(ROOT / "Scripts/Metrics/Vertical Metrics.py"), run_name="__main__"
    )
    assert len(alignment_studio.opened) == 1
    opened = alignment_studio.opened[0]
    assert opened.shell.widget.isVisible() and opened.panel.editor is not None
    assert not opened.shell.apply_button.isEnabled(), (
        "An unchanged zone snapshot cannot apply"
    )
    assert alignment_studio.backend.applied == []


# ---------------------------------------------------------------- doubles
IDENTITY = {
    f"m{i}{j}": (lambda value=float(i == j): value)
    for i in (1, 2, 3)
    for j in (1, 2, 3)
}


def node(x: float, y: float, kind: str = "on") -> NS:
    """flNode double with the host kind predicates isOn/isCurve/isOff."""
    return NS(
        x=x,
        y=y,
        isOn=lambda: kind == "on",
        isCurve=lambda: kind == "curve",
        isOff=lambda: kind == "off",
    )


class Layer:
    """flLayer double: one closed rectangle contour from ``bottom`` to ``top``.

    ``broken`` adds a segment with one cubic control, which the outline reader
    refuses. Its ``boundingBox`` fails the test: the cached box can be stale
    (fl#8575).
    """

    def __init__(
        self, bottom: float, top: float, null: bool = False, broken: bool = False
    ) -> None:
        self.isNull = null
        corners = [(0.0, bottom), (100.0, bottom), (100.0, top), (0.0, top)]
        nodes = [node(x, y) for x, y in corners]
        if broken:
            nodes.insert(1, node(50.0, bottom - 10, "curve"))
        contour = NS(nodes=lambda: nodes, closed=True, isTT=False)
        self.shapes = [NS(contours=[contour], transform=NS(**IDENTITY))]

    @property
    def boundingBox(self) -> Any:
        raise AssertionError("measure must not read the cached boundingBox (fl#8575)")


class Package:
    """flPackage double: masters, glyph layers with boxes, and zones per master."""

    def __init__(self, outlines: dict, zones: dict, package_id: int = 21) -> None:
        self.id = package_id
        self.isNull = False
        self.outlines = outlines
        self.zones = zones
        self.masters = list(outlines)
        self.master = self.masters[0]

    def findName(self, name: str) -> Any:
        if not any(name in glyphs for glyphs in self.outlines.values()):
            return None
        return NS(findLayer=lambda master: self.layer(name, master))

    def layer(self, name: str, master: str) -> Any:
        extent = self.outlines.get(master, {}).get(name)
        if extent is None:
            return None
        if extent == "null":
            return Layer(0, 0, null=True)
        return Layer(0, 700, broken=True) if extent == "broken" else Layer(*extent)


class Backend:
    """Recording ``zone_editor.Backend`` double over a ``Package``."""

    def __init__(self, host: NS, data: Any) -> None:
        self.host, self.data = host, data
        self.applied: list = []
        self.apply_error: BaseException | None = None
        self.wrong_result = False
        self.capture_error: Exception | None = None

    def capture(self) -> Any:
        package = self.host.package
        if self.capture_error is not None:
            raise self.capture_error
        if package is None:
            raise ValueError("Open the font before you edit its zones.")
        z = self.data
        masters = []
        for name in package.masters:
            top, bottom = package.zones.get(name, ((), ()))
            masters.append(
                z.Master(
                    name,
                    500,
                    700,
                    z.Zones(
                        tuple(
                            z.Zone(p, w, n, z.Origin(f"Top:{n}", b""))
                            for p, w, n in top
                        ),
                        tuple(
                            z.Zone(p, w, n, z.Origin(f"Bottom:{n}", b""))
                            for p, w, n in bottom
                        ),
                    ),
                )
            )
        return z.Snapshot(package.id, package.master, tuple(masters))

    def apply(self, before: Any, changes: tuple) -> Any:
        self.applied.append(changes)
        if self.apply_error is not None:
            raise self.apply_error
        after = {change.master: change.after for change in changes}
        if self.wrong_result:
            after = {name: self.data.Zones() for name in after}
        package = self.host.package
        for name, zones in after.items():
            package.zones[name] = (
                tuple((z.position, z.width, z.name) for z in zones.top),
                tuple((z.position, z.width, z.name) for z in zones.bottom),
            )
        return self.data.Snapshot(
            before.package_id,
            before.current_master,
            tuple(
                self.data.Master(
                    m.name, m.x_height, m.caps_height, after.get(m.name, m.zones)
                )
                for m in before.masters
            ),
        )


@pytest.fixture
def module(studio_host):  # noqa: F811
    from fontlabapp.studios.vertical_metrics import zones

    return zones


# ---------------------------------------------------------------- pure functions
@pytest.mark.parametrize(
    ("flat", "curved", "top", "expected"),
    [
        (700, 712.4, True, (700, 12)),
        (0.4, -12.6, False, (0, 13)),
        (500, 490, True, (500, 0)),
        (0, 3, False, (0, 0)),
    ],
)
def test_overshoot_zone_when_measured_then_edge_and_outward_width(
    module, flat, curved, top, expected
):
    assert module.overshoot_zone(flat, curved, top) == expected, (
        f"overshoot zone {flat}/{curved}/{top}"
    )


def test_suggestions_when_all_glyphs_measured_then_three_zones_in_rule_order(module):
    found = module.suggestions(OUTLINES["Regular"])
    assert found == [
        module.Suggestion("baseline", False, 0, 12),
        module.Suggestion("x-height", True, 500, 10),
        module.Suggestion("caps", True, 700, 12),
    ], (
        f"suggestions: baseline from H/O bottoms, x-height from x/o tops, caps from H/O tops, got {found}"
    )
    assert module.missing(OUTLINES["Regular"]) == [], "suggestions: nothing is skipped"


def test_suggestions_when_a_glyph_is_missing_then_its_rules_are_skipped(module):
    extents = {"H": (0, 700), "O": None, "x": (0, 500), "o": (-10, 510)}
    assert [s.name for s in module.suggestions(extents)] == ["x-height"], (
        "suggestions: no O, no baseline or caps zone"
    )
    assert module.missing(extents) == ["baseline", "caps"], (
        "missing: the skipped rules are named"
    )


def test_merge_when_zone_at_same_position_then_replaced_keeping_name_and_identity(
    module,
):
    from fontlabapp.metrics.zones import data as z

    origin = z.Origin("Top:T: 500", b"")
    zones = z.Zones(
        (z.Zone(500, 8, "T: 500", origin), z.Zone(700, 10, "cap")),
        (z.Zone(-250, 10, "desc"),),
    )
    merged, replaced = module.merge(
        zones, [module.Suggestion("x-height", True, 500, 12)]
    )
    assert replaced == [zones.top[0]], (
        f"merge: the zone at 500 is replaced, got {replaced}"
    )
    assert z.Zone(500, 12, "T: 500", origin) in merged.top, (
        f"merge: name and origin kept, got {merged.top}"
    )
    assert zones.top[1] in merged.top and merged.bottom == zones.bottom, (
        "merge: other zones stay"
    )


def test_merge_when_only_name_matches_then_that_zone_is_replaced(module):
    from fontlabapp.metrics.zones import data as z

    zones = z.Zones((z.Zone(690, 20, "caps", z.Origin("Top:caps", b"")),), ())
    merged, replaced = module.merge(zones, [module.Suggestion("caps", True, 700, 12)])
    assert replaced == [zones.top[0]] and merged.top == (
        z.Zone(700, 12, "caps", z.Origin("Top:caps", b"")),
    ), f"merge: same name replaced, got {merged}"


def test_merge_when_nothing_matches_then_zone_is_added_without_identity(module):
    from fontlabapp.metrics.zones import data as z

    zones = z.Zones((), (z.Zone(-250, 10, "desc"),))
    merged, replaced = module.merge(
        zones, [module.Suggestion("baseline", False, 0, 12)]
    )
    assert replaced == [None] and z.Zone(0, 12, "baseline") in merged.bottom, (
        f"merge: a new bottom zone, got {merged}"
    )


def test_merge_when_replaced_zone_has_no_name_then_new_name_and_no_identity(module):
    from fontlabapp.metrics.zones import data as z

    zones = z.Zones((z.Zone(500, 8, "", z.Origin("Top:", b"")),), ())
    merged, _ = module.merge(zones, [module.Suggestion("x-height", True, 500, 12)])
    assert merged.top == (z.Zone(500, 12, "x-height"),), (
        f"merge: a renamed zone gets no source identity, got {merged.top}"
    )


def test_merge_when_two_suggestions_share_a_position_then_one_zone_is_replaced_once(
    module,
):
    from fontlabapp.metrics.zones import data as z

    zones = z.Zones((z.Zone(500, 8, "T: 500", z.Origin("Top:T: 500", b"")),), ())
    proposed = [
        module.Suggestion("x-height", True, 500, 12),
        module.Suggestion("caps", True, 500, 14),
    ]
    merged, replaced = module.merge(zones, proposed)
    assert len(merged.top) == 1 and merged.top[0].width == 14, (
        f"merge: one zone at 500, got {merged.top}"
    )
    assert replaced[0] == zones.top[0] and replaced[1].origin == zones.top[0].origin, (
        "merge: the source zone is claimed once"
    )


def test_measure_when_glyphs_missing_null_or_flat_then_none(module):
    package = Package({"Regular": {"H": (0, 700), "O": "null", "x": (3, 3)}}, {})
    assert module.measure(package, "Regular") == {
        "H": (0.0, 700.0),
        "O": None,
        "x": None,
        "o": None,
    }, "measure: only positive heights count"


def test_measure_when_outline_unreadable_then_none_and_reason(module):
    package = Package({"Regular": {"H": "broken", "O": (-12, 712)}}, {})
    unreadable: dict = {}
    found = module.measure(package, "Regular", unreadable)
    assert found["H"] is None and found["O"] is not None, (
        f"measure: only H is skipped, got {found}"
    )
    assert list(unreadable) == ["H"] and "cubic" in unreadable["H"], (
        f"measure: the reason is kept, got {unreadable}"
    )
    assert module.measure(package, "Regular")["H"] is None, (
        "measure: without a reason dict, still no extent and no error"
    )


def test_measure_when_glyph_is_null_then_its_layers_are_not_read(module):
    package = Package({"Regular": {"H": (0, 700)}}, {})
    read: list = []
    package.findName = lambda name: NS(isNull=True, findLayer=read.append)
    assert set(module.measure(package, "Regular").values()) == {None}, (
        "measure: a null glyph gives no extent"
    )
    assert read == [], "measure: a null glyph's layers are never read"


def test_preview_row_when_new_or_replacing_then_signed_width_and_source(module):
    from fontlabapp.metrics.zones import data as z

    top = module.Suggestion("caps", True, 700, 12)
    assert module.preview_row("Bold", top, None) == [
        "Bold",
        "caps",
        700,
        "+12",
        "nothing: added",
    ], "preview row: new zone"
    bottom = module.Suggestion("baseline", False, 0, 15)
    assert module.preview_row("Bold", bottom, z.Zone(0, 10, "")) == [
        "Bold",
        "baseline",
        0,
        "-15",
        "no name at 0, width 10",
    ], "preview row: replaced zone"


# ---------------------------------------------------------------- panel
def merge(env, *, all_masters=False):
    """Choose the measurement scope and press Merge overshoots in the actual tab."""
    from PythonQt import QtGui

    if not env.opened:
        env.open()
    opened = env.opened[0]
    panel = opened.panel
    panel.scope.setCurrentIndex(int(all_masters))
    next(
        button
        for button in (
            *panel.tab_buttons,
            *panel.widget.findChildren(QtGui.QPushButton),
        )
        if button.text() == "Merge overshoots"
    ).click()
    return opened


def test_panel_when_outline_unreadable_then_named_and_preview_still_shown(
    alignment_studio,
):
    env = alignment_studio
    env.package.outlines["Regular"]["H"] = "broken"
    opened = merge(env)
    text = opened.tool.status
    assert "not measured: H in Regular (A segment needs" in text
    assert "baseline in Regular, caps in Regular" in text
    assert opened.shell.apply_button.isEnabled()
    opened.shell.apply_button.click()
    assert env.backend.applied, opened.tool.status


def test_panel_when_no_font_then_message_and_apply_off(alignment_studio):
    env = alignment_studio
    env.host.package = None
    shell = env.open()
    panel = env.opened[0].panel
    assert "Open a font" in panel.subtitle.text()
    assert not shell.apply_button.isEnabled() and not panel.suggested.count()


def test_panel_when_merged_then_current_master_preview_and_apply_on(alignment_studio):
    opened = merge(alignment_studio)
    table = opened.panel.suggested
    assert [[table.cell(r, c) for c in range(5)] for r in range(table.count())] == [
        ["Regular", "baseline", "0", "-12", "baseline at 0, width 15"],
        ["Regular", "x-height", "500", "+10", "x-height at 500, width 12"],
        ["Regular", "caps", "700", "+12", "nothing: added"],
    ]
    assert opened.tool.status == "3 suggested zones"
    assert opened.shell.apply_button.isEnabled()


def test_panel_when_apply_then_previewed_plan_written_once(alignment_studio):
    env = alignment_studio
    opened = merge(env, all_masters=True)
    assert opened.panel.suggested.count() == 6
    opened.shell.apply_button.click()
    (changes,) = env.backend.applied
    assert [c.master for c in changes] == ["Regular", "Bold"]
    assert env.requested == [
        (env.package.id, "Vertical Metrics: set zones of Regular, Bold")
    ]
    assert env.package.zones["Bold"] == (
        ((520, 14, "x-height"), (700, 16, "caps")),
        ((0, 15, "baseline"),),
    )
    assert "Wrote 6 zones in 2 masters" in opened.tool.status
    assert not opened.shell.apply_button.isEnabled()


def test_panel_when_zones_already_match_then_apply_off(alignment_studio):
    alignment_studio.package.zones["Regular"] = (
        ((700, 12, "caps"), (500, 10, "x-height")),
        ((0, 12, "baseline"),),
    )
    opened = merge(alignment_studio)
    assert opened.tool.status.endswith("the zones already match")
    assert not opened.shell.apply_button.isEnabled()


def test_panel_when_glyph_missing_then_status_names_skipped_rules(alignment_studio):
    del alignment_studio.package.outlines["Regular"]["O"]
    opened = merge(alignment_studio)
    assert (
        opened.tool.status
        == "1 suggested zone · not measured: baseline in Regular, caps in Regular"
    )


def test_panel_when_glyphs_change_after_preview_then_apply_refused(alignment_studio):
    env = alignment_studio
    opened = merge(env)
    env.package.outlines["Regular"]["o"] = (-11, 511)
    opened.shell.apply_button.click()
    assert not env.backend.applied
    assert "H, O, x or o changed since the preview" in opened.tool.status
    opened.tool.reload()
    merge(env)
    assert opened.shell.apply_button.isEnabled()
    assert opened.panel.suggested.cell(1, 3) == "+11"


def test_panel_when_zones_stale_then_refused_and_still_usable(alignment_studio):
    from fontlabapp.metrics.zones import native

    env = alignment_studio
    opened = merge(env)
    env.package.zones.clear()
    env.backend.apply_error = ValueError(native.STALE_TEXT)
    opened.shell.apply_button.click()
    assert not env.package.zones and not opened.panel.locked
    assert "The font, its masters or its zones changed" in opened.tool.status
    assert not opened.shell.apply_button.isEnabled()
    env.backend.apply_error = None
    opened.tool.reload()
    merge(env)
    assert opened.shell.apply_button.isEnabled()


@pytest.mark.parametrize("kind", ["row", "rolled", "WINDOW_TEXT", "THREAD_TEXT"])
def test_panel_when_backend_refuses_unchanged_then_message_and_usable(
    alignment_studio, kind
):
    from fontlabapp.core.history import masters
    from fontlabapp.metrics.zones import native

    env = alignment_studio
    opened = merge(env)
    if kind == "row":
        error = native.RowRefusal("Zone names repeat in Top of 'Regular'.")
    elif kind == "rolled":
        error = masters.RolledBackError(
            "Alignment Zones", RuntimeError("write failed"), native.RESTORED_TEXT
        )
    else:
        error = ValueError(getattr(masters, kind))
    env.backend.apply_error = error
    opened.shell.apply_button.click()
    assert str(error) in opened.tool.status
    assert not opened.panel.locked and opened.panel.measured
    assert opened.shell.apply_button.isEnabled()
    env.backend.apply_error = None
    opened.shell.apply_button.click()
    assert (
        len(env.backend.applied) == 2
        and "Wrote 3 zones in 1 master" in opened.tool.status
    )


def test_panel_when_window_guard_refuses_then_no_master_switch_or_write(
    alignment_studio, monkeypatch
):
    from fontlabapp.core.history import masters
    from fontlabapp.metrics.zones import native

    env = alignment_studio
    opened = merge(env)
    calls = []

    def guard(package, host):
        calls.append("guard")
        if len(calls) == 1:
            raise ValueError(masters.WINDOW_TEXT)

    def check(snapshot):
        calls.append("check")
        raise ValueError(native.STALE_TEXT)

    monkeypatch.setattr(env.backend, "apply", native.apply)
    monkeypatch.setattr(native, "_native", lambda name: None)
    monkeypatch.setattr(native, "require_font_window", guard)
    monkeypatch.setattr(native, "check", check)
    monkeypatch.setattr(
        native, "commit_masters", lambda *a, **k: pytest.fail("unexpected write")
    )
    opened.shell.apply_button.click()
    assert calls == ["guard"] and masters.WINDOW_TEXT in opened.tool.status
    assert opened.shell.apply_button.isEnabled()
    opened.shell.apply_button.click()
    assert calls == ["guard", "guard", "check"]


def test_panel_when_write_interrupted_then_locked_and_interrupt_raised(
    alignment_studio,
):
    opened = merge(alignment_studio)
    alignment_studio.backend.apply_error = KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        opened.panel.apply()
    assert opened.panel.locked
    opened.tool.reload()
    assert "Zones may be partly written" in opened.panel.subtitle.text()
    assert not opened.shell.apply_button.isEnabled()


def test_panel_when_refresh_fails_after_write_then_success_still_shown(
    alignment_studio,
):
    env = alignment_studio
    opened = merge(env)
    env.backend.capture_error = ValueError("capture failed")
    opened.shell.apply_button.click()
    assert len(env.backend.applied) == 1
    assert "Wrote 3 zones in 1 master" in opened.tool.status
    assert (
        "Refresh failed." in opened.tool.status
        and "capture failed" in opened.tool.status
    )
    assert not opened.shell.apply_button.isEnabled()


@pytest.mark.parametrize("kind", ["unrestored", "foreign", "not-stored"])
def test_panel_when_write_outcome_unknown_then_message_and_locked(
    alignment_studio, kind
):
    from fontlabapp.core.history import glyphs, masters

    backend = alignment_studio.backend
    opened = merge(alignment_studio)
    if kind == "unrestored":
        backend.apply_error = masters.UnrestoredError(
            "Alignment Zones", [RuntimeError("restore failed")]
        )
    elif kind == "not-stored":
        backend.apply_error = glyphs.unstored_error(["zones of master Regular"])
    else:
        backend.wrong_result = True
    opened.shell.apply_button.click()
    assert opened.tool.status and "Wrote" not in opened.tool.status
    assert opened.panel.locked
    opened.tool.reload()
    assert "Zones may be partly written" in opened.panel.subtitle.text()
    assert not opened.shell.apply_button.isEnabled()


def test_panel_when_font_switched_then_apply_refused(alignment_studio, monkeypatch):
    from fontlabapp.metrics.zones import native

    monkeypatch.setattr(alignment_studio.backend, "apply", native.apply)
    monkeypatch.setattr(
        native, "commit_masters", lambda *a, **k: pytest.fail("unexpected write")
    )
    env = alignment_studio
    opened = merge(env)
    env.host.package = Package(OUTLINES, {}, package_id=99)
    opened.shell.apply_button.click()
    assert not env.host.package.zones
    assert "The font, its masters or its zones changed" in opened.tool.status
