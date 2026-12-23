# this_file: tests/test_cov_b_reports.py
"""Drive the Reports dialogs through their real classes with an owned report font."""

import runpy
import sys
from types import SimpleNamespace as NS

import pytest
from _cov_b_support import (
    METRICS,
    ROOT,
    Contour,
    Glyph,
    Layer,
    Node,
    ReportEnv,
    ReportPackage,
    Shape,
    check_clean,
    make_report_package,
    square,
)


@pytest.fixture
def env(monkeypatch, real_app, app_sources):
    """Report font with ten glyphs on two masters; Bold is current."""
    return ReportEnv(monkeypatch, real_app)


@pytest.fixture
def no_font(monkeypatch, real_app, app_sources):
    """No font open."""
    return ReportEnv(monkeypatch, real_app, None)


# ---------------------------------------------------------------- Live Glyph Info
def test_live_when_no_font_then_help_covers_the_report(offscreen_panel):
    from fly.ap.ui import missing_help

    dialog = offscreen_panel("Reports/Live Glyph Info.py")
    assert missing_help(dialog.widget) == []
    assert dialog.big is False, "a small floating tool"
    assert dialog.subtitle.text() == "Open a font and select a glyph."
    assert dialog.table.horizontalHeaderItem(0).toolTip() == "Master"
    assert (
        dialog.close_button.isDefault()
        and dialog.widget.focusWidget() == dialog.close_button
    )
    for label in (dialog.subtitle, dialog.glyph_label, dialog.context, dialog.status):
        assert label.statusTip() and label.toolTip()


def test_live_when_glyph_selected_then_every_master_row_is_shown(env):
    env.select("A")
    del env.package.glyphs["A"].fgGlyph  # Reading flGlyph.fgGlyph can erase the note.
    dialog = env.open("Reports", "Live Glyph Info", "GlyphInfoLive")
    check_clean(dialog)
    assert dialog.glyph_label.text == "A  U+0041", (
        "expected: dialog.glyph_label.text == 'A U+0041'"
    )
    assert (
        dialog.context.text == "Font: Sample Sans Regular · Glyph: A · Layer: Bold"
    ), dialog.context.text
    assert dialog.table.texts() == [
        ["Regular", "600", "50", "150", "50, 0, 400, 400", "1", "4", "–", "0"],
        ["Bold", "620", "50", "170", "50, 0, 400, 400", "2", "8", "–", "2"],
    ], dialog.table.texts()
    assert dialog.table.item(0, 5).foreground is not None, (
        "differing contour counts glow"
    )
    assert dialog.table.item(0, 7).foreground is None, "equal component lists do not"
    assert dialog.status.text == "Updated 12:34:56" and dialog.shown_name == "A", (
        "expected: dialog.status.text == 'Updated 12:34:56' and dialog.shown_name == 'A'"
    )
    assert dialog.timer.active and dialog.timer.interval == 500, (
        "polling starts at once"
    )


def test_live_when_timer_ticks_then_selection_change_is_followed(env):
    env.select("A")
    dialog = env.open("Reports", "Live Glyph Info", "GlyphInfoLive")
    env.select("space")
    dialog.timer.timeout.emit()
    check_clean(dialog)
    assert dialog.glyph_label.text == "space  U+0020", (
        "expected: dialog.glyph_label.text == 'space U+0020'"
    )
    assert dialog.table.texts()[0][1:5] == ["250", "–", "–", "empty"], (
        "an empty layer shows dashes and 'empty'"
    )
    dialog.pause.setChecked(True)
    assert not dialog.timer.active, "Pause stops polling"
    dialog.pause.setChecked(False)
    assert dialog.timer.active, "unchecking Pause resumes polling"
    env.package = None
    dialog.timer.timeout.emit()
    assert dialog.status.text == "" and dialog.table.rowCount == 0
    assert dialog.subtitle.text == "Open a font and select a glyph."


def test_live_when_nothing_selected_then_current_glyph_or_prompt_is_used(env):
    dialog = env.open("Reports", "Live Glyph Info", "GlyphInfoLive")
    assert dialog.subtitle.text == "Select a glyph in the Font window.", (
        dialog.subtitle.text
    )
    assert dialog.glyph_label.text == "–" and dialog.table.rowCount == 0, (
        "expected: dialog.glyph_label.text == '–' and dialog.table.rowCount == 0"
    )
    env.current_glyph = NS(name="acute")
    dialog.refresh()
    assert dialog.glyph_label.text == "acute  U+00B4", (
        "the current glyph is the fallback"
    )
    assert dialog.table.texts() == [
        ["Regular", "300", "10", "190", "10, 600, 100, 100", "1", "4", "–", "0"],
        ["Bold", "300", "–", "–", "empty", "0", "0", "–", "0"],
    ], dialog.table.texts()


def test_live_when_font_window_unreadable_then_current_glyph_is_used(env):
    def broken(index):
        raise RuntimeError("no Font window")

    env.FL.fl.Selected = broken
    env.current_glyph = NS(name="A")
    dialog = env.open("Reports", "Live Glyph Info", "GlyphInfoLive")
    assert dialog.glyph_label.text == "A  U+0041", dialog.glyph_label.text


def test_live_when_no_font_then_open_font_prompt(no_font):
    dialog = no_font.open("Reports", "Live Glyph Info", "GlyphInfoLive")
    assert dialog.subtitle.text == "Open a font and select a glyph.", (
        "expected: dialog.subtitle.text == 'Open a font and select a glyph.'"
    )
    assert dialog.package_id is None, "expected: dialog.package_id is None"


def test_live_when_refresh_fails_then_rows_are_cleared_and_timer_stops_on_close(env):
    env.select("A")
    dialog = env.open("Reports", "Live Glyph Info", "GlyphInfoLive")

    def broken(name):
        raise RuntimeError("native read failed")

    env.package.findName = broken
    with pytest.raises(RuntimeError, match="native read failed"):
        dialog.refresh()
    assert (
        dialog.rows == []
        and dialog.glyph_label.text == "–"
        and dialog.package_id is None
    ), (
        "expected: dialog.rows == [] and dialog.glyph_label.text == '–' and (dialog.pa..."
    )
    dialog.timer.timeout.emit()
    assert "native read failed" in dialog.slot_error, "a tick contains the failure"
    dialog.close_button.clicked.emit()
    assert not dialog.timer.active, "Close must stop the poll timer"


def test_live_core_when_layer_is_empty_or_missing_then_rows_follow(env):
    module = env.load("Reports", "Live Glyph Info")
    assert module.glyph_info(env.package, "missing") == [], (
        "expected: module.glyph_info(env.package, 'missing') == []"
    )
    del env.package.glyphs["A"].layers["Regular"]
    assert [m for m, _ in module.glyph_info(env.package, "A")] == ["Bold"], (
        "expected: [m for m, _ in module.glyph_info(env.package, 'A')] == ['Bold']"
    )
    info = module.layer_info(Layer(300))
    assert info[:4] == ["300", "–", "–", "empty"], info


def test_live_when_closed_then_registry_and_slots_are_released(env):
    module = env.load("Reports", "Live Glyph Info")
    dialog = module.main()
    assert sys._fontlab_samples[module.KEY] is dialog, "main registers the report"
    dialog.close_button.clicked.emit()
    assert sys._fontlab_samples == {} and dialog.closed, "Close releases the tool"
    assert dialog._connections == [], "Close disconnects every owned slot"


def test_live_when_run_as_script_then_main_opens_the_dialog(env):
    namespace = runpy.run_path(
        str(ROOT / "Scripts/Reports" / "Live Glyph Info.py"), run_name="__main__"
    )
    assert namespace["KEY"] in sys._fontlab_samples, (
        "running as a script opens the report"
    )


def test_font_audit_when_launched_then_one_owner_releases_all_reports(
    offscreen_panel, monkeypatch
):
    from fontlabapp import fontui

    monkeypatch.setattr(fontui, "current_font", lambda: None)
    monkeypatch.setitem(
        sys.modules,
        "fly.gp.glyphsapp.glyph_info",
        NS(glyph_categories=lambda *_: (None, None)),
    )
    shell = offscreen_panel("Reports/Font Audit.py")
    assert shell.widget.isVisible()
    assert {"Overview", "Coverage", "Empty"} <= {
        shell.tabs.tabText(i) for i in range(shell.tabs.count())
    }
    assert shell.connections and shell.children
    shell.close_button.click()
    assert shell.closed and not shell.connections and not shell.children


@pytest.fixture
def audit(offscreen_panel):
    """Use the App's actual tab widgets with the same ten-glyph report font."""
    import fontlab
    from fontlabapp.studios.font_audit import session, tabs

    state = NS(package=make_report_package(), selected=[], statuses=[], copied=[])
    fontlab.CurrentFont = lambda: NS(glyphs=list(state.package.glyphs.values()))
    fontlab.FontMetrics = lambda package, master: METRICS[master]

    def select(names, *, package_id, add=False):
        assert package_id == state.package.id
        state.selected = list(dict.fromkeys((state.selected if add else []) + names))
        return state.selected

    shell = NS(embed=lambda table: table.widget, set_status=state.statuses.append)
    state.studio = session.Studio(
        shell,
        package=lambda: state.package,
        select=select,
        selection=lambda: state.selected,
    )

    tabs_opened = []

    def open_tab(name):
        options = {"clipboard": state.copied.append} if name == "Glyph table" else {}
        tab = tabs.TAB_CLASSES[name](state.studio, **options)
        tabs_opened.append(tab)
        state.studio.reload()
        return tab

    state.open = open_tab
    yield state
    for tab in tabs_opened:
        tab.widget.close()


def _index(table, row, column=0):
    """Use a source row even if Qt sorted the view."""
    return table.proxy.mapFromSource(table.model.index(row, column))


def test_empty_when_filter_changes_then_master_rows_and_selection_follow(audit):
    tab = audit.open("Empty")
    assert tab.skip.isChecked()
    assert list(tab.view.columns) == ["Glyph", "Regular", "Bold"]
    assert tab.view.rows == [
        ("period", None, ("empty", "empty")),
        ("acute", None, ("✓", "empty")),
    ]
    assert tab.subtitle.text() == (
        "2 glyphs without contours on at least one of 2 masters; "
        "1 only on some (likely mistakes)."
    )
    assert tab.select_button.isEnabled() and tab.package_id == 11
    tab.select_button.click()
    assert audit.selected == ["period", "acute"]
    assert audit.statuses[-1] == "Selected 2 glyphs"
    assert tab.view.select("acute")
    tab.select_button.click()
    assert audit.selected == ["acute"]
    assert audit.statuses[-1] == "Selected 1 glyph"
    tab.view.view.doubleClicked.emit(_index(tab.view, 0))
    assert audit.selected == ["period"]
    assert tab.select_rows([9]) is None
    assert audit.selected == ["period"]
    tab.skip.setChecked(False)
    assert [name for name, _ in tab.rows] == [
        ".notdef",
        "space",
        "period",
        "acute",
        "zero.zero",
    ]
    assert tab.subtitle.text().startswith("5 glyphs without contours")


def test_empty_when_layer_missing_then_master_counts_as_empty(audit, monkeypatch):
    import fontlab

    del audit.package.glyphs["acute"].layers["Regular"]
    ghost = NS(name="ghost", unicodes=[], mark=0)
    glyphs = [*audit.package.glyphs.values(), ghost]
    monkeypatch.setattr(fontlab, "CurrentFont", lambda: NS(glyphs=glyphs))
    tab = audit.open("Empty")
    assert tab.rows == [
        ("period", ["Regular", "Bold"]),
        ("acute", ["Regular", "Bold"]),
    ]


def test_empty_when_scanning_then_ignore_intentional_spaces(audit):
    from fontlabapp.studios.font_audit import model

    assert model.is_whitespace("x", [0x200B])
    assert model.is_whitespace("x", [0x20])
    assert model.is_whitespace("hairspace", [])
    assert model.is_whitespace("CR", []) and model.is_whitespace(".notdef", [])
    assert not model.is_whitespace("period", [0x2E])
    audit.package = ReportPackage(
        [
            Glyph(
                "A",
                [65],
                {"Regular": Layer(100, [Shape([square()])]), "Bold": Layer(100)},
            ),
            Glyph("space", [32], {"Regular": Layer(250), "Bold": Layer(250)}),
        ]
    )
    cat = audit.studio.reload()
    assert model.scan_empty(cat, True) == [("A", ["Bold"])]
    assert model.scan_empty(cat, False) == [
        ("A", ["Bold"]),
        ("space", ["Regular", "Bold"]),
    ]


def test_labels_when_opened_then_marks_and_suffixes_are_counted(audit):
    from fontlabapp.studios.font_audit import model

    tab = audit.open("Overview")
    assert model.font_labels(audit.studio.catalogue)[0] == (".notdef", 0)
    assert tab.marks_table.rows == [
        ("Unmarked", None, (7,)),
        ("Green (hue 99°)", None, (1,)),
        ("Grey 100", None, (1,)),
        ("Red (hue 4°)", None, (1,)),
    ]
    for row in range(4):
        assert tab.marks_table.model.item(row, 0).icon().isNull() == (row == 0)
    assert tab.suffix_table.rows == [
        ("(no suffix)", None, (8,)),
        (".ss01", None, (1,)),
        (".zero", None, (1,)),
    ]
    assert tab.label_title.text() == (
        "10 glyphs: 3 marked in 3 colours, 2 with a suffix in 2 sets. "
        "Click a row to select those glyphs."
    )
    audit.package = ReportPackage([])
    tab.rescan()
    assert tab.label_title.text() == "Open a font first."
    assert not tab.marks_table.model.rowCount()


def test_labels_when_row_clicked_then_group_is_selected_with_optional_add(audit):
    tab = audit.open("Overview")
    assert tab.marks_table.select("Green (hue 99°)")
    assert audit.selected == ["A"] and tab.marks[1][0] == 100
    assert audit.statuses[-1] == "Selected 1 glyph"
    audit.selected = ["x"]
    tab.add.setChecked(True)
    assert tab.suffix_table.select(".ss01")
    assert audit.selected == ["x", "A.ss01"]
    assert audit.statuses[-1] == "Selected 2 glyphs"
    assert tab.select_group(tab.suffixes, 99) is None
    assert audit.selected == ["x", "A.ss01"]


def test_labels_when_marks_and_names_given_then_colours_and_labels_resolve(audit):
    from fontlabapp.studios.font_audit import model

    assert model.mark_rgb(0) is None and model.mark_label(0) == "Unmarked"
    assert model.mark_rgb(5) == ("hsl", 4, 200, 150)
    assert model.mark_rgb(1100) == ("rgb", 125, 125, 125)
    assert model.mark_label(1100) == "Grey 100"
    assert model.mark_label(341) == "Red (hue 340°)"
    assert model.mark_label(500) == "Mark 500"
    assert model.mark_label(1300) == "Mark 1300"
    assert model.mark_label(46) == "Yellow (hue 45°)"
    assert model.suffix_of("a.ss01.sc") == ".ss01.sc"
    assert model.suffix_of(".notdef") == ""
    marks, suffixes = model.statistics([("a", 1), ("b", 1), ("c.alt", 0)])
    assert marks == [(1, ["a", "b"]), (0, ["c.alt"])]
    assert suffixes == [("", ["a", "b"]), (".alt", ["c.alt"])]
    assert model.statistics([("a.sc", 89), ("b.sc", 89), (".notdef", 0)])[1] == [
        (".sc", ["a.sc", "b.sc"]),
        ("", [".notdef"]),
    ]


def test_coverage_when_opened_then_blocks_touched_by_the_font_are_listed(audit):
    tab = audit.open("Coverage")
    assert tab.view.rows == [
        ("Basic Latin", None, ("0000–007F", "3%", "4 / 128")),
        ("Latin-1 Supplement", None, ("0080–00FF", "2%", "2 / 128")),
        ("General Punctuation", None, ("2000–206F", "1%", "1 / 111")),
        ("Currency Symbols", None, ("20A0–20CF", "3%", "1 / 33")),
    ]
    assert tab.view.view.indexWidget(_index(tab.view, 0, 2)).format() == "3%"
    assert audit.statuses[-1].endswith("4 blocks listed · 1 code points outside planes 0–1")
    assert tab.subtitle.text().startswith("9 code points in 4 blocks; 0 complete.")
    tab.show_all.setChecked(True)
    assert tab.view.model.rowCount() == 338
    assert "338 blocks listed" in audit.statuses[-1]


def test_coverage_when_no_assigned_characters_then_bar_shows_a_dash(audit, monkeypatch):
    from fontlabapp.studios.font_audit import model

    monkeypatch.setattr(model, "assigned", lambda start, end: 0)
    tab = audit.open("Coverage")
    assert tab.view.view.indexWidget(_index(tab.view, 0, 2)).format() == "–"
    assert tab.view.rows[0][2][-1] == "4 / 0"


def test_coverage_when_block_complete_then_it_is_counted_complete(audit):
    audit.package = ReportPackage(
        [
            Glyph(f"vs{i}", [code], {"Regular": Layer(0), "Bold": Layer(0)})
            for i, code in enumerate(range(0xFE00, 0xFE10))
        ]
    )
    tab = audit.open("Coverage")
    assert tab.view.rows == [
        ("Variation Selectors", None, ("FE00–FE0F", "100%", "16 / 16"))
    ]
    assert "; 1 complete." in tab.subtitle.text()
    assert tab.view.view.indexWidget(_index(tab.view, 0, 2)).format() == "100%"
    assert audit.statuses[-1].endswith("1 blocks listed")
    audit.package = ReportPackage([Glyph("a.alt", [], {"Regular": Layer(0)})])
    tab.rescan()
    assert tab.subtitle.text() == "Open a font with encoded glyphs first."
    assert not tab.view.model.rowCount() and audit.statuses[-1].endswith(
        "0 blocks listed"
    )


def test_coverage_when_block_double_clicked_then_its_glyphs_are_selected(audit):
    tab = audit.open("Coverage")
    tab.view.view.doubleClicked.emit(_index(tab.view, 0))
    assert sorted(audit.selected) == ["A", "period", "space", "x"]
    assert audit.statuses[-1] == "Basic Latin: selected 4 glyphs"
    tab.view.view.doubleClicked.emit(_index(tab.view, 3))
    assert audit.selected == ["Euro"]
    assert audit.statuses[-1] == "Currency Symbols: selected 1 glyph"
    assert tab.select_block(50) is None
    assert audit.selected == ["Euro"]


def test_coverage_when_codes_given_then_first_glyph_wins_and_outliers_split(audit):
    from fontlabapp.studios.font_audit import model

    audit.package = ReportPackage(
        [
            Glyph("A", [65], {}),
            Glyph("dup", [65], {}),
            Glyph("smile", [0x1F600], {}),
        ]
    )
    assert model.font_codes(audit.studio.reload()) == {65: "A", 0x1F600: "smile"}
    rows, outside = model.coverage([65, 0x20000])
    assert rows == [(0, 0x7F, "Basic Latin", 1, 128)] and outside == [0x20000]
    rows, outside = model.coverage([65, 0x1F600, 0x20000])
    assert sum(r[3] for r in rows) == 2 and outside == [0x20000]
    assert model.assigned(0x41, 0x5A) == 26


@pytest.mark.parametrize("name", ["Empty", "Overview", "Coverage"])
@pytest.mark.parametrize("failure", ["closed", "scan", "display"])
def test_audit_when_report_invalidated_then_all_selection_refused(
    audit, name, failure, monkeypatch
):
    tab = audit.open(name)
    assert tab.package_id == 11
    if name == "Overview":
        table = tab.marks_table

        def select():
            return tab.select_group(tab.marks, 0)
    else:
        table = tab.view
        select = tab.select_rows if name == "Empty" else tab.select_block

    audit.package.id = 12
    with pytest.raises(ValueError, match="original font"):
        select()
    if name == "Overview":
        tab.marks_table.select("Green (hue 99°)")
    else:
        tab.select_button.click()
    assert "original font" in audit.statuses[-1]

    def failed_read():
        raise RuntimeError("native read failed")

    display = table.set_rows

    def failed_display(rows):
        display(rows[:1])
        if rows:
            assert table.model.rowCount() == 1
            raise RuntimeError("partial table")

    with monkeypatch.context() as patch:
        if failure == "closed":
            audit.package = None
        elif failure == "scan":
            import fontlab

            patch.setattr(fontlab, "CurrentFont", failed_read)
        else:
            patch.setattr(table, "set_rows", failed_display)
        tab.rescan()
    if failure == "closed":
        assert tab.subtitle.text() == "Open a font first."
    elif failure == "scan":
        assert "native read failed" in audit.statuses[-1]
    else:
        assert "partial table" in tab.subtitle.text()

    assert tab.package_id is None and not table.rows and not table.model.rowCount()
    if name == "Overview":
        assert not tab.marks and not tab.suffixes
        assert not tab.suffix_table.model.rowCount()
    else:
        assert not tab.rows and not tab.select_button.isEnabled()
        if name == "Coverage":
            assert not tab.codes and not tab.outside
    with pytest.raises(ValueError, match="Refresh"):
        select()
    assert not audit.selected
    audit.package = make_report_package()
    audit.package.id = 12
    tab.rescan()
    assert tab.package_id == 12 and table.model.rowCount()


def test_overview_when_master_changes_then_refresh_counts_and_metrics(audit):
    tab = audit.open("Overview")
    assert tab.cards == {
        "Glyphs": 10,
        "Encoded glyphs": 8,
        "Code points": 9,
        "Masters": 2,
        "Composites": 2,
        "Empty on Bold": 5,
        "Marked": 3,
        "With notes": 1,
    }
    assert tab.metrics.rows == [
        ("Regular", None, ("750", "700", "500", "-200", 0)),
        ("Bold", None, ("760", "710", "510", "-210", 1)),
    ]
    audit.package.master = "Regular"
    tab.rescan()
    assert tab.cards["Empty on Regular"] == 4 and "Empty on Bold" not in tab.cards

    audit.package = None
    tab.rescan()
    assert not tab.cards and not tab.metrics.rows


def test_csv_when_exported_then_order_values_and_encoding_preserved(audit, tmp_path):
    import csv

    tab = audit.open("Glyph table")
    assert tab.rows[6] == ["Aacute", "00C1", 600, 600, 2, "A acute"]
    assert tab.rows[8][1] == "20AC 20000"
    assert tab.rows[4][2:4] == [600, 620]
    tab.copy_button.click()
    assert audit.copied[0].startswith(
        "glyph,unicode,width Regular,width Bold,contours,components\n"
    )
    assert audit.copied[0].count("\n") == 11
    target = tmp_path / "glyphs.csv"
    tab.path.setText(str(target))
    assert tab.export_button.isEnabled()
    tab.export_button.click()
    data = target.read_bytes()
    assert data == audit.copied[0].encode("utf-8-sig") and b"\r" not in data
    assert tab.last_result == {"path": str(target), "rows": 10, "bytes": len(data)}
    tab.path.setText("  ")
    assert not tab.export_button.isEnabled()
    audit.package = ReportPackage(
        [
            Glyph(
                'A,"é',
                [0x10400],
                {"Bold": Layer(500, [Shape([square()], base="acute")])},
            )
        ]
    )
    audit.studio.reload()
    tab.export(str(target))
    with target.open(encoding="utf-8-sig", newline="") as handle:
        saved = list(csv.reader(handle))
    assert saved[1] == ['A,"é', "10400", "", "500.0", "1", "acute"]


@pytest.mark.parametrize("failure", ["closed", "scan", "display"])
def test_csv_when_report_invalidated_then_selection_and_export_refused(
    audit, failure, monkeypatch
):
    tab = audit.open("Glyph table")
    assert tab.package_id == 11
    audit.package.id = 12
    with pytest.raises(ValueError, match="original font"):
        tab.copy()

    def fail(*args):
        raise RuntimeError("native read failed")

    if failure == "closed":
        audit.package = None
    if failure == "scan":
        monkeypatch.setattr(audit.studio, "read", fail)
    if failure == "display":
        display = tab.view.set_rows

        def fail_partial(rows):
            display(rows[:1])
            if rows:
                raise RuntimeError("partial table")

        monkeypatch.setattr(tab.view, "set_rows", fail_partial)
    tab.rescan()
    assert tab.package_id is None
    assert not tab.rows and not tab.view.rows and tab.view.model.rowCount() == 0
    assert (
        not tab.header
        and not tab.copy_button.isEnabled()
        and not tab.export_button.isEnabled()
    )
    with pytest.raises(ValueError, match="Refresh"):
        tab.copy()
    assert not audit.selected and not audit.copied


def test_table_when_component_data_or_glyph_missing_then_ignored(audit):
    from fontlabapp.studios import _records
    from fontlabapp.studios.font_audit import model

    assert _records.component_names(
        Layer(100, [Shape([square()]), Shape(base="A")])
    ) == ["A"]
    assert model.table(audit.studio.reload(), ["unknown", "A"])[1][0][0] == "A"


@pytest.mark.parametrize("failure", ["scan", "display"])
def test_open_contours_when_report_fails_then_clear_partial_table(
    audit, monkeypatch, failure
):
    from fontlabapp.core import scripting
    from fontlabapp.fontui.open_contours import OpenContoursTab, routes

    monkeypatch.setattr(scripting, "current_package", lambda: audit.package)
    shell = NS(
        widget=None,
        set_actions=lambda *a, **k: None,
        set_status=lambda text, tab=None: audit.statuses.append(text),
    )
    tab = OpenContoursTab(shell, *routes()[0])
    try:
        tab.refresh()
        assert (
            tab.report and tab.table.rowCount() == 1 and tab.select_button.isEnabled()
        )

        def fail(*args):
            raise RuntimeError("broken table")

        if failure == "scan":
            monkeypatch.setattr(tab, "_capture", fail)
        else:
            monkeypatch.setattr(tab.table, "setItem", fail)
        tab.refresh()
        assert tab.report is None and not tab.select_button.isEnabled()
        assert tab.table.rowCount() == 0 and not tab.output.toPlainText()
        tab.select()
        assert "Refresh" in audit.statuses[-1]
    finally:
        tab.close()


def test_open_contours_when_layers_change_then_gaps_counts_and_missing_layers(audit):
    import fontlab
    from fontlabapp.contours.open_contours import model

    def scan():
        return model.scan(fontlab.CurrentFont(), audit.package)

    assert scan() == (("A", "Bold", 1, 4, 100.0),)
    audit.package.glyphs["x"].layers["Bold"] = Layer(
        500, [Shape([Contour([Node(5, 5)], closed=False)])]
    )
    assert ("x", "Bold", 0, 1, 0.0) in scan()
    assert (
        model.summary(model.OpenContoursReport(11, 2, scan()))
        == "2 open contours in 2 glyphs across 2 masters."
    )
    del audit.package.glyphs["A"].layers["Bold"]
    audit.package.glyphs["x"].layers["Bold"].getContours()[0].closed = True
    assert scan() == ()
    assert (
        model.summary(model.OpenContoursReport(11, 2, scan()))
        == "No open contours on any of 2 masters."
    )


def test_nodes_when_tolerance_changes_then_rescan_current_selection(audit, monkeypatch):
    from fontlabapp.studios.vertical_metrics import diagram

    monkeypatch.setattr(diagram, "current_package", lambda: audit.package)
    monkeypatch.setattr(diagram, "names_font_window_selection", lambda: audit.selected)
    monkeypatch.setattr(diagram, "select_glyphs", audit.studio._select)
    tool = NS(
        package=audit.package,
        preview=None,
        views=[],
        app="Vertical Metrics",
        say=audit.statuses.append,
        shell=NS(
            connect=lambda signal, slot: signal.connect(slot),
            set_actions=lambda *a, **k: None,
        ),
    )
    assert diagram.near_misses(
        [(0, 0), (1, 3.5), (2, 10), (3, -4)], [("baseline", 0.0)], 4
    ) == [("baseline", 0.0, 1, 3.5), ("baseline", 0.0, 3, -4)]
    panel = diagram.DiagramPanel(tool)
    try:
        assert len(panel.names()) == 10
        panel.rescan(audit.package)
        assert panel.rows == [
            ("x", "Regular", "baseline", 0, 10, 3),
            ("x", "Regular", "x-height", 500, 20, 497),
            ("x", "Bold", "baseline", 0, 10, 3),
            ("x", "Bold", "x-height", 510, 50, 506),
        ]
        panel.select_hit(2, 0)
        assert audit.selected == ["x"]
        panel.tolerance.setValue(1)
        assert not panel.rows and not panel.select_button.isEnabled()
        panel.tolerance.setValue(3)
        assert len(panel.rows) == 3
        audit.package.glyphs["x"].layers["Bold"] = Layer(
            500, [Shape([Contour([Node(0, 2)])])]
        )
        audit.package.glyphs["x"].layers["Regular"] = Layer(500)
        panel.rescan()
        assert panel.status.text().endswith("1 near miss in 1 glyph")

        def broken(*args):
            raise RuntimeError("native read failed")

        with monkeypatch.context() as patch:
            patch.setattr(diagram, "scan", broken)
            with pytest.raises(RuntimeError, match="native read failed"):
                panel.rescan()
            assert (
                not panel.rows
                and panel.package_id is None
                and not panel.select_button.isEnabled()
            )
        display = panel.grid.set_rows

        def fail_partial(rows, **kwargs):
            display(rows, **kwargs)
            if rows:
                raise RuntimeError("partial diagram")

        panel.rescan(audit.package)
        with monkeypatch.context() as patch:
            patch.setattr(panel.grid, "set_rows", fail_partial)
            panel.tolerance.setValue(4)
            assert "partial diagram" in panel.subtitle.text()
            assert (
                not panel.rows
                and panel.package_id is None
                and not panel.select_button.isEnabled()
            )
            assert panel.grid.view.rowCount() == 0
        panel.rescan(audit.package)
        audit.package.id = 12
        with pytest.raises(ValueError, match="changed"):
            panel.select_rows()
        audit.package = None
        panel.rescan()
        assert not panel.rows and not panel.select_button.isEnabled()
        with pytest.raises(ValueError, match="Refresh"):
            panel.select_rows()
    finally:
        panel.widget.close()
