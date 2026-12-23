# this_file: tests/test_menu_help.py
"""Exercise the controls reachable from the current Scripts menu."""

import pytest

from menu_layout import load_menu

DIRECT_ACTIONS = {
    "Masters/Display Next Layer.py",
    "Masters/Display Previous Layer.py",
    "Masters/Reorder Shapes.py",
    "Masters/Use Layer As Master.py",
}


@pytest.mark.parametrize(
    "path", [t["path"] for t in load_menu() if t["path"] not in DIRECT_ACTIONS]
)
def test_menu_dialog_has_f1_help(path, offscreen_panel, monkeypatch):
    from types import SimpleNamespace

    from fly.ap import fontui
    from fly.ap.fontui import lifecycle
    from fly.ap.ui import missing_help
    from PySide6.QtWidgets import QAbstractButton, QLabel, QMessageBox
    from PythonQt import QtGui

    monkeypatch.setattr(fontui, "current_font", lambda: None)
    monkeypatch.setattr(lifecycle, "follow_changes", lambda *args: 0)
    # Several outline tools require an open document to construct their tabs.
    if path.startswith("Contours/"):
        from fly.ap.core import scripting

        package = SimpleNamespace(
            id=1, master="Regular", masters=["Regular"], glyphs=[], isNull=False
        )
        monkeypatch.setattr(scripting, "current_package", lambda *args: package)
        monkeypatch.setattr(scripting, "names_selected_names", list)
        if path in {"Contours/Curve Editor.py", "Contours/Outline Doctor.py"}:
            from defcon import Font

            monkeypatch.setattr(fontui, "current_font", Font)
    # PythonQt exposes these Qt properties as attributes.
    if (
        path.startswith(("Features/", "Font Info/", "Names/"))
        or path == "Masters/Transform Background.py"
    ):

        class Label(QLabel):
            font = property(QLabel.font)

        monkeypatch.setattr(QtGui, "QLabel", Label)
    if path in {"Names/Glyph Identity.py", "Contours/Align and Nudge.py"}:

        class Combo(QtGui.QComboBox):
            currentIndex = property(QtGui.QComboBox.currentIndex)

        monkeypatch.setattr(QtGui, "QComboBox", Combo)
    boxes = []
    if path == "Proof/Show All Layers.py":
        monkeypatch.setattr(QMessageBox, "exec", lambda box: boxes.append(box) or 0)
    if path == "Proof/Glyph Grid.py":
        from fly.ap.proof.inspect.views import Grid

        for field in ("width", "height", "palette"):
            monkeypatch.setattr(Grid, field, property(getattr(Grid, field)))
    dialog = offscreen_panel(path)
    dialog = boxes[0] if boxes else getattr(dialog, "widget", dialog)
    assert dialog.findChildren(QAbstractButton), "Expected a populated dialog"
    missing = missing_help(dialog)
    assert not missing, str(missing)
