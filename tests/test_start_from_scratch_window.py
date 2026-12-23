# this_file: tests/test_start_from_scratch_window.py
"""Start From Scratch in its Fly window: layout, guards and every confirmation."""

import sys
from types import SimpleNamespace as NS

import pytest

SCRIPT = "Cleanup/Start From Scratch.py"
KEY = "cleaning_start_from_scratch"


@pytest.fixture
def reset(offscreen_panel, monkeypatch):
    """Open the window over one owned glyph; ``answer`` is what a question gets."""
    from PySide6 import QtWidgets

    from fly.ap.core import scripting
    from fly.ap.qt import dialogs

    layer = NS(
        id=2,
        name="Regular",
        shapes=[],
        anchors=[],
        guidelines=[],
        isMaskLayer=False,
        isService=False,
    )
    glyph = NS(name="A", isNull=False, layers=[layer])
    package = NS(
        id=1,
        name="owned font",
        masters=["Regular"],
        master="Regular",
        findName={"A": glyph}.get,
    )
    state = NS(package=package, selected=[], answer=False, questions=[], writes=[])
    monkeypatch.setattr(
        scripting, "current_package", lambda *args: state.package, raising=False
    )
    monkeypatch.setattr(
        scripting, "names_selected_names", lambda: list(state.selected)
    )

    def ask(qt, parent, title, message, *args):
        state.questions.append(message)
        buttons = QtWidgets.QMessageBox
        return buttons.Yes if state.answer else buttons.No

    monkeypatch.setattr(dialogs, "run_standard_message_box", ask)

    def open_window():
        state.window = offscreen_panel(SCRIPT)
        module = sys.modules["_panel_under_test"]
        monkeypatch.setattr(
            module, "clean", lambda *args, **kwargs: state.writes.append(args)
        )
        state.module = module
        monkeypatch.setattr(
            module, "fingerprint", lambda package, jobs, options: sorted(options)
        )
        return state.window

    state.open = open_window
    return state


def test_window_when_opened_then_areas_bar_help_and_nothing_ticked(reset) -> None:
    from fly.ap.ui import missing_help

    window = reset.open()

    page = window._current_page()
    assert sorted(page.areas) == ["inputs", "process"]
    assert missing_help(window.widget) == []
    assert window.widget.focusWidget() is window.glyph_choice
    assert not any(box.isChecked() for box in window.switches.values())
    assert not page.widget.isAncestorOf(window.clear_button), "actions are in the bar"
    assert not window.clear_button.isEnabled() and window.apply_button.isHidden()
    assert window.preview_button.isDefault(), "Return previews, it never deletes"
    assert not window.clear_button.isDefault()
    assert "Select glyphs" in window.status.text()


def test_preview_when_scope_changes_then_the_clear_button_follows(reset) -> None:
    window = reset.open()
    window.switches["anchors"].click()
    window.inspect_scope()
    assert not window.clear_button.isEnabled()

    reset.selected = ["A"]
    window.preview_button.click()

    assert window.clear_button.isEnabled()
    assert window.clear_button.text() == "Clear anchors"
    assert "anchors" in window.clear_button.statusTip()
    assert "1 glyph," in window.status.text()
    window.layer_choice.setCurrentIndex(1)
    assert not window.clear_button.isEnabled()
    for box in window.switches.values():
        box.setChecked(True)
    window.inspect_scope()
    options = reset.module.OPTIONS.values()
    assert window.clear_button.text() == f"Clear {len(options)} kinds of data"
    for label in options:
        assert label.lower() in window.clear_button.statusTip()
    window.clear_button.click()
    for label in options:
        assert label.lower() in reset.questions[-1], "the question names each kind"
    reset.selected = []
    window.inspect_scope()
    assert not window.clear_button.isEnabled()
    assert not reset.writes


def test_preview_when_one_kind_then_the_button_names_it_in_full(reset) -> None:
    from PySide6 import QtWidgets

    reset.selected = ["A"]
    window = reset.open()
    for key, label in reset.module.OPTIONS.items():
        for other, box in window.switches.items():
            box.setChecked(other == key)
        window.inspect_scope()
        button = window.clear_button
        if button.isEnabled():
            assert button.text() == f"Clear {label.lower()}"
            QtWidgets.QApplication.processEvents()
            assert button.width() >= button.sizeHint().width(), label


@pytest.mark.parametrize("answer, writes", [(False, 0), (True, 1)])
def test_clear_when_asked_then_only_yes_writes(reset, answer, writes) -> None:
    reset.selected, reset.answer = ["A"], answer
    window = reset.open()
    window.switches["anchors"].click()
    window.inspect_scope()

    window.clear_button.click()

    assert len(reset.questions) == 1 and 'in "owned font"' in reset.questions[0]
    assert len(reset.writes) == writes


def test_stickers_of_the_whole_font_when_declined_then_nothing_removed(
    reset, monkeypatch
) -> None:
    from fly.ap.masters.layers import stickers

    removed: list = []
    row = NS(note="", glyph_id=1, stickers=[1], cells=("A", "Regular", "1", "Delete"))
    plan = NS(rows=[row], masters_only=True, names=None)
    monkeypatch.setattr(stickers, "preview", lambda *args: plan)
    monkeypatch.setattr(stickers, "remove", removed.append)
    window = reset.open()
    window.glyph_choice.setCurrentIndex(1)
    window.master_choice.setCurrentIndex(1)
    window.switches["stickers"].click()
    window.inspect_scope()
    assert window.clear_button.isEnabled() and window.table.rowCount() == 1

    window.clear_button.click()

    assert len(reset.questions) == 1 and not removed


def test_backgrounds_of_the_whole_font_when_declined_then_nothing_removed(
    reset,
) -> None:
    removed: list = []
    window = reset.open()
    window.glyph_choice.setCurrentIndex(1)
    window.master_choice.setCurrentIndex(1)
    window.switches["backgrounds"].click()
    window.backgrounds = NS(
        facts=1, masters=True, backend=NS(apply=lambda *args, **kw: removed.append(1))
    )

    window.execute()

    assert len(reset.questions) == 1 and not removed


def test_window_when_no_font_then_explains_and_writes_nothing(reset) -> None:
    reset.package = None
    window = reset.open()

    assert "font" in window.status.text().lower()
    assert window.preview_button.isHidden()
    window.execute()

    assert "font" in window.status.text().lower()
    assert not reset.writes and not reset.questions


def test_window_when_closed_then_released(reset) -> None:
    window = reset.open()
    assert sys._fontlab_samples[KEY] is window

    window.close_button.click()

    assert window.closed and KEY not in sys._fontlab_samples
