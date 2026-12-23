# this_file: tests/_page_double.py
"""A small ``fontui.dialog_page`` for tests that replace Qt with doubles.

The real page is tested over real Qt in FontLab App (test_identity_dialog_page.py).
"""

import sys
from types import SimpleNamespace
from typing import Any


def install_page(monkeypatch: Any, label: Any, button: Any, box: Any) -> None:
    """Give a task its page parts, made of the double classes of the test."""

    class Page:
        def __init__(self, dialog: Any) -> None:
            dialog.page, dialog.status = self, label()
            self.inputs, self.process, self.extras = box(), box(), box()
            self.shown: list[str] = []
            for name in ("reload_button", "close_button", "apply_button"):
                setattr(dialog, name, button())

        def view_only(self, view: Any) -> Any:
            return view

        def add_selection(self) -> Any:
            return box()

        def show_names(self, view: Any, names: Any) -> None:
            self.shown = list(names)

        def close(self) -> None:
            pass

    monkeypatch.setitem(
        sys.modules,
        "fontlabapp.fontui.dialog_page",
        SimpleNamespace(DialogPage=Page),
    )
