# this_file: tests/test_cov_a_fontinfo.py
# SPDX-License-Identifier: Apache-2.0
# ruff: noqa: F811
# The imported host fixture is resolved by pytest, not by these parameter names.

"""Coverage round A: the four Font Info dialogs on the real App panel shell."""

from __future__ import annotations

import runpy
from types import SimpleNamespace as NS
from typing import Any, ClassVar

import pytest
from _cov_a_support import ROOT, Host, host as host_fixture  # noqa: F401
from _cov_b_support import SpinBox
from _wp07_routes import behavior_path

FONT_INFO = "Font Info/"


class MasterPackage:
    """Package double: per-master Font Info records and a switchable master."""

    def __init__(
        self,
        masters: tuple[str, ...] = ("Regular", "Bold"),
        package_id: int = 11,
        **fields: Any,
    ) -> None:
        self.id = package_id
        self.fgId = 100 + package_id
        self.masters = list(masters)
        self.master = self.masters[0]
        self.infos = {m: NS(**fields) for m in self.masters}
        self.switches: list[str] = []

    @property
    def info(self) -> Any:
        return self.infos[self.master]

    @property
    def versionMajor(self) -> int:
        return self.info.versionMajor

    @property
    def versionMinor(self) -> int:
        return self.info.versionMinor

    def setMaster(self, name: str) -> None:
        self.switches.append(name)
        self.master = name


def recorder(host: Host, writes: list) -> dict:
    """``write_font_info`` double that records the plan and applies it to the package."""

    def write(package: Any, changes: list, *, undo_name: str) -> dict:
        writes.append((list(changes), undo_name))
        for master, key, _old, new in changes:
            for name, info in package.infos.items():
                if master is None or master == name:
                    setattr(info, key, new)
        return {"changed": len(changes)}

    return {"write_font_info": write}


def open_package(host: Host, **fields: Any) -> MasterPackage:
    host.package = MasterPackage(**fields)
    return host.package


# ---- Bump Font Version -----------------------------------------------------------

BUMP = {
    "versionMajor": 1,
    "versionMinor": 5,
    "openTypeNameVersion": "Version 1.005",
    "note": "",
}


def bump_tool(host: Host, writes: list) -> Any:
    return host.load(
        FONT_INFO + "Bump Font Version.py", scripting=recorder(host, writes)
    )


@pytest.mark.parametrize(
    ("major", "minor", "mode", "expected"),
    [
        (1, 5, "minor", (1, 6)),
        (1, 999, "minor", (2, 0)),
        (1, 5, "major", (2, 0)),
        (0, 0, "minor", (0, 1)),
    ],
)
def test_bumped_when_valid_then_expected_version(host, major, minor, mode, expected):
    tool = bump_tool(host, [])
    assert tool.bumped(major, minor, mode) == expected, f"{major}.{minor} {mode}"


@pytest.mark.parametrize(
    ("major", "minor", "mode", "message"),
    [
        (65535, 999, "minor", "exceed 65535"),
        (65535, 0, "major", "exceed 65535"),
        (1, 1000, "minor", "major 0–65535"),
        (-1, 0, "minor", "major 0–65535"),
        (1, 0, "patch", "major 0–65535"),
        (1.5, 0, "minor", "major 0–65535"),
    ],
)
def test_bumped_when_out_of_range_then_refused(host, major, minor, mode, message):
    tool = bump_tool(host, [])
    with pytest.raises(ValueError, match=message):
        tool.bumped(major, minor, mode)


def test_bump_dialog_when_opened_then_preview_lists_version_and_dated_notes(host):
    writes: list = []
    tool = bump_tool(host, writes)
    package = open_package(host, **BUMP)
    package.infos["Bold"].note = "Existing"
    dialog = tool.Dialog(None)
    assert dialog.table.rowCount == 5, (
        "Three version fields plus one dated note per master"
    )
    assert dialog.table.row_texts(0) == ["Major version", "1", "1"], (
        "bump dialog when opened then preview lists version and dated notes: expected dialog.table.row_texts(0) == ['Major version', '1', '1']"
    )
    assert dialog.table.row_texts(1) == ["Minor version", "5", "6"], (
        "bump dialog when opened then preview lists version and dated notes: expected dialog.table.row_texts(1) == ['Minor version', '5', '6']"
    )
    assert dialog.table.row_texts(2)[2] == "Version 1.006", (
        "bump dialog when opened then preview lists version and dated notes: expected dialog.table.row_texts(2)[2] == 'Version 1.006'"
    )
    assert dialog.table.row_texts(3)[0] == "Note · Regular", (
        "bump dialog when opened then preview lists version and dated notes: expected dialog.table.row_texts(3)[0] == 'Note · Regular'"
    )
    assert dialog.table.row_texts(4)[2].startswith("Existing\n"), (
        "Existing note text is kept"
    )
    assert dialog.apply_button.isEnabled() and dialog._preview_valid, (
        "bump dialog when opened then preview lists version and dated notes: expected dialog.apply_button.isEnabled() and dialog._preview_valid"
    )
    assert (
        dialog.status.text == "Minor uses three digits; existing notes are preserved."
    ), (
        "bump dialog when opened then preview lists version and dated notes: unexpected result"
    )
    assert package.master == "Regular" and package.switches[-1] == "Regular", (
        "Master is restored"
    )


def test_bump_dialog_when_mode_major_then_minor_resets(host):
    tool = bump_tool(host, [])
    open_package(host, **BUMP)
    dialog = tool.Dialog(None)
    dialog.mode.setCurrentIndex(1)
    assert dialog.table.row_texts(0) == ["Major version", "1", "2"], (
        "bump dialog when mode major then minor resets: expected dialog.table.row_texts(0) == ['Major version', '1', '2']"
    )
    assert dialog.table.row_texts(1) == ["Minor version", "5", "0"], (
        "bump dialog when mode major then minor resets: expected dialog.table.row_texts(1) == ['Minor version', '5', '0']"
    )


def test_bump_dialog_when_dated_note_off_then_only_version_rows(host):
    tool = bump_tool(host, [])
    package = open_package(host, **BUMP)
    dialog = tool.Dialog(None)
    package.switches.clear()
    dialog.date_note.setChecked(False)
    assert dialog.table.rowCount == 3, (
        "Without notes only the three version fields remain"
    )
    assert package.switches == [], "Notes off means no master switching"


def test_bump_dialog_when_apply_then_plan_written_and_next_bump_previewed(host):
    writes: list = []
    tool = bump_tool(host, writes)
    package = open_package(host, **BUMP)
    dialog = tool.Dialog(None)
    dialog.apply()
    changes, undo = writes[0]
    assert undo == "Bump Font Version" and len(changes) == 5, (
        "bump dialog when apply then plan written and next bump previewed: expected undo == 'Bump Font Version' and len(changes) == 5"
    )
    assert ("versionMinor" in [c[1] for c in changes]) and package.infos[
        "Regular"
    ].versionMinor == 6, (
        "bump dialog when apply then plan written and next bump previewed: unexpected result"
    )
    assert dialog.last_result == {"changed": 5}, (
        "bump dialog when apply then plan written and next bump previewed: expected dialog.last_result == {'changed': 5}"
    )
    assert dialog.table.row_texts(1) == ["Minor version", "6", "7"], (
        "Preview moves on to the next bump"
    )
    assert (
        dialog.status.text
        == "Updated the version. The table now shows the next version."
    ), (
        "bump dialog when apply then plan written and next bump previewed: unexpected result"
    )


def test_bump_dialog_when_version_cannot_grow_then_status_explains_and_apply_disabled(
    host,
):
    tool = bump_tool(host, [])
    open_package(
        host, versionMajor=65535, versionMinor=999, openTypeNameVersion="v", note=""
    )
    dialog = tool.Dialog(None)
    assert dialog.status.text == "The major version would exceed 65535.", (
        "bump dialog when version cannot grow then status explains and apply disabled: expected dialog.status.text == 'The major version would exceed 65535.'"
    )
    assert not dialog.apply_button.isEnabled() and not dialog._preview_valid, (
        "bump dialog when version cannot grow then status explains and apply disabled: expected not dialog.apply_button.isEnabled() and (not dialog._preview_valid)"
    )


def test_bump_dialog_when_no_font_then_nothing_to_apply(host):
    tool = bump_tool(host, [])
    dialog = tool.Dialog(None)
    assert not dialog.apply_button.isEnabled(), (
        "bump dialog when no font then nothing to apply: expected not dialog.apply_button.isEnabled()"
    )
    assert dialog.subtitle.text == "Open a font, then reopen this tool.", (
        "bump dialog when no font then nothing to apply: expected dialog.subtitle.text == 'Open a font, then reopen this tool.'"
    )


def test_bump_dialog_when_font_switched_then_apply_refused(host):
    writes: list = []
    tool = bump_tool(host, writes)
    open_package(host, **BUMP)
    dialog = tool.Dialog(None)
    host.package = MasterPackage(package_id=99, **BUMP)
    with pytest.raises(ValueError, match="Activate the original font"):
        dialog.apply()
    assert writes == [], "A foreign font is never written"


def test_bump_run_when_called_then_plan_applied_in_one_write(host):
    writes: list = []
    tool = bump_tool(host, writes)
    package = open_package(host, **BUMP)
    assert tool.run(package, "minor", False, "2026-01-02") == {"changed": 3}, (
        "bump run when called then plan applied in one write: expected tool.run(package, 'minor', False, '2026-01-02') == {'changed': 3}"
    )
    assert [c[1] for c in writes[0][0]] == [
        "versionMajor",
        "versionMinor",
        "openTypeNameVersion",
    ], "bump run when called then plan applied in one write: unexpected result"


def test_bump_version_plan_when_dated_then_note_line_uses_day_and_name(host):
    tool = bump_tool(host, [])
    package = open_package(host, **BUMP)
    package.infos["Bold"].note = "Old"
    plan = tool.version_plan(package, "minor", True, "2026-01-02")
    notes = {c[0]: c[3] for c in plan if c[1] == "note"}
    assert notes == {
        "Regular": "2026-01-02: Version 1.006",
        "Bold": "Old\n2026-01-02: Version 1.006",
    }, (
        "bump version plan when dated then note line uses day and name: unexpected result"
    )


def test_bump_main_when_run_as_script_then_window_opens(host):
    bump_tool(host, [])
    open_package(host, **BUMP)
    runpy.run_path(
        str(behavior_path(ROOT / "Scripts/Font Info/Bump Font Version.py")),
        run_name="__main__",
    )
    assert "fontinfo_version_bumper" in host.windows(), (
        "bump main when run as script then window opens: expected 'fontinfo_version_bumper' in host.windows()"
    )


# ---- Names and Credits -----------------------------------------------------------

NAMES = {
    "familyName": "Acme",
    "styleName": "Regular",
    "openTypeNameDesigner": "Ann",
    "copyright": "(c) Acme",
    "openTypeNameVersion": "Version 1.005",
}


def names_tool(host: Host, writes: list) -> Any:
    return host.load(
        FONT_INFO + "Names and Credits.py", scripting=recorder(host, writes)
    )


def test_validate_names_when_blank_or_control_or_bad_version_then_refused(host):
    tool = names_tool(host, [])
    assert tool.validate_names(dict(NAMES)) == NAMES, (
        "validate names when blank or control or bad version then refused: expected tool.validate_names(dict(NAMES)) == NAMES"
    )
    with pytest.raises(ValueError, match="must not be blank"):
        tool.validate_names({**NAMES, "styleName": "  "})
    with pytest.raises(ValueError, match="control characters"):
        tool.validate_names({**NAMES, "copyright": "a\nb"})
    with pytest.raises(ValueError, match="Version major.minor"):
        tool.validate_names({**NAMES, "openTypeNameVersion": "1.005"})
    assert tool.validate_names(
        {**NAMES, "openTypeNameVersion": "Version 2.1; build 3"}
    ), (
        "validate names when blank or control or bad version then refused: unexpected result"
    )


def test_names_run_when_values_valid_then_style_scoped_to_current_master(host):
    writes: list = []
    tool = names_tool(host, writes)
    package = open_package(host, **NAMES)
    tool.run(package, {**NAMES, "styleName": "Book"})
    scopes = {c[1]: c[0] for c in writes[0][0]}
    assert scopes["styleName"] == "Regular" and scopes["familyName"] is None, (
        "names run when values valid then style scoped to current master: expected scopes['styleName'] == 'Regular' and scopes['familyName'] is None"
    )
    assert writes[0][1] == "Names & Credits", (
        "names run when values valid then style scoped to current master: expected writes[0][1] == 'Names & Credits'"
    )


def test_names_dialog_when_opened_then_fields_prefilled_and_nothing_changed(host):
    tool = names_tool(host, [])
    open_package(host, **NAMES)
    dialog = tool.Dialog(None)
    assert {k: e.text for k, e in dialog.fields.items()} == NAMES, (
        "names dialog when opened then fields prefilled and nothing changed: expected {k: e.text for k, e in dialog.fields.items()} == NAMES"
    )
    assert dialog.table.rowCount == 0 and not dialog.apply_button.isEnabled(), (
        "names dialog when opened then fields prefilled and nothing changed: expected dialog.table.rowCount == 0 and (not dialog.apply_button.isEnabled())"
    )
    assert dialog.status.text == "Edit a field to see it in the list."
    assert dialog.subtitle.text == (
        "Style applies to the current master. The other fields apply to the whole font."
    )


def test_names_dialog_when_field_edited_then_changed_row_and_apply_enabled(host):
    writes: list = []
    tool = names_tool(host, writes)
    package = open_package(host, **NAMES)
    dialog = tool.Dialog(None)
    dialog.fields["familyName"].setText("Acme Sans")
    dialog.fields["styleName"].setText("Book")
    assert dialog.table.rowCount == 2, (
        "names dialog when field edited then changed row and apply enabled: expected dialog.table.rowCount == 2"
    )
    assert dialog.table.row_texts(0) == ["Family", "Acme", "Acme Sans"], (
        "names dialog when field edited then changed row and apply enabled: expected dialog.table.row_texts(0) == ['Family', 'Acme', 'Acme Sans']"
    )
    assert dialog.apply_button.isEnabled(), (
        "names dialog when field edited then changed row and apply enabled: expected dialog.apply_button.isEnabled()"
    )
    dialog.apply()
    assert package.infos["Regular"].familyName == "Acme Sans", (
        "names dialog when field edited then changed row and apply enabled: expected package.infos['Regular'].familyName == 'Acme Sans'"
    )
    assert dialog.status.text == "Applied 5 fields", (
        "All five planned fields are written"
    )
    assert dialog.table.rowCount == 0, "After apply nothing differs any more"


def test_names_dialog_when_invalid_edit_then_error_status_and_apply_disabled(host):
    tool = names_tool(host, [])
    open_package(host, **NAMES)
    dialog = tool.Dialog(None)
    dialog.fields["styleName"].setText("")
    assert dialog.status.text == "Family and style must not be blank.", (
        "names dialog when invalid edit then error status and apply disabled: expected dialog.status.text == 'Family and style must not be blank.'"
    )
    assert not dialog.apply_button.isEnabled(), (
        "names dialog when invalid edit then error status and apply disabled: expected not dialog.apply_button.isEnabled()"
    )


def test_names_dialog_when_master_changed_then_apply_refused(host):
    writes: list = []
    tool = names_tool(host, writes)
    package = open_package(host, **NAMES)
    dialog = tool.Dialog(None)
    dialog.fields["familyName"].setText("Other")
    package.master = "Bold"
    with pytest.raises(ValueError, match="Master changed since preview"):
        dialog.apply()
    assert writes == [], (
        "names dialog when master changed then apply refused: expected writes == []"
    )


def test_names_dialog_when_no_font_then_empty_form(host):
    tool = names_tool(host, [])
    dialog = tool.Dialog(None)
    assert all(edit.text == "" for edit in dialog.fields.values()), (
        "names dialog when no font then empty form: expected all((edit.text == '' for edit in dialog.fields.values()))"
    )
    assert not dialog.apply_button.isEnabled(), (
        "names dialog when no font then empty form: expected not dialog.apply_button.isEnabled()"
    )


def test_names_main_when_run_as_script_then_window_opens(host):
    names_tool(host, [])
    open_package(host, **NAMES)
    runpy.run_path(
        str(behavior_path(ROOT / "Scripts/Font Info/Names and Credits.py")),
        run_name="__main__",
    )
    assert "fontinfo_names_editor" in host.windows(), (
        "names main when run as script then window opens: expected 'fontinfo_names_editor' in host.windows()"
    )


# ---- Master Metrics Table --------------------------------------------------------

METRICS = {
    "ascender": 800.0,
    "descender": -200.0,
    "xHeight": 500.0,
    "capsHeight": 700.0,
}


class MetricsPackage(MasterPackage):
    """Package double for the master metric properties that the App writer uses."""

    def setMaster(self, name: str, notify: bool = True) -> None:
        self.switches.append((name, notify))
        self.master = name

    def __getattr__(self, name: str) -> Any:
        if name.endswith("_value"):
            return getattr(self.infos[self.master], name.removesuffix("_value"))
        raise AttributeError(name)


def metrics_tool(host: Host, writes: list, pending_note: str = "") -> Any:
    """Load the table with the real ``master_metrics`` and a recording writer."""

    def write(package: Any, values: dict, title: str) -> NS:
        parsed = host.loaded["master_metrics"].parse(
            values
        )  # the real field/alias check
        writes.append((values, title))
        for master, fields in parsed.items():
            for field, value in fields.items():
                setattr(package.infos[master], field, value)
        return NS(
            values=parsed,
            pending_updates=(7,) if pending_note else (),
            pending_note=pending_note,
        )

    def guard(package: Any, native: Any = None) -> None:
        """The Font-window guard double: record the call, raise ``host.guard_error``."""
        host.__dict__.setdefault("guard_calls", []).append(list(package.switches))
        error = getattr(host, "guard_error", None)
        if error is not None:
            raise error

    from PySide6 import QtCore, QtGui, QtWidgets

    qtgui = NS(
        **{name: getattr(QtGui, name) for name in dir(QtGui) if name.startswith("Q")}
    )
    vars(qtgui).update(
        {
            name: getattr(QtWidgets, name)
            for name in dir(QtWidgets)
            if name.startswith("Q")
        }
    )
    host.qapp = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    host.loaded = host.real_app(
        qt=NS(QtCore=QtCore, QtGui=qtgui),
        fontlab=host.native,
        scripting={
            "current_package": lambda expected_id=None: host._current(expected_id)
        },
        modules=(
            "font_history",
            "master_metrics",
            "studios.vertical_metrics.table",
            "studios.vertical_metrics.calculate",
        ),
    )
    host.mp.setattr(host.loaded["master_metrics"], "write_master_metrics", write)
    host.mp.setattr(host.loaded["font_history"], "require_font_window", guard)
    module = host.loaded["studios.vertical_metrics.table"]
    host.mp.setattr(module._shared, "backends", lambda: NS(**host.loaded))
    return module


def metrics_panel(host: Host, module: Any, kind: str = "MetricsTablePanel") -> Any:
    """Construct the actual destination panel with the captured host and owned preview."""
    from unittest.mock import Mock

    from fontlabapp.fontui.appshell import AppShell
    from fontlabapp.studios._kerning import Tool
    from fontlabapp.studios._kerning_app import capture_source

    source = capture_source(lambda: host.package)
    shell = AppShell("Font Metrics", package=source)
    tool = Tool(shell, "Font Metrics")
    tool.package = source()
    tool.masters = list(tool.package.masters) if tool.package is not None else []
    tool.current = tool.package.master if tool.package is not None else ""
    tool.preview = NS(set_layer=Mock())
    panel = getattr(module, kind)(tool)
    shell.tabs.insertTab(0, panel.widget, kind)

    def reload():
        source()
        panel.refresh()

    tool.reload = reload
    panel.refresh()
    shell.tabs.setCurrentIndex(0)
    host.panel = panel
    return panel


def row_texts(grid: Any, index: int) -> list[str]:
    return [grid.cell(index, column) for column in range(grid.view.columnCount())]


def metrics_package(host: Host) -> MasterPackage:
    host.package = MetricsPackage(**METRICS)
    host.package.infos["Bold"].ascender = 820.0
    return host.package


@pytest.mark.parametrize(
    ("values", "message"),
    [
        ([1, 2, 3], "finite metrics"),
        ([float("nan"), 0, 0, 0], "finite metrics"),
        ([800, -200, 500, 40000], "finite metrics"),
        ([800, 10, 500, 700], "Expected descender"),
        ([800, -200, 750, 700], "Expected descender"),
        ([600, -200, 500, 700], "Expected descender"),
    ],
)
def test_validate_metrics_when_invalid_then_refused(host, values, message):
    tool = metrics_tool(host, [])
    with pytest.raises(ValueError, match=message):
        tool.validate_metrics(values)


def test_validate_metrics_when_ordered_then_returned_unchanged(host):
    tool = metrics_tool(host, [])
    assert tool.validate_metrics([800, -200, 500, 700]) == [800, -200, 500, 700], (
        "validate metrics when ordered then returned unchanged: expected tool.validate_metrics([800, -200, 500, 700]) == [800, -200, 500, 700]"
    )


def test_master_values_when_read_then_each_master_listed_and_master_restored(host):
    tool = metrics_tool(host, [])
    package = metrics_package(host)
    assert tool.master_values(package) == [
        ("Regular", [800.0, -200.0, 500.0, 700.0]),
        ("Bold", [820.0, -200.0, 500.0, 700.0]),
    ], (
        "master values when read then each master listed and master restored: unexpected result"
    )
    assert package.master == "Regular", (
        "master values when read then each master listed and master restored: expected package.master == 'Regular'"
    )
    assert package.switches == [
        ("Regular", False),
        ("Bold", False),
        ("Regular", False),
    ], (
        "master values: every switch skips FontLab's notification, as the writer's read-back does"
    )


def test_metrics_run_when_rows_given_then_single_plan_written(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    result = tool.write_changes(
        package,
        tool.plan(tool.master_values(package), [("Regular", [810, -210, 510, 710])]),
        "Master Metrics Table",
    )
    assert result == {"changed": 4, "pending_updates": (), "pending_note": ""}, (
        f"metrics run: four changed fields, got {result}"
    )
    assert writes == [
        (
            {
                "Regular": {
                    "ascender": 810,
                    "descender": -210,
                    "xHeight": 510,
                    "capHeight": 710,
                }
            },
            "Master Metrics Table",
        ),
    ], (
        f"metrics run: one write_master_metrics call with the changed fields, got {writes}"
    )
    assert package.infos["Regular"].capsHeight == 710, (
        "capHeight is written through the App alias capsHeight"
    )


def test_write_changes_when_only_some_values_change_then_only_those_are_requested(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    plan = [("Regular", "ascender", 800.0, 800.0), ("Bold", "ascender", 820.0, 830.0)]
    assert tool.write_changes(package, plan, "Master Metrics Table")["changed"] == 1, (
        "write changes: one value changes"
    )
    assert writes == [({"Bold": {"ascender": 830.0}}, "Master Metrics Table")], (
        f"write changes: unchanged masters are left out, got {writes}"
    )


def test_write_changes_when_nothing_changes_then_writer_not_called(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    assert tool.write_changes(
        package, [("Regular", "ascender", 800.0, 800.0)], "Master Metrics Table"
    ) == {"changed": 0}, "write changes: a no-op plan reports 0"
    assert writes == [], "write changes: a no-op plan makes no Undo step"


@pytest.mark.parametrize(
    "plan",
    [[("Regular", "ascender", 790.0, 810.0)], [("Light", "ascender", 800.0, 810.0)]],
)
def test_write_changes_when_font_differs_from_preview_then_refused_before_write(
    host, plan
):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    with pytest.raises(ValueError, match="changed since preview"):
        tool.write_changes(package, plan, "Master Metrics Table")
    assert writes == [], "write changes: a stale or foreign plan writes nothing"


def test_metrics_run_when_row_invalid_then_nothing_written(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    with pytest.raises(ValueError, match="Expected descender"):
        tool.write_changes(
            package,
            tool.plan(tool.master_values(package), [("Regular", [700, 10, 500, 700])]),
            "Master Metrics Table",
        )
    assert writes == [], (
        "metrics run when row invalid then nothing written: expected writes == []"
    )


def edit_cell(dialog: Any, row: int, column: int, text: str) -> None:
    """Edit a table cell the way a user would, then notify the view."""
    dialog.grid.set_cell(row, column, text)


def test_metrics_dialog_when_opened_then_one_row_per_master_and_apply_disabled(host):
    tool = metrics_tool(host, [])
    metrics_package(host)
    dialog = metrics_panel(host, tool)
    assert dialog.grid.view.rowCount() == 2 and row_texts(dialog.grid, 1)[:2] == [
        "Bold",
        "820",
    ], (
        "metrics dialog when opened then one row per master and apply disabled: unexpected result"
    )
    assert [dialog.grid.view.item(i, 0).text() for i in range(2)] == ["Regular", "Bold"]
    assert dialog.grid.selected() == [], (
        "Before selection the diagram defaults to the first master"
    )
    assert not dialog.tool.shell.apply_button.isHidden()
    assert not dialog.tool.shell.apply_button.isEnabled(), (
        "Unedited metrics have nothing to apply"
    )
    assert (
        dialog.subtitle.text() == "Double-click a height to edit it in font units."
    ), (
        "metrics dialog when opened then one row per master and apply disabled: unexpected result"
    )


def test_metrics_dialog_when_value_edited_then_plan_ready_and_apply_writes(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    dialog = metrics_panel(host, tool)
    edit_cell(dialog, 0, 1, "810")
    assert dialog.tool.shell.apply_button.isEnabled(), "A changed number enables Apply"
    assert dialog.changes[0] == ("Regular", "ascender", 800.0, 810.0), (
        "metrics dialog when value edited then plan ready and apply writes: expected dialog.changes[0] == ('Regular', 'ascender', 800.0, 810.0)"
    )
    dialog.apply()
    assert (
        package.infos["Regular"].ascender == 810.0
        and dialog.last_result["changed"] == 1
    ), f"metrics dialog apply: one changed field written, got {dialog.last_result}"
    assert (
        dialog.tool.shell.status.text()
        == "Vertical Metrics: set metrics of Regular. Changed 1 metric field"
    ), f"metrics dialog apply: singular status, got {dialog.tool.shell.status.text()!r}"
    assert not dialog.tool.shell.apply_button.isEnabled(), (
        "After apply the table equals the font"
    )


def test_metrics_dialog_when_refresh_fails_after_write_then_success_still_shown(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    write = host.loaded["master_metrics"].write_master_metrics

    def write_then_switch_font(*args: Any, **kwargs: Any) -> Any:
        result = write(*args, **kwargs)
        host.package = MetricsPackage(
            package_id=99, **METRICS
        )  # the new preview will refuse
        return result

    host.mp.setattr(
        host.loaded["master_metrics"], "write_master_metrics", write_then_switch_font
    )
    dialog = metrics_panel(host, tool)
    edit_cell(dialog, 0, 1, "810")
    dialog.tool.shell.apply_button.click()
    assert (
        package.infos["Regular"].ascender == 810.0
        and dialog.last_result["changed"] == 1
    ), f"metrics dialog: the write is recorded, got {dialog.last_result}"
    assert dialog.tool.shell.status.text() == (
        "Vertical Metrics: set metrics of Regular. Changed 1 metric field · Refresh failed: The original font is no longer current; reopen this tool."
    ), (
        f"metrics dialog: both the write and the failed preview are shown, got {dialog.tool.shell.status.text()!r}"
    )


def test_metrics_dialog_when_glyph_ids_queued_then_status_discloses_note(host):
    tool = metrics_tool(host, [], pending_note="Dates may change (8537).")
    metrics_package(host)
    dialog = metrics_panel(host, tool)
    edit_cell(dialog, 1, 3, "520")
    dialog.apply()
    assert dialog.last_result["pending_updates"] == (7,), (
        f"metrics dialog: queued ids are kept, got {dialog.last_result}"
    )
    assert (
        dialog.tool.shell.status.text()
        == "Vertical Metrics: set metrics of Bold. Changed 1 metric field · Dates may change (8537)."
    ), (
        f"metrics dialog: the date note reaches the status, got {dialog.tool.shell.status.text()!r}"
    )


def test_metrics_dialog_when_writer_refuses_then_message_shown_and_font_unchanged(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    message = host.loaded["font_history"].WINDOW_TEXT

    def refuse(*_: Any, **__: Any) -> None:
        raise ValueError(message)  # as commit_masters' own Font-window guard raises

    host.mp.setattr(host.loaded["master_metrics"], "write_master_metrics", refuse)
    dialog = metrics_panel(host, tool)
    edit_cell(dialog, 0, 1, "810")
    dialog.tool.shell.apply_button.click()
    assert message in dialog.tool.shell.status.text(), (
        f"metrics dialog: the refusal text reaches the user, got {dialog.tool.shell.status.text()!r}"
    )
    assert (
        package.infos["Regular"].ascender == 800.0
        and not dialog.tool.shell.apply_button.isEnabled()
    ), "metrics dialog: nothing written; Apply off until a new preview"


def test_write_changes_when_font_window_guard_refuses_then_no_master_switch(host):
    writes: list = []
    tool = metrics_tool(host, writes)
    package = metrics_package(host)
    host.guard_error = ValueError(host.loaded["font_history"].WINDOW_TEXT)
    package.switches.clear()
    with pytest.raises(ValueError, match="Activate the Font window"):
        tool.write_changes(
            package, [("Regular", "ascender", 800.0, 810.0)], "Master Metrics Table"
        )
    assert package.switches == [] and writes == [], (
        "write changes: the guard refuses before any master switch or write"
    )
    host.guard_error = None
    tool.write_changes(
        package, [("Regular", "ascender", 800.0, 810.0)], "Master Metrics Table"
    )
    assert host.guard_calls[-1] == [], (
        "write changes: the guard runs before master_values switches masters"
    )


@pytest.mark.parametrize("text", ["abc", "9000000", "50"])
def test_metrics_dialog_when_bad_number_then_error_and_apply_disabled(host, text):
    tool = metrics_tool(host, [])
    metrics_package(host)
    dialog = metrics_panel(host, tool)
    edit_cell(dialog, 0, 2, text)
    assert not dialog.tool.shell.apply_button.isEnabled()
    assert dialog.changes == []
    reason = {
        "abc": "Regular: enter numbers only.",
        "9000000": "Use finite metrics between −32768 and 32767.",
        "50": "Expected descender ≤ 0 ≤ x-height ≤ cap-height ≤ ascender.",
    }[text]
    assert dialog.tool.shell.status.text() == f"Font Metrics: {reason}"


def test_metrics_dialog_when_no_font_then_empty_table(host):
    tool = metrics_tool(host, [])
    dialog = metrics_panel(host, tool)
    assert dialog.values == [] and dialog.grid.view.rowCount() == 0, (
        "metrics dialog when no font then empty table: expected dialog.values == [] and dialog.grid.view.rowCount() == 0"
    )


def test_metrics_dialog_when_row_selected_then_diagram_repainted(host):
    tool = metrics_tool(host, [])
    metrics_package(host)
    dialog = metrics_panel(host, tool)
    host.mp.setattr(
        dialog.diagram, "update", __import__("unittest.mock", fromlist=["Mock"]).Mock()
    )
    dialog.grid.select(1)
    assert dialog.diagram.update.called, (
        "Changing the current cell repaints the diagram"
    )


class InkPainter:
    """QPainter double that records the diagram's drawing operations."""

    Antialiasing = 1
    instances: ClassVar[list[InkPainter]] = []

    def __init__(self, *_: Any) -> None:
        InkPainter.instances.append(self)
        self.texts: list[str] = []
        self.lines = 0
        self.rects = 0
        self.ended = False

    def setRenderHint(self, flag: Any) -> None:
        pass

    def setPen(self, pen: Any) -> None:
        pass

    def fillRect(self, rect: Any, brush: Any) -> None:
        self.rects += 1

    def drawLine(self, a: Any, b: Any) -> None:
        self.lines += 1

    def drawText(self, point: Any, text: str) -> None:
        self.texts.append(text)

    def end(self) -> None:
        self.ended = True


def paint(dialog: Any, tool: Any) -> InkPainter:
    InkPainter.instances = []
    tool.QtGui.QPainter = InkPainter
    dialog.diagram.resize(400, 200)
    dialog.diagram.paintEvent(None)
    return InkPainter.instances[0]


def test_metrics_diagram_when_painted_then_five_guides_labelled_for_current_row(host):
    tool = metrics_tool(host, [])
    metrics_package(host)
    dialog = metrics_panel(host, tool)
    dialog.grid.select(1)
    painter = paint(dialog, tool)
    assert painter.lines == 5 and painter.rects == 1, (
        "metrics diagram when painted then five guides labelled for current row: expected painter.lines == 5 and painter.rects == 1"
    )
    assert "Ascender 820" in painter.texts and "Baseline 0" in painter.texts, (
        "metrics diagram when painted then five guides labelled for current row: expected 'Ascender 820' in painter.texts and 'Baseline 0' in painter.texts"
    )
    assert "Bold master" in painter.texts, "The diagram names the selected master"
    assert painter.ended and dialog.diagram.paint_error == "", (
        "metrics diagram when painted then five guides labelled for current row: expected painter.ended and dialog.diagram.paint_error == ''"
    )


def test_metrics_diagram_when_no_rows_then_nothing_drawn_but_painter_ended(host):
    tool = metrics_tool(host, [])
    dialog = metrics_panel(host, tool)
    painter = paint(dialog, tool)
    assert painter.texts == [] and painter.ended, (
        "metrics diagram when no rows then nothing drawn but painter ended: expected painter.texts == [] and painter.ended"
    )


def test_metrics_diagram_when_table_invalid_then_error_contained_in_status(host):
    tool = metrics_tool(host, [])
    metrics_package(host)
    dialog = metrics_panel(host, tool)
    dialog.grid.set_cell(0, 1, "bad")
    painter = paint(dialog, tool)
    assert painter.ended, "The painter is ended even when the diagram fails"
    assert (
        dialog.diagram.paint_error == "ValueError('Regular: enter numbers only.')"
        and dialog.status.text() == "Check the values in the metrics table."
        and dialog.tool.shell.status.text()
        == "Font Metrics: Regular: enter numbers only."
    ), (
        "metrics diagram when table invalid then error contained in status: unexpected result"
    )


def test_metrics_main_when_run_as_script_then_window_opens(host):
    metrics_tool(host, [])
    metrics_package(host)
    from fontlabapp.studios.vertical_metrics import app

    calls = []
    host.mp.setattr(app, "show_vertical_metrics", lambda: calls.append("Vertical Metrics"))
    runpy.run_path(str(ROOT / "Scripts/Metrics/Vertical Metrics.py"), run_name="__main__")
    assert calls == ["Vertical Metrics"]


# ---- Glyph Order Preview and Export ----------------------------------------------

ORDER_PATH = FONT_INFO + "Glyph Order Preview and Export.py"
GLYPHS = [(".notdef", []), ("z", []), ("a", [97]), ("alpha", [0x3B1]), ("Ж", [0x416])]


def order_tool(host: Host, closes: list | None = None) -> Any:
    scripting = {}
    if closes is not None:
        scripting["close_script_dialog"] = lambda *a, **k: closes.append((a, k))
    return host.load(ORDER_PATH, scripting=scripting)


def order_font(host: Host, glyphs: list = GLYPHS) -> MasterPackage:
    """Open a package whose legacy font lists ``glyphs`` with their Unicodes."""
    package = open_package(host)
    by_name = {name: NS(fgGlyph=NS(unicodes=codes)) for name, codes in glyphs}
    package.findName = lambda name: by_name[name]
    host.FL.fl.font = [NS(name=name) for name, _ in glyphs]
    return package


def test_glyph_records_when_font_open_then_names_and_unicodes_in_font_order(host):
    tool = order_tool(host)
    package = order_font(host)
    assert tool.glyph_records(package) == GLYPHS, (
        "glyph records when font open then names and unicodes in font order: expected tool.glyph_records(package) == GLYPHS"
    )


def test_glyph_records_when_other_font_active_then_refused(host):
    tool = order_tool(host)
    package = order_font(host)
    host.package = MasterPackage(package_id=77)
    with pytest.raises(ValueError, match="Activate the original font"):
        tool.glyph_records(package)


def test_glyph_records_when_no_font_active_then_refused(host):
    tool = order_tool(host)
    package = order_font(host)
    host.package = None
    with pytest.raises(ValueError, match="Activate the original font"):
        tool.glyph_records(package)


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("Unicode", [".notdef", "a", "alpha", "Ж", "z"]),
        ("Name", [".notdef", "a", "alpha", "z", "Ж"]),
        ("Script", [".notdef", "Ж", "alpha", "a", "z"]),
    ],
)
def test_sorted_order_when_mode_then_notdef_first_and_key_order(host, mode, expected):
    tool = order_tool(host)
    names = [name for name, _ in tool.sorted_order(GLYPHS, mode)]
    assert names == expected, f"{mode} order"


def test_run_when_records_empty_then_empty_text(host):
    tool = order_tool(host)
    assert tool.run([], "Unicode") == "", (
        "run when records empty then empty text: expected tool.run([], 'Unicode') == ''"
    )


def test_order_dialog_when_opened_then_preview_rows_show_old_and_new_index(host):
    tool = order_tool(host)
    order_font(host)
    dialog = tool.Dialog(None)
    assert dialog.table.rowCount == 5, (
        "order dialog when opened then preview rows show old and new index: expected dialog.table.rowCount == 5"
    )
    assert dialog.table.row_texts(0) == [".notdef", "0", "0", "Unencoded"], (
        "order dialog when opened then preview rows show old and new index: expected dialog.table.row_texts(0) == ['.notdef', '0', '0', 'Unencoded']"
    )
    assert dialog.table.row_texts(1) == ["a", "2", "1", "Latin"], (
        "order dialog when opened then preview rows show old and new index: expected dialog.table.row_texts(1) == ['a', '2', '1', 'Latin']"
    )
    assert dialog.last_result["order"] == [".notdef", "a", "alpha", "Ж", "z"], (
        "order dialog when opened then preview rows show old and new index: expected dialog.last_result['order'] == ['.notdef', 'a', 'alpha', 'Ж', 'z']"
    )
    assert dialog.last_result["text"].startswith(".notdef\na\n"), (
        "order dialog when opened then preview rows show old and new index: expected dialog.last_result['text'].startswith('.notdef\\na\\n')"
    )
    assert (
        dialog.apply_button.isEnabled() and dialog.apply_button.text == "Export order…"
    ), (
        "order dialog when opened then preview rows show old and new index: unexpected result"
    )


def test_order_dialog_when_sort_mode_changed_then_order_follows(host):
    tool = order_tool(host)
    order_font(host)
    dialog = tool.Dialog(None)
    dialog.mode.setCurrentIndex(1)
    assert dialog.last_result["order"] == [".notdef", "a", "alpha", "z", "Ж"], (
        "order dialog when sort mode changed then order follows: expected dialog.last_result['order'] == ['.notdef', 'a', 'alpha', 'z', 'Ж']"
    )
    dialog.mode.setCurrentIndex(2)
    assert dialog.last_result["order"] == [".notdef", "Ж", "alpha", "a", "z"], (
        "order dialog when sort mode changed then order follows: expected dialog.last_result['order'] == ['.notdef', 'Ж', 'alpha', 'a', 'z']"
    )


def test_order_dialog_when_no_font_then_apply_disabled(host):
    tool = order_tool(host)
    dialog = tool.Dialog(None)
    assert dialog.records == [] and not dialog.apply_button.isEnabled(), (
        "order dialog when no font then apply disabled: expected dialog.records == [] and (not dialog.apply_button.isEnabled())"
    )


def test_order_dialog_when_empty_font_then_nothing_to_export(host):
    tool = order_tool(host)
    order_font(host, glyphs=[])
    dialog = tool.Dialog(None)
    assert not dialog.apply_button.isEnabled(), "An empty font has no order to export"


def test_order_dialog_when_apply_then_save_chooser_opened_once_and_reused(host):
    tool = order_tool(host)
    order_font(host)
    dialog = tool.Dialog(None)
    dialog.apply()
    chooser = dialog.chooser
    assert chooser.init_args[1:] == (
        "Export glyph order",
        "glyph-order.txt",
        "Text files (*.txt)",
    ), (
        "order dialog when apply then save chooser opened once and reused: unexpected result"
    )
    chooser.setDefaultSuffix.assert_called_once_with("txt")
    chooser.open.assert_called_once_with()
    dialog.apply()
    assert dialog.chooser is chooser and chooser.open.call_count == 2, (
        "The chooser is reused"
    )


def test_order_dialog_when_file_selected_then_utf8_text_written_and_status_names_file(
    host, tmp_path
):
    tool = order_tool(host)
    order_font(host)
    dialog = tool.Dialog(None)
    dialog.apply()
    target = tmp_path / "order.txt"
    dialog.chooser.fileSelected.emit(str(target))
    assert target.read_text(encoding="utf-8") == ".notdef\na\nalpha\nЖ\nz\n", (
        "order dialog when file selected then utf8 text written and status names file: expected target.read_text(encoding='utf-8') == '.notdef\\na\\nalpha\\nЖ\\nz\\n'"
    )
    assert dialog.status.text == "Exported 5 names to order.txt", (
        "order dialog when file selected then utf8 text written and status names file: expected dialog.status.text == 'Exported 5 names to order.txt'"
    )


def test_order_dialog_when_font_switched_before_export_then_nothing_written(
    host, tmp_path
):
    tool = order_tool(host)
    order_font(host)
    dialog = tool.Dialog(None)
    host.package = MasterPackage(package_id=5)
    with pytest.raises(ValueError, match="Activate the original font"):
        dialog.export_order(tmp_path / "x.txt")
    assert not (tmp_path / "x.txt").exists(), (
        "order dialog when font switched before export then nothing written: expected not (tmp_path / 'x.txt').exists()"
    )


def test_order_dialog_when_closed_then_chooser_released_with_shared_cleanup(host):
    closes: list = []
    tool = order_tool(host, closes)
    order_font(host)
    dialog = tool.Dialog(None)
    dialog.apply()
    chooser = dialog.chooser
    event = object()
    dialog.closeEvent(event)
    args, kwargs = closes[0]
    assert args == (dialog, event, "fontinfo_glyph_order_tool") and kwargs == {
        "children": (chooser,)
    }, (
        "order dialog when closed then chooser released with shared cleanup: unexpected result"
    )
    assert dialog.chooser is None and not dialog._preview_valid, (
        "order dialog when closed then chooser released with shared cleanup: expected dialog.chooser is None and (not dialog._preview_valid)"
    )


def test_order_dialog_when_closed_without_chooser_then_no_children(host):
    closes: list = []
    tool = order_tool(host, closes)
    order_font(host)
    dialog = tool.Dialog(None)
    dialog.closeEvent(object())
    assert closes[0][1] == {"children": ()}, (
        "order dialog when closed without chooser then no children: expected closes[0][1] == {'children': ()}"
    )


def test_order_main_when_run_as_script_then_window_opens(host):
    order_tool(host)
    order_font(host)
    runpy.run_path(
        str(behavior_path(ROOT / "Scripts" / ORDER_PATH)), run_name="__main__"
    )
    assert "fontinfo_glyph_order_tool" in host.windows(), (
        "order main when run as script then window opens: expected 'fontinfo_glyph_order_tool' in host.windows()"
    )


def test_calculator_when_controls_change_then_preview_and_selected_groups_apply(host):
    writes: list = []
    metrics_tool(host, [])
    tool = host.loaded["studios.vertical_metrics.calculate"]
    host.mp.setattr(tool, "write_font_info", recorder(host, writes)["write_font_info"])
    host.mp.setitem(__import__("sys").modules, "FL", host.FL)
    package = open_package(host, **dict.fromkeys(tool.METRIC_FIELDS, 0))
    boxes = {"Regular": (-210.5, 710.2), "Bold": (-240.8, 780.1)}
    layers = {
        name: NS(
            isNull=False,
            boundingBox=NS(
                width=lambda: 500,
                y=lambda low=low: low,
                height=lambda low=low, high=high: high - low,
            ),
        )
        for name, (low, high) in boxes.items()
    }
    glyph = NS(name="A", fgGlyph=NS(unicodes=[65]), findLayer=layers.get)
    host.FL.fl.font = [glyph]
    package.findName = lambda name: glyph
    dialog = metrics_panel(host, tool, "CalculatePanel")
    assert set(dialog.bounds) == set(boxes)
    for master, (low, high) in boxes.items():
        assert dialog.bounds[master] == pytest.approx((low, high, 1))
    assert [check.isChecked() for check in dialog.group_checks] == [False, True, True]
    assert (
        dialog.grid.view.rowCount() == 5 and dialog.tool.shell.apply_button.isEnabled()
    ), dialog.status.text()
    dialog.scope.setCurrentIndex(1)
    dialog.padding.setValue(10)
    dialog.gap.setValue(20)
    assert dialog.grid.view.rowCount() == 10 and package.master == "Regular"
    assert set(dialog.plan) == {
        (master, field, 0, value)
        for master, values in {
            "Regular": (721, -221, 20, 721, 221),
            "Bold": (791, -251, 20, 791, 251),
        }.items()
        for field, value in zip(tool.METRIC_FIELDS[3:], values, strict=True)
    }
    dialog.apply()
    assert (
        len(writes) == 1
        and writes[0][1] == "Vertical Metrics: calculate metrics of Regular, Bold"
    )
    assert package.infos["Bold"].openTypeOS2WinDescent == 251
    assert all(
        getattr(info, key) == 0
        for info in package.infos.values()
        for key in tool.METRIC_FIELDS[:3]
    )
    assert (
        package.master == "Regular" and not dialog.tool.shell.apply_button.isEnabled()
    )
    assert (
        dialog.tool.shell.status.text()
        == "Vertical Metrics: calculate metrics of Regular, Bold. Applied 10 metric fields"
    )


def test_calculator_when_no_font_then_apply_disabled_and_no_bounds(host):
    metrics_tool(host, [])
    tool = host.loaded["studios.vertical_metrics.calculate"]
    dialog = metrics_panel(host, tool, "CalculatePanel")
    assert dialog.bounds == {} and not dialog.tool.shell.apply_button.isEnabled()
    assert not dialog.plan
