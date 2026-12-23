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
    Package,
    ReportEnv,
    ReportPackage,
    Shape,
    check_clean,
    make_package,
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


def replace_font(env):
    """Swap in a different current font, as if the user switched documents."""
    other = Package(["Regular"], {"Regular": make_package().kerning("Regular")}, {})
    other.id = 99
    env.package = other


def selected_names(env):
    """Names currently selected in the Font window."""
    return sorted(env.glyph_list[i].name for i in env.selected)


def fail_font(env):
    """Make every scan fail the way a broken native read would."""

    def broken():
        raise RuntimeError("native read failed")

    env.fontlab.CurrentFont = broken


# ---------------------------------------------------------------- Empty Glyphs
def test_empty_glyphs_when_opened_then_whitespace_is_hidden_and_partial_rows_found(env):
    dialog = env.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    check_clean(dialog)
    assert dialog.table.texts() == [
        ["period", "empty", "empty"],
        ["acute", "✓", "empty"],
    ], "composites with contours and space-like glyphs are not reported"
    assert dialog.subtitle.text == (
        "2 glyphs without outlines on at least one of 2 masters; 1 only on some (likely mistakes)."
    ), dialog.subtitle.text
    assert dialog.table.headers == ["Glyph", "Regular", "Bold"], dialog.table.headers
    assert dialog.status.text == "Double-click a row to select it.", (
        "expected: dialog.status.text == 'Double-click a row to select it.'"
    )
    assert dialog.select_button.enabled and dialog.package_id == 11, (
        "expected: dialog.select_button.enabled and dialog.package_id == 11"
    )


def test_empty_glyphs_when_whitespace_shown_then_space_like_glyphs_are_listed(env):
    dialog = env.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    dialog.skip_whitespace.setChecked(False)
    check_clean(dialog)
    assert [row[0] for row in dialog.table.texts()] == [
        ".notdef",
        "space",
        "period",
        "acute",
        "zero.zero",
    ], dialog.table.texts()
    assert dialog.subtitle.text.startswith("5 glyphs without outlines"), (
        "expected: dialog.subtitle.text.startswith('5 glyphs without outlines')"
    )


def test_empty_glyphs_when_select_clicked_then_all_listed_glyphs_are_selected(env):
    dialog = env.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    dialog.select_button.clicked.emit()
    check_clean(dialog)
    assert selected_names(env) == ["acute", "period"], selected_names(env)
    assert dialog.status.text == "Selected 2 glyphs", (
        "expected: dialog.status.text == 'Selected 2 glyphs'"
    )
    assert dialog.last_result == {"selected": ["period", "acute"]}, (
        "expected: dialog.last_result == {'selected': ['period', 'acute']}"
    )


def test_empty_glyphs_when_rows_chosen_then_only_those_are_selected(env):
    dialog = env.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    dialog.table.selected_rows = [1]
    dialog.select_button.clicked.emit()
    assert selected_names(env) == ["acute"], "the chosen table row wins over all rows"
    assert dialog.status.text == "Selected 1 glyph", (
        "expected: dialog.status.text == 'Selected 1 glyph'"
    )
    dialog.table.cellDoubleClicked.emit(0, 0)
    assert selected_names(env) == ["period"], "a double click selects its own row"
    dialog.table.cellDoubleClicked.emit(9, 0)
    assert selected_names(env) == [], "an out-of-range row selects nothing"


def test_empty_glyphs_when_layer_missing_then_master_counts_as_empty(env):
    del env.package.glyphs["acute"].layers["Regular"]
    ghost = NS(name="ghost", unicodes=[])
    env.fontlab.CurrentFont = lambda: NS(glyphs=[*env.package.glyphs.values(), ghost])
    dialog = env.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    assert dialog.table.texts()[1] == ["acute", "empty", "empty"], dialog.table.texts()
    assert "ghost" not in [row[0] for row in dialog.table.texts()], (
        "a glyph the package does not know is skipped"
    )


def test_empty_glyphs_when_font_replaced_then_selection_is_refused(env):
    dialog = env.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    replace_font(env)
    dialog.select_button.clicked.emit()
    assert "no longer current" in dialog.slot_error, dialog.slot_error
    assert selected_names(env) == [] and dialog.status.text.startswith("Error:"), (
        "expected: selected_names(env) == [] and dialog.status.text.startswith('Error:')"
    )


def test_empty_glyphs_when_no_font_then_open_font_first(no_font):
    dialog = no_font.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    assert (
        dialog.status.text == "No font open."
        and dialog.subtitle.text == "Open a font first."
    ), (
        "expected: dialog.status.text == 'No font open.' and dialog.subtitle.text == '..."
    )
    assert not dialog.select_button.enabled and dialog.package_id is None, (
        "expected: not dialog.select_button.enabled and dialog.package_id is None"
    )
    with pytest.raises(ValueError, match="Refresh the report"):
        dialog.select_rows()


def test_empty_glyphs_when_scan_fails_then_partial_results_are_cleared(env):
    dialog = env.open("Reports", "Empty Glyphs", "EmptyGlyphs")
    fail_font(env)
    with pytest.raises(RuntimeError, match="native read failed"):
        dialog.rescan()
    assert dialog.rows == [] and dialog.package_id is None, "no stale rows may survive"
    assert dialog.table.rowCount == 0 and not dialog.select_button.enabled, (
        "expected: dialog.table.rowCount == 0 and (not dialog.select_button.enabled)"
    )
    dialog.rescan_button.clicked.emit()
    assert "native read failed" in dialog.slot_error, (
        "the click path contains the error"
    )


def test_empty_glyphs_core_when_names_and_codes_given_then_whitespace_is_recognised(
    env,
):
    module = env.load("Reports", "Empty Glyphs")
    assert module.is_whitespace("x", [0x200B]), "zero width space is a format character"
    assert module.is_whitespace("x", [0x20]), "U+0020 is a space separator"
    assert module.is_whitespace("hairspace", []), "names ending in space count"
    assert module.is_whitespace("CR", []) and module.is_whitespace(".notdef", []), (
        "expected: module.is_whitespace('CR', []) and module.is_whitespace('.notdef', [])"
    )
    assert not module.is_whitespace("period", [0x2E]), "a full stop is not whitespace"
    assert module.is_empty(Layer(100)) and not module.is_empty(
        Layer(100, [Shape([square()])])
    ), (
        "expected: module.is_empty(Layer(100)) and (not module.is_empty(Layer(100, [Sh..."
    )


# ---------------------------------------------------------------- Label Statistics
def test_labels_when_opened_then_marks_and_suffixes_are_counted(env):
    dialog = env.open("Reports", "Label Statistics", "LabelStatistics")
    check_clean(dialog)
    assert dialog.mark_table.texts() == [
        ["Unmarked", "7"],
        ["Green (hue 99°)", "1"],
        ["Grey 100", "1"],
        ["Red (hue 4°)", "1"],
    ], dialog.mark_table.texts()
    assert dialog.suffix_table.texts() == [
        ["(no suffix)", "8"],
        [".ss01", "1"],
        [".zero", "1"],
    ], dialog.suffix_table.texts()
    assert dialog.subtitle.text == (
        "10 glyphs: 3 marked in 3 colours, 2 with a suffix in 2 sets. "
        "Click a row to select those glyphs."
    ), dialog.subtitle.text


def test_labels_when_row_clicked_then_group_is_selected_with_optional_add(env):
    dialog = env.open("Reports", "Label Statistics", "LabelStatistics")
    dialog.mark_table.cellClicked.emit(1, 0)
    check_clean(dialog)
    assert selected_names(env) == ["A"], "the green group holds glyph A"
    assert (
        dialog.status.text == "Selected 1 glyph" and dialog.last_result["group"] == 100
    ), (
        "expected: dialog.status.text == 'Selected 1 glyph' and dialog.last_result['gr..."
    )
    env.select("x")
    dialog.add.setChecked(True)
    dialog.suffix_table.cellClicked.emit(1, 0)
    assert selected_names(env) == ["A.ss01", "x"], "Add keeps the current selection"
    assert dialog.status.text == "Selected 2 glyphs", (
        "expected: dialog.status.text == 'Selected 2 glyphs'"
    )
    dialog.suffix_table.cellClicked.emit(99, 0)
    assert selected_names(env) == ["A.ss01", "x"], "an out-of-range row changes nothing"


def test_labels_when_font_replaced_then_group_selection_is_refused(env):
    dialog = env.open("Reports", "Label Statistics", "LabelStatistics")
    replace_font(env)
    dialog.mark_table.cellClicked.emit(1, 0)
    assert "stale font" in dialog.slot_error, dialog.slot_error
    assert selected_names(env) == [], "expected: selected_names(env) == []"


def test_labels_when_no_font_then_open_font_first(no_font):
    dialog = no_font.open("Reports", "Label Statistics", "LabelStatistics")
    assert dialog.subtitle.text == "Open a font first." and dialog.package_id is None, (
        "expected: dialog.subtitle.text == 'Open a font first.' and dialog.package_id ..."
    )
    with pytest.raises(ValueError, match="Refresh the report"):
        dialog.select_group([], 0)


def test_labels_when_font_has_no_glyphs_then_subtitle_asks_for_a_font(env):
    env.fontlab.CurrentFont = lambda: NS(glyphs=[])
    dialog = env.open("Reports", "Label Statistics", "LabelStatistics")
    assert (
        dialog.subtitle.text == "Open a font first." and dialog.mark_table.rowCount == 0
    ), (
        "expected: dialog.subtitle.text == 'Open a font first.' and dialog.mark_table...."
    )


def test_labels_when_scan_fails_then_tables_are_cleared(env):
    dialog = env.open("Reports", "Label Statistics", "LabelStatistics")
    fail_font(env)
    with pytest.raises(RuntimeError, match="native read failed"):
        dialog.refresh()
    assert dialog.marks == [] and dialog.suffixes == [] and dialog.package_id is None, (
        "expected: dialog.marks == [] and dialog.suffixes == [] and (dialog.package_id..."
    )
    assert dialog.mark_table.rowCount == 0, "expected: dialog.mark_table.rowCount == 0"


def test_labels_core_when_marks_and_names_given_then_colours_and_labels_resolve(env):
    module = env.load("Reports", "Label Statistics")
    assert module.mark_color(0) is None and module.mark_label(0) == "Unmarked", (
        "expected: module.mark_color(0) is None and module.mark_label(0) == 'Unmarked'"
    )
    assert module.mark_color(5).hsl == (4, 200, 150), "marks are hue plus one"
    assert module.mark_color(1100).args == (125, 125, 125), "grey marks sit above 1000"
    assert module.mark_label(1100) == "Grey 100", (
        "expected: module.mark_label(1100) == 'Grey 100'"
    )
    assert module.mark_label(341) == "Red (hue 340°)", "late hues wrap to red"
    assert module.mark_label(500) == "Mark 500", (
        "marks between hues and greys are undefined, not negative greys"
    )
    assert module.mark_label(1300) == "Mark 1300", (
        "marks above the grey range are undefined"
    )
    assert module.mark_label(46) == "Yellow (hue 45°)", (
        "expected: module.mark_label(46) == 'Yellow (hue 45°)'"
    )
    assert (
        module.suffix_of("a.ss01.sc") == ".ss01.sc"
        and module.suffix_of(".notdef") == ""
    ), (
        "expected: module.suffix_of('a.ss01.sc') == '.ss01.sc' and module.suffix_of('...."
    )
    marks, suffixes = module.statistics([("a", 1), ("b", 1), ("c.alt", 0)])
    assert marks == [(1, ["a", "b"]), (0, ["c.alt"])], marks
    assert suffixes == [("", ["a", "b"]), (".alt", ["c.alt"])], suffixes


def test_labels_core_when_swatch_drawn_then_painter_is_always_released(env):
    module = env.load("Reports", "Label Statistics")
    module.swatch(0)
    module.swatch(5)
    painters = env.qt.QtGui.QPainter.created
    assert len(painters) == 2 and all(p.ended for p in painters), (
        "painters must be ended"
    )
    assert module.font_labels()[0] == (".notdef", 0), (
        "expected: module.font_labels()[0] == ('.notdef', 0)"
    )
    env.fontlab.CurrentFont = lambda: None
    assert module.font_labels() == [], "no font means no labels"


# ---------------------------------------------------------------- Live Glyph Info
def test_live_when_no_font_then_help_covers_the_report(offscreen_panel):
    from fly.ap.ui import missing_help

    dialog = offscreen_panel("Reports/Live Glyph Info.py")
    assert missing_help(dialog) == []
    assert dialog.subtitle.text() == "Open a font and select a glyph."
    assert dialog.table.horizontalHeaderItem(0).toolTip() == "Master"
    assert (
        dialog.close_button.isDefault() and dialog.focusWidget() == dialog.close_button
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


# ---------------------------------------------------------------- Unicode Coverage
def test_coverage_when_opened_then_blocks_touched_by_the_font_are_listed(env):
    dialog = env.open("Reports", "Unicode Coverage", "Coverage")
    check_clean(dialog)
    assert dialog.table.texts() == [
        ["Basic Latin", "0000–007F", "", "4 / 128"],
        ["Latin-1 Supplement", "0080–00FF", "", "2 / 128"],
        ["General Punctuation", "2000–206F", "", "1 / 111"],
        ["Currency Symbols", "20A0–20CF", "", "1 / 33"],
    ], dialog.table.texts()
    assert dialog.table.cell_widgets[0, 2].last_call("setFormat") == ("3%",), (
        "4 of 128 code points is 3 percent"
    )
    assert dialog.status.text == "4 blocks listed · 1 code points outside planes 0–1", (
        "expected: dialog.status.text == '4 blocks listed · 1 code points outside plan..."
    )
    assert dialog.subtitle.text == (
        "9 code points in 4 blocks; 0 complete. Double-click a block to select its glyphs."
    ), dialog.subtitle.text


def test_coverage_when_untouched_blocks_shown_then_every_block_is_listed(env):
    module = env.load("Reports", "Unicode Coverage")
    dialog = module.Coverage()
    dialog.show_all.setChecked(True)
    check_clean(dialog)
    assert dialog.table.rowCount == len(module.BLOCKS), "one row per Unicode block"
    assert dialog.status.text.startswith(f"{len(module.BLOCKS)} blocks listed"), (
        "expected: dialog.status.text.startswith(f'{len(module.BLOCKS)} blocks listed')"
    )


def test_coverage_when_block_has_no_assigned_characters_then_bar_shows_a_dash(
    env, monkeypatch
):
    module = env.load("Reports", "Unicode Coverage")
    monkeypatch.setattr(module, "assigned", lambda start, end: 0)
    dialog = module.Coverage()
    assert dialog.table.cell_widgets[0, 2].last_call("setFormat") == ("–",), (
        "expected: dialog.table.cell_widgets[0, 2].last_call('setFormat') == ('–',)"
    )
    assert dialog.table.texts()[0][3] == "4 / 0", (
        "expected: dialog.table.texts()[0][3] == '4 / 0'"
    )


def test_coverage_when_block_complete_then_it_is_counted_complete(
    monkeypatch, real_app, app_sources
):
    codes = range(0xFE00, 0xFE10)
    glyphs = [
        Glyph(f"vs{i}", [code], {"Regular": Layer(0), "Bold": Layer(0)})
        for i, code in enumerate(codes)
    ]
    env = ReportEnv(monkeypatch, real_app, ReportPackage(glyphs))
    dialog = env.open("Reports", "Unicode Coverage", "Coverage")
    assert dialog.table.texts() == [
        ["Variation Selectors", "FE00–FE0F", "", "16 / 16"]
    ], (
        "expected: dialog.table.texts() == [['Variation Selectors', 'FE00–FE0F', '', '..."
    )
    assert "; 1 complete." in dialog.subtitle.text, dialog.subtitle.text
    assert dialog.table.cell_widgets[0, 2].last_call("setFormat") == ("100%",), (
        "expected: dialog.table.cell_widgets[0, 2].last_call('setFormat') == ('100%',)"
    )
    assert dialog.status.text == "1 blocks listed", (
        "expected: dialog.status.text == '1 blocks listed'"
    )


def test_coverage_when_block_double_clicked_then_its_glyphs_are_selected(env):
    dialog = env.open("Reports", "Unicode Coverage", "Coverage")
    dialog.table.cellDoubleClicked.emit(0, 0)
    check_clean(dialog)
    assert selected_names(env) == ["A", "period", "space", "x"], selected_names(env)
    assert dialog.status.text == "Basic Latin: selected 4 glyphs", dialog.status.text
    dialog.table.cellDoubleClicked.emit(3, 0)
    assert selected_names(env) == ["Euro"] and dialog.status.text == (
        "Currency Symbols: selected 1 glyph"
    ), (
        "expected: selected_names(env) == ['Euro'] and dialog.status.text == 'Currency..."
    )
    dialog.table.cellDoubleClicked.emit(50, 0)
    assert selected_names(env) == ["Euro"], "an out-of-range row changes nothing"


def test_coverage_when_font_replaced_then_selection_is_refused(env):
    dialog = env.open("Reports", "Unicode Coverage", "Coverage")
    replace_font(env)
    dialog.table.cellDoubleClicked.emit(0, 0)
    assert "stale font" in dialog.slot_error, dialog.slot_error
    assert selected_names(env) == [], "expected: selected_names(env) == []"


def test_coverage_when_no_font_then_open_font_first(no_font):
    dialog = no_font.open("Reports", "Unicode Coverage", "Coverage")
    assert dialog.subtitle.text == "Open a font first." and dialog.package_id is None, (
        "expected: dialog.subtitle.text == 'Open a font first.' and dialog.package_id ..."
    )
    with pytest.raises(ValueError, match="Refresh the report"):
        dialog.select_block(0)


def test_coverage_when_font_has_no_encoded_glyphs_then_subtitle_says_so(
    monkeypatch, real_app, app_sources
):
    glyphs = [Glyph("a.alt", [], {"Regular": Layer(0), "Bold": Layer(0)})]
    env = ReportEnv(monkeypatch, real_app, ReportPackage(glyphs))
    dialog = env.open("Reports", "Unicode Coverage", "Coverage")
    assert dialog.subtitle.text == "Open a font with encoded glyphs first.", (
        "expected: dialog.subtitle.text == 'Open a font with encoded glyphs first.'"
    )
    assert dialog.table.rowCount == 0 and dialog.status.text == "0 blocks listed", (
        "expected: dialog.table.rowCount == 0 and dialog.status.text == '0 blocks listed'"
    )


def test_coverage_when_scan_fails_then_results_are_cleared(env):
    dialog = env.open("Reports", "Unicode Coverage", "Coverage")
    fail_font(env)
    with pytest.raises(RuntimeError, match="native read failed"):
        dialog.refresh()
    assert dialog.rows == [] and dialog.codes == {} and dialog.package_id is None, (
        "expected: dialog.rows == [] and dialog.codes == {} and (dialog.package_id is ..."
    )


def test_coverage_core_when_codes_given_then_blocks_and_outliers_are_split(env):
    module = env.load("Reports", "Unicode Coverage")
    rows, outside = module.coverage([65, 0x20000])
    assert rows == [(0, 0x7F, "Basic Latin", 1, 128)], rows
    assert outside == [0x20000], "plane 2 is outside the listed blocks"
    assert module.assigned(0x41, 0x5A) == 26, "A to Z are all assigned"
    env.fontlab.CurrentFont = lambda: None
    assert module.font_codes() == {}, "no font means no code points"


# ---------------------------------------------------------------- shared lifecycle
REPORTS = [
    "Empty Glyphs",
    "Label Statistics",
    "Live Glyph Info",
    "Unicode Coverage",
]


@pytest.mark.parametrize("title", REPORTS)
def test_reports_when_closed_then_registry_and_slots_are_released(env, title):
    module = env.load("Reports", title)
    dialog = module.main()
    assert sys._fontlab_samples[module.KEY] is dialog, "main registers the report"
    dialog.close_button.clicked.emit()
    assert sys._fontlab_samples == {} and dialog.deleted, "Close releases and deletes"
    assert dialog._connections == [], "Close disconnects every owned slot"


@pytest.mark.parametrize("title", REPORTS)
def test_reports_when_run_as_script_then_main_opens_the_dialog(env, title):
    namespace = runpy.run_path(
        str(ROOT / "Scripts/Reports" / f"{title}.py"), run_name="__main__"
    )
    assert namespace["KEY"] in sys._fontlab_samples, (
        "running as a script opens the report"
    )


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
        widget=None, set_actions=lambda *a, **k: None, set_status=audit.statuses.append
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
