# this_file: tests/test_cov_a_names.py
# SPDX-License-Identifier: Apache-2.0
"""Coverage round A: the three Names panels on the real shared Names dialog."""

from __future__ import annotations

import runpy
from types import SimpleNamespace as NS
from typing import Any

import pytest
from _cov_a_support import ROOT, Host
from _cov_a_support import host as host_fixture  # noqa: F401
from _wp07_routes import behavior_path

NAMES = "Names/"
PACKAGE_ID = 11


def state_for(
    host: Host, glyphs: list[tuple[str, list[int]]], selection: list[str] | None = None
) -> NS:
    """Open an owned font and return the state the scripting doubles read."""
    host.package = NS(id=PACKAGE_ID, isNull=False, master="Regular")
    state = NS(
        glyphs=glyphs,
        selection=list(selection or []),
        selects=[],
        select_return=None,
        copied=[],
    )
    return state


def scripting(state: NS) -> dict[str, Any]:
    """Shared-helper doubles: font reads, selection reads and the Font window writer."""

    def select_glyphs(names: Any, *, package_id: int, add: bool = False) -> list[str]:
        state.selects.append((list(names), package_id, add))
        return list(names) if state.select_return is None else state.select_return

    return {
        "names_font_glyphs": lambda: [(n, list(c)) for n, c in state.glyphs],
        "names_selected_names": lambda: list(state.selection),
        "names_font_window_selection": lambda: list(state.selection),
        "select_glyphs": select_glyphs,
    }


def clipboard(tool: Any) -> list[str]:
    copied: list[str] = []
    tool.QtGui.QApplication = NS(clipboard=lambda: NS(setText=copied.append))
    return copied


def load(host: Host, script: str, state: NS | None = None) -> Any:
    return host.load(NAMES + script, scripting=scripting(state) if state else None)


# ---- Case Pairs ------------------------------------------------------------------

CASE_GLYPHS = [
    ("a", [97]),
    ("A", [65]),
    ("a.sc", []),
    ("A.sc", []),
    ("one", [49]),
    ("ae", [0xE6]),
    ("eszett", [0xDF]),
]


@pytest.mark.parametrize(
    ("char", "expected"),
    [("a", "A"), ("A", "a"), ("ß", ""), ("1", ""), ("İ", ""), ("é", "É")],
)
def test_swap_case_when_char_then_single_char_counterpart_or_empty(
    host, char, expected
):
    tool = load(host, "Case Pairs.py")
    assert tool.swap_case(char) == expected, f"{char!r} counterpart"


def test_counterpart_when_encoded_then_how_describes_mapping_or_reason(host):
    tool = load(host, "Case Pairs.py")
    codes_of, by_code = tool.index(CASE_GLYPHS)
    assert tool.counterpart("a", codes_of, by_code) == ("A", "a → A"), (
        "counterpart when encoded then how describes mapping or reason: expected tool.counterpart('a', codes_of, by_code) == ('A', 'a → A')"
    )
    assert tool.counterpart("ae", codes_of, by_code) == (
        None,
        "æ has no counterpart in the font",
    ), (
        "counterpart when encoded then how describes mapping or reason: unexpected result"
    )
    assert tool.counterpart("one", codes_of, by_code) == (None, "no case"), (
        "counterpart when encoded then how describes mapping or reason: expected tool.counterpart('one', codes_of, by_code) == (None, 'no case')"
    )
    assert tool.counterpart("eszett", codes_of, by_code) == (None, "no case"), (
        "counterpart when encoded then how describes mapping or reason: expected tool.counterpart('eszett', codes_of, by_code) == (None, 'no case')"
    )


def test_counterpart_when_unencoded_then_via_base_suffix_or_unencoded(host):
    tool = load(host, "Case Pairs.py")
    codes_of, by_code = tool.index(CASE_GLYPHS)
    assert tool.counterpart("a.sc", codes_of, by_code) == ("A.sc", "via a → A"), (
        "counterpart when unencoded then via base suffix or unencoded: expected tool.counterpart('a.sc', codes_of, by_code) == ('A.sc', 'via a → A')"
    )
    assert tool.counterpart("ghost", codes_of, by_code) == (None, "unencoded"), (
        "counterpart when unencoded then via base suffix or unencoded: expected tool.counterpart('ghost', codes_of, by_code) == (None, 'unencoded')"
    )
    assert tool.counterpart("one.sc", {"one": [49]}, {49: "one"}) == (
        None,
        "unencoded",
    ), "counterpart when unencoded then via base suffix or unencoded: unexpected result"


def test_index_when_two_glyphs_share_code_then_first_wins(host):
    tool = load(host, "Case Pairs.py")
    codes_of, by_code = tool.index([("a", [97]), ("a.alt", [97])])
    assert by_code[97] == "a" and codes_of["a.alt"] == [97], (
        "index when two glyphs share code then first wins: expected by_code[97] == 'a' and codes_of['a.alt'] == [97]"
    )


def test_case_pairs_dialog_when_selection_then_rows_and_select_counterparts(host):
    state = state_for(host, CASE_GLYPHS, ["a", "a.sc", "one", "ae"])
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    assert [dialog.table.row_texts(r) for r in range(4)] == [
        ["a", "A", "a → A"],
        ["a.sc", "A.sc", "via a → A"],
        ["one", "–", "no case"],
        ["ae", "–", "æ has no counterpart in the font"],
    ], (
        "case pairs dialog when selection then rows and select counterparts: unexpected result"
    )
    assert (
        dialog.subtitle.text
        == "2 of 4 selected glyphs have a case counterpart in this font."
    ), (
        "case pairs dialog when selection then rows and select counterparts: unexpected result"
    )
    assert (
        dialog.status.text == "2 counterparts" and dialog.select_button.isEnabled()
    ), (
        "case pairs dialog when selection then rows and select counterparts: unexpected result"
    )
    dialog.select_button.clicked.emit()
    assert state.selects == [(["A", "A.sc"], PACKAGE_ID, False)], (
        "case pairs dialog when selection then rows and select counterparts: expected state.selects == [(['A', 'A.sc'], PACKAGE_ID, False)]"
    )
    assert dialog.last_result == {"selected": ["A", "A.sc"]}, (
        "case pairs dialog when selection then rows and select counterparts: expected dialog.last_result == {'selected': ['A', 'A.sc']}"
    )
    assert dialog.status.text == "Selected 2 glyphs", (
        "case pairs dialog when selection then rows and select counterparts: expected dialog.status.text == 'Selected 2 glyphs'"
    )


def test_case_pairs_dialog_when_keep_checked_then_originals_added(host):
    state = state_for(host, CASE_GLYPHS, ["a", "one"])
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    dialog.keep.setChecked(True)
    dialog.select_counterparts()
    assert state.selects[-1][0] == ["A", "a", "one"], (
        "Partners first, then the scanned originals"
    )
    state.select_return = ["A"]
    dialog.select_counterparts()
    assert dialog.status.text == "Selected 1 glyph", "Singular wording for one glyph"


def test_case_pairs_dialog_when_single_counterpart_then_singular_status(host):
    state = state_for(host, CASE_GLYPHS, ["a"])
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    assert dialog.status.text == "1 counterpart", (
        "case pairs dialog when single counterpart then singular status: expected dialog.status.text == '1 counterpart'"
    )


def test_case_pairs_dialog_when_no_selection_then_hint_and_select_disabled(host):
    state = state_for(host, CASE_GLYPHS, [])
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    assert (
        dialog.subtitle.text
        == "Select glyphs in the Font window, then click Reload selection."
    ), (
        "case pairs dialog when no selection then hint and select disabled: unexpected result"
    )
    assert not dialog.select_button.isEnabled() and dialog.table.rowCount == 0, (
        "case pairs dialog when no selection then hint and select disabled: expected not dialog.select_button.isEnabled() and dialog.table.rowCount == 0"
    )


def test_case_pairs_dialog_when_selection_changes_then_reload_picks_it_up(host):
    state = state_for(host, CASE_GLYPHS, [])
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    state.selection = ["A"]
    dialog.reload_button.clicked.emit()
    assert dialog.pairs == [("A", "a", "A → a")] and dialog.select_button.isEnabled(), (
        "case pairs dialog when selection changes then reload picks it up: unexpected result"
    )


def test_case_pairs_dialog_when_no_font_then_open_font_message(host):
    state = state_for(host, [], [])
    host.package = None
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    assert (
        dialog.subtitle.text == "Open a font first."
        and not dialog.select_button.isEnabled()
    ), "case pairs dialog when no font then open font message: unexpected result"
    with pytest.raises(ValueError, match="Results are stale"):
        dialog.select_counterparts()


def test_case_pairs_dialog_when_font_closed_after_scan_then_selection_refused(host):
    state = state_for(host, CASE_GLYPHS, ["a"])
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    host.package = None
    with pytest.raises(ValueError, match="Results are stale"):
        dialog.select_counterparts()
    assert state.selects == [], "A stale snapshot never reaches the Font window"
    assert dialog.pairs == [] and not dialog.select_button.isEnabled(), (
        "Stale results are cleared"
    )


def test_case_pairs_font_access_wrappers_when_called_then_use_shared_helpers(host):
    state = state_for(host, CASE_GLYPHS, ["a"])
    tool = load(host, "Case Pairs.py", state)
    assert tool.selected_names() == ["a"] and tool.font_glyphs()[0] == ("a", [97]), (
        "case pairs font access wrappers when called then use shared helpers: unexpected result"
    )


def test_case_pairs_close_button_when_clicked_then_dialog_closes(host):
    state = state_for(host, CASE_GLYPHS, ["a"])
    tool = load(host, "Case Pairs.py", state)
    dialog = tool.CasePairs(None)
    dialog.close_button.clicked.emit()
    assert dialog.closed, "Close asks the dialog to close"


def test_case_pairs_main_when_run_as_script_then_window_opens(host):
    state = state_for(host, CASE_GLYPHS, ["a"])
    load(host, "Case Pairs.py", state)
    runpy.run_path(
        str(behavior_path(ROOT / "Scripts/Names/Case Pairs.py")), run_name="__main__"
    )
    assert "names_case_pairs" in host.windows(), (
        "case pairs main when run as script then window opens: expected 'names_case_pairs' in host.windows()"
    )


# ---- Select by Mark --------------------------------------------------------------


def marked_font(
    host: Host, marks: list[tuple[str, Any]], selection: list[str] | None = None
) -> NS:
    state = state_for(host, [], selection)
    host.font = NS(glyphs=[NS(name=n, mark=m) for n, m in marks])
    return state


MARKS = [("a", 1), ("b", 1), ("c", 160), ("d", 0), ("e", None), ("f", 1100)]


def test_font_marks_when_font_open_then_names_with_integer_marks(host):
    state = marked_font(host, MARKS)
    tool = load(host, "Select by Mark.py", state)
    assert tool.font_marks() == [
        ("a", 1),
        ("b", 1),
        ("c", 160),
        ("d", 0),
        ("e", 0),
        ("f", 1100),
    ], "font marks when font open then names with integer marks: unexpected result"
    host.font = None
    assert tool.font_marks() == [], "No font means no marks"


def test_font_window_selection_when_called_then_shared_helper_result(host):
    state = marked_font(host, MARKS, ["c"])
    tool = load(host, "Select by Mark.py", state)
    assert tool.font_window_selection() == ["c"], (
        "font window selection when called then shared helper result: expected tool.font_window_selection() == ['c']"
    )


@pytest.mark.parametrize(
    ("mark", "label"),
    [
        (0, "Unmarked"),
        (1, "Red (hue 0°)"),
        (50, "Yellow (hue 49°)"),
        (160, "Green (hue 159°)"),
        (360, "Red (hue 359°)"),
        (1100, "Grey 100"),
        (1255, "Grey 255"),
        (500, "Mark 500"),
        (1300, "Mark 1300"),
    ],
)
def test_mark_label_when_mark_then_hue_name_or_grey(host, mark, label):
    tool = load(host, "Select by Mark.py")
    assert tool.mark_label(mark) == label, f"mark {mark}"


def test_mark_color_when_mark_then_none_hsl_or_grey(host):
    tool = load(host, "Select by Mark.py")
    assert tool.mark_color(0) is None and tool.mark_color(-3) is None, (
        "mark color when mark then none hsl or grey: expected tool.mark_color(0) is None and tool.mark_color(-3) is None"
    )
    assert tool.mark_color(10).init_args == ("hsl", 9, 200, 150), (
        "mark color when mark then none hsl or grey: expected tool.mark_color(10).init_args == ('hsl', 9, 200, 150)"
    )
    assert tool.mark_color(10, lightness=90).init_args == ("hsl", 9, 200, 90), (
        "mark color when mark then none hsl or grey: expected tool.mark_color(10, lightness=90).init_args == ('hsl', 9, 200, 90)"
    )
    assert tool.mark_color(1100).init_args == (125, 125, 125), (
        "mark color when mark then none hsl or grey: expected tool.mark_color(1100).init_args == (125, 125, 125)"
    )
    assert tool.mark_color(5000).init_args == (255, 255, 255), "Grey is capped at 255"


def test_groups_when_marks_then_hue_order_with_unmarked_last(host):
    tool = load(host, "Select by Mark.py")
    assert tool.groups([("a", 5), ("b", 0), ("c", 1), ("d", 5)]) == [
        (1, ["c"]),
        (5, ["a", "d"]),
        (0, ["b"]),
    ], "groups when marks then hue order with unmarked last: unexpected result"


def test_swatch_when_unmarked_or_marked_then_icon_made_and_painter_ended(host):
    tool = load(host, "Select by Mark.py")
    ended: list[bool] = []

    class Painter:
        Antialiasing = 1

        def __init__(self, target: Any) -> None:
            self.calls: list[str] = []

        def __getattr__(self, name: str) -> Any:
            return lambda *a: (
                self.calls.append(name) if name != "end" else ended.append(True)
            )

    tool.QtGui.QPainter = Painter
    tool.swatch(0)
    tool.swatch(7, size=24)
    assert ended == [True, True], "The painter is released for both swatches"


def test_select_by_mark_dialog_when_opened_then_group_rows_and_status(host):
    state = marked_font(host, MARKS + [(f"x{i}", 1) for i in range(5)])
    tool = load(host, "Select by Mark.py", state)
    dialog = tool.SelectByMark(None)
    assert dialog.table.rowCount == 4, (
        "select by mark dialog when opened then group rows and status: expected dialog.table.rowCount == 4"
    )
    first = dialog.table.row_texts(0)
    assert first[:2] == ["Red (hue 0°)", "7"] and first[2] == "a b x0 x1 x2 x3 …", (
        "Long lists end with an ellipsis"
    )
    assert dialog.table.row_texts(3)[0] == "Unmarked", (
        "select by mark dialog when opened then group rows and status: expected dialog.table.row_texts(3)[0] == 'Unmarked'"
    )
    assert dialog.subtitle.text.startswith("9 of 11 glyphs carry a mark."), (
        "select by mark dialog when opened then group rows and status: expected dialog.subtitle.text.startswith('9 of 11 glyphs carry a mark.')"
    )
    assert dialog.status.text == "4 mark values" and dialog.select_button.isEnabled(), (
        "select by mark dialog when opened then group rows and status: unexpected result"
    )


def test_select_by_mark_dialog_when_rows_picked_then_their_glyphs_selected(host):
    state = marked_font(host, MARKS)
    tool = load(host, "Select by Mark.py", state)
    dialog = tool.SelectByMark(None)
    dialog.table.selected_rows = [0, 1]
    dialog.select_button.clicked.emit()
    assert state.selects == [(["a", "b", "c"], PACKAGE_ID, False)], (
        "select by mark dialog when rows picked then their glyphs selected: expected state.selects == [(['a', 'b', 'c'], PACKAGE_ID, False)]"
    )
    assert dialog.last_result == {
        "marks": [1, 160],
        "names": ["a", "b", "c"],
        "selected": 3,
    }, (
        "select by mark dialog when rows picked then their glyphs selected: unexpected result"
    )
    assert dialog.status.text == "Selected 3 glyphs", (
        "select by mark dialog when rows picked then their glyphs selected: expected dialog.status.text == 'Selected 3 glyphs'"
    )


def test_select_by_mark_dialog_when_add_checked_then_selection_extended(host):
    state = marked_font(host, MARKS)
    tool = load(host, "Select by Mark.py", state)
    dialog = tool.SelectByMark(None)
    dialog.add.setChecked(True)
    dialog.table.cellDoubleClicked.emit(1, 0)
    assert state.selects == [(["c"], PACKAGE_ID, True)], (
        "Double-click selects one mark group, adding"
    )
    assert dialog.status.text == "Selected 1 glyph", (
        "select by mark dialog when add checked then selection extended: expected dialog.status.text == 'Selected 1 glyph'"
    )


def test_select_by_mark_dialog_when_nothing_picked_then_hint_and_no_selection(host):
    state = marked_font(host, MARKS)
    tool = load(host, "Select by Mark.py", state)
    dialog = tool.SelectByMark(None)
    dialog.select_button.clicked.emit()
    assert (
        dialog.status.text == "Pick at least one row first." and state.selects == []
    ), (
        "select by mark dialog when nothing picked then hint and no selection: unexpected result"
    )
    dialog.select_rows([99])
    assert state.selects == [], "A row beyond the groups selects nothing"


def test_select_by_mark_dialog_when_reload_then_new_marks_listed(host):
    state = marked_font(host, MARKS)
    tool = load(host, "Select by Mark.py", state)
    dialog = tool.SelectByMark(None)
    host.font = NS(glyphs=[NS(name="z", mark=300)])
    dialog.reload_button.clicked.emit()
    assert [g[0] for g in dialog.groups] == [
        300
    ] and dialog.status.text == "1 mark value", (
        "select by mark dialog when reload then new marks listed: unexpected result"
    )


def test_select_by_mark_dialog_when_no_font_then_open_font_message(host):
    state = marked_font(host, [])
    host.package = None
    host.font = None
    tool = load(host, "Select by Mark.py", state)
    dialog = tool.SelectByMark(None)
    assert (
        dialog.subtitle.text == "Open a font first."
        and not dialog.select_button.isEnabled()
    ), "select by mark dialog when no font then open font message: unexpected result"
    with pytest.raises(ValueError, match="Results are stale"):
        dialog.select_rows([0])


def test_select_by_mark_close_button_when_clicked_then_closes(host):
    state = marked_font(host, MARKS)
    tool = load(host, "Select by Mark.py", state)
    dialog = tool.SelectByMark(None)
    dialog.close_button.clicked.emit()
    assert dialog.closed, (
        "select by mark close button when clicked then closes: expected dialog.closed"
    )


def test_select_by_mark_main_when_run_as_script_then_window_opens(host):
    state = marked_font(host, MARKS)
    load(host, "Select by Mark.py", state)
    runpy.run_path(
        str(behavior_path(ROOT / "Scripts/Names/Select by Mark.py")),
        run_name="__main__",
    )
    assert "names_select_by_mark" in host.windows(), (
        "select by mark main when run as script then window opens: expected 'names_select_by_mark' in host.windows()"
    )


# ---- Character Set Compare -------------------------------------------------------


def charset_font(host: Host, glyphs: list[tuple[str, list[int]]]) -> NS:
    state = state_for(host, [])
    host.font = NS(glyphs=[NS(name=n, unicodes=c) for n, c in glyphs])
    return state


CHARSET = [
    ("a", [97]),
    ("b", [98]),
    ("c", [99, 0x1D41A]),
    ("space", [32]),
    ("z", [122]),
]


def test_text_chars_when_text_then_distinct_nonspace_sorted_by_code(host):
    tool = load(host, "Character Set Compare.py")
    assert tool.text_chars("ba b\n\ta") == ["a", "b"], (
        "text chars when text then distinct nonspace sorted by code: expected tool.text_chars('ba b\\n\\ta') == ['a', 'b']"
    )
    assert tool.text_chars("") == [], (
        "text chars when text then distinct nonspace sorted by code: expected tool.text_chars('') == []"
    )


def test_compare_when_text_and_font_then_missing_and_extra(host):
    tool = load(host, "Character Set Compare.py")
    missing, extra = tool.compare("abx", {"a": "a", "b": "b", "z": "z", " ": "space"})
    assert missing == ["x"] and extra == ["z"], "Whitespace glyphs are never 'extra'"


def test_describe_when_char_then_code_point_and_title_case_name(host):
    tool = load(host, "Character Set Compare.py")
    assert tool.describe("a") == "a   U+0061   Latin Small Letter A", (
        "describe when char then code point and title case name: expected tool.describe('a') == 'a   U+0061   Latin Small Letter A'"
    )
    assert tool.describe("").endswith("U+E000   "), (
        "Unnamed characters get an empty name"
    )


def test_font_chars_when_font_then_first_glyph_per_character_and_none_without_font(
    host,
):
    state = charset_font(host, CHARSET + [("a.alt", [97])])
    tool = load(host, "Character Set Compare.py", state)
    chars = tool.font_chars()
    assert chars["a"] == "a" and chars["\U0001d41a"] == "c" and len(chars) == 6, (
        "font chars when font then first glyph per character and none without font: expected chars['a'] == 'a' and chars['𝐚'] == 'c' and (len(chars) == 6)"
    )
    host.font = None
    assert tool.font_chars() == {}, (
        "font chars when font then first glyph per character and none without font: expected tool.font_chars() == {}"
    )


def test_charset_dialog_when_text_pasted_then_missing_extra_and_coverage(host):
    state = charset_font(host, CHARSET)
    tool = load(host, "Character Set Compare.py", state)
    dialog = tool.CharsetCompare(None)
    assert (
        dialog.status.text == "Coverage 0/0" and not dialog.copy_button.isEnabled()
    ), (
        "charset dialog when text pasted then missing extra and coverage: unexpected result"
    )
    dialog.text.setPlainText("abxy")
    assert dialog.missing == ["x", "y"], (
        "charset dialog when text pasted then missing extra and coverage: expected dialog.missing == ['x', 'y']"
    )
    assert dialog.missing_list.entries[0] == "x   U+0078   Latin Small Letter X", (
        "charset dialog when text pasted then missing extra and coverage: expected dialog.missing_list.entries[0] == 'x   U+0078   Latin Small Letter X'"
    )
    assert dialog.extra_list.entries[0].endswith("· c"), "Extra rows name the glyph"
    assert dialog.missing_label.text == "Missing from the font (2)", (
        "charset dialog when text pasted then missing extra and coverage: expected dialog.missing_label.text == 'Missing from the font (2)'"
    )
    assert dialog.extra_label.text == "In the font, not in the text (3)", (
        "charset dialog when text pasted then missing extra and coverage: expected dialog.extra_label.text == 'In the font, not in the text (3)'"
    )
    assert dialog.status.text == "Coverage 2/4 · 50%", (
        "charset dialog when text pasted then missing extra and coverage: expected dialog.status.text == 'Coverage 2/4 · 50%'"
    )
    assert dialog.subtitle.text == "The font encodes 6 characters; the text uses 4.", (
        "charset dialog when text pasted then missing extra and coverage: unexpected result"
    )
    assert dialog.copy_button.isEnabled() and dialog.select_button.isEnabled(), (
        "charset dialog when text pasted then missing extra and coverage: expected dialog.copy_button.isEnabled() and dialog.select_button.isEnabled()"
    )


def test_charset_dialog_when_copy_clicked_then_missing_characters_on_clipboard(host):
    state = charset_font(host, CHARSET)
    tool = load(host, "Character Set Compare.py", state)
    copied = clipboard(tool)
    dialog = tool.CharsetCompare(None)
    dialog.text.setPlainText("abxy")
    dialog.copy_button.clicked.emit()
    assert copied == ["xy"] and dialog.status.text == "Copied 2 characters", (
        "charset dialog when copy clicked then missing characters on clipboard: expected copied == ['xy'] and dialog.status.text == 'Copied 2 characters'"
    )


def test_charset_dialog_when_select_extra_then_their_glyph_names_selected(host):
    state = charset_font(host, CHARSET)
    tool = load(host, "Character Set Compare.py", state)
    dialog = tool.CharsetCompare(None)
    dialog.text.setPlainText("ab")
    dialog.select_button.clicked.emit()
    assert state.selects == [(["c", "z", "c"], PACKAGE_ID, False)], (
        "charset dialog when select extra then their glyph names selected: expected state.selects == [(['c', 'z', 'c'], PACKAGE_ID, False)]"
    )
    assert dialog.last_result == {"selected": ["c", "z", "c"]}, (
        "charset dialog when select extra then their glyph names selected: expected dialog.last_result == {'selected': ['c', 'z', 'c']}"
    )
    assert dialog.status.text == "Selected 3 extra glyphs in the Font window", (
        "charset dialog when select extra then their glyph names selected: expected dialog.status.text == 'Selected 3 extra glyphs in the Font window'"
    )
    state.select_return = ["z"]
    dialog.select_extra()
    assert dialog.status.text == "Selected 1 extra glyph in the Font window", (
        "charset dialog when select extra then their glyph names selected: expected dialog.status.text == 'Selected 1 extra glyph in the Font window'"
    )


def test_charset_dialog_when_preset_chosen_then_text_filled_and_index_zero_ignored(
    host,
):
    state = charset_font(host, CHARSET)
    tool = load(host, "Character Set Compare.py", state)
    dialog = tool.CharsetCompare(None)
    assert dialog.preset.items[0] == "Paste your own text…", (
        "charset dialog when preset chosen then text filled and index zero ignored: expected dialog.preset.items[0] == 'Paste your own text…'"
    )
    dialog.preset.setCurrentIndex(3)
    assert "Ł" in dialog.text.toPlainText(), (
        "The Polish preset is typed into the text box"
    )
    before = dialog.text.toPlainText()
    dialog.use_preset(0)
    dialog.use_preset(99)
    assert dialog.text.toPlainText() == before, (
        "Index 0 and unknown indexes leave the text alone"
    )


def test_charset_dialog_when_text_only_whitespace_then_select_extra_disabled(host):
    state = charset_font(host, CHARSET)
    tool = load(host, "Character Set Compare.py", state)
    dialog = tool.CharsetCompare(None)
    dialog.text.setPlainText("   ")
    assert not dialog.select_button.isEnabled(), "No text means no 'extra' selection"


def test_charset_dialog_when_no_font_then_open_font_message(host):
    state = charset_font(host, [])
    host.package = None
    host.font = None
    tool = load(host, "Character Set Compare.py", state)
    dialog = tool.CharsetCompare(None)
    assert dialog.subtitle.text == "Open a font with encoded glyphs first.", (
        "charset dialog when no font then open font message: expected dialog.subtitle.text == 'Open a font with encoded glyphs first.'"
    )
    with pytest.raises(ValueError, match="Results are stale"):
        dialog.copy_missing()
    with pytest.raises(ValueError, match="Results are stale"):
        dialog.select_extra()


def test_charset_close_button_when_clicked_then_closes(host):
    state = charset_font(host, CHARSET)
    tool = load(host, "Character Set Compare.py", state)
    dialog = tool.CharsetCompare(None)
    dialog.close_button.clicked.emit()
    assert dialog.closed, (
        "charset close button when clicked then closes: expected dialog.closed"
    )


def test_charset_main_when_run_as_script_then_window_opens(host):
    state = charset_font(host, CHARSET)
    load(host, "Character Set Compare.py", state)
    runpy.run_path(
        str(behavior_path(ROOT / "Scripts/Names/Character Set Compare.py")),
        run_name="__main__",
    )
    assert "names_charset_compare" in host.windows(), (
        "charset main when run as script then window opens: expected 'names_charset_compare' in host.windows()"
    )
