# this_file: tests/_wp03_metrics_tabs.py
# SPDX-License-Identifier: Apache-2.0
"""Run actual Advance Widths panels over the original S1 native/Qt doubles."""

from types import SimpleNamespace as NS


def _shell(world, glyphs, selection):
    from _fly_qt import install_fly_page
    from test_issue122_S1 import Label, Package, Signal, Widget

    import fontlabapp.fontui as fontui
    from fontlabapp.fontui.appshell import AppShell
    from fontlabapp.studios._kerning_app import capture_source
    from fontlabapp.studios.advance_widths import widths

    class Grid:
        connect = staticmethod(Signal.connect)

        def __init__(self, columns, parent=None, layer_column=False):
            self.columns = tuple(columns)
            self.widget = Widget()
            self.row_selected = Signal()
            self.rows = []
            self.filter_box = NS(textChanged=Signal())
            self.proxy = NS(rowCount=lambda: len(self.rows))  # Unfiltered.

        def set_rows(self, rows):
            self.rows = list(rows)

    world.package = None if glyphs is None else Package(glyphs)
    world.selection = (
        [glyph.name for glyph in glyphs or []] if selection is None else selection
    )
    world.font_names = [glyph.name for glyph in glyphs or []]
    install_fly_page(world.mp)
    world.mp.setattr(fontui, "glyph_table", Grid)

    def no_layer_selection():
        raise ValueError("No captured layer selection in this font-window fixture.")

    world.mp.setattr(widths._backends.tabular, "capture", no_layer_selection)
    status = Label()
    shell = NS(
        connect=Signal.connect,
        package=capture_source(lambda: world.package),
        status=status,
        set_status=status.setText,
        embed=lambda grid: grid.widget,
        on_applied=None,  # only a palette window sets it
        update_actions=lambda: None,  # until the action bar is wired below
    )
    shell._refuse = lambda text: AppShell._refuse(shell, text)

    def history(*args, **kwargs):
        world.commit_result = AppShell.history(shell, *args, **kwargs)
        return world.commit_result

    shell.history = history
    return shell


def advance_panel(world, name, glyphs, selection=None):
    from fontlabapp.studios._kerning import Tool
    from fontlabapp.studios.advance_widths import marks, rounding, tabular, widths

    tool = Tool(_shell(world, glyphs, selection), "Advance Widths", font=lambda: None)
    classes = {
        "Round Advances": rounding.RoundScalePanel,
        "Scale Advances": rounding.RoundScalePanel,
        "Zero-Width Marks": marks.MarksPanel,
        "Tabular Width": tabular.TabularPanel,
    }
    panel = classes[name](tool)
    tool.reload()
    if name == "Scale Advances":
        panel.action.pick(1)
    return widths, panel


def spacing_panel(world, name, glyphs, selection=None):
    """Build the real spacing tab and session with the original native doubles."""
    from test_issue122_S1 import Combo, Label, Signal
    from PythonQt import QtGui
    from fontlabapp.studios.spacing_studio.session import Studio
    from fontlabapp.studios.spacing_studio.tabs import (
        ItalicTab,
        ReferenceTab,
        SidebearingsTab,
    )

    class Field(Label):
        def __init__(self, parent=None):
            super().__init__("")
            self.placeholder = ""
            self.textChanged = Signal()
            self.textEdited = Signal()

        def setMaxLength(self, maximum):
            self.maxLength = maximum

        def setText(self, text):
            super().setText(text)
            self.textChanged.emit(text)

        def setPlaceholderText(self, text):
            self.placeholder = text

        def setCompleter(self, completer):
            self.completer = completer

    class Choices(Combo):
        def addItems(self, items):
            self.items.extend(items)

        def clear(self):
            self.items.clear()
            self._index = 0

        def setCurrentIndex(self, index):
            self._index = index

        @property
        def currentText(self):
            return self.items[self._index] if self.items else ""

    world.mp.setattr(QtGui, "QLineEdit", Field, raising=False)
    world.mp.setattr(QtGui, "QComboBox", Choices)
    # Reuse the same real captured-source/history harness as Advance Widths.
    studio = Studio(
        _shell(world, glyphs, selection),
        font=lambda: None,
        selection=lambda: world.selection,
    )
    tab_class = {
        "Italic Sidebearings": ItalicTab,
        "Copy Metrics From Reference": ReferenceTab,
    }.get(name, SidebearingsTab)
    panel = tab_class(studio)
    studio.reload()
    if glyphs is not None:
        panel.use_selection()
    return studio, panel


def stage_panel(studio, panel):
    """Wire the real shell action machinery over inert native widget doubles."""
    from test_issue122_S1 import Button
    from fontlabapp.fontui.appshell import AppShell
    from fontlabapp.studios.spacing_studio.staged import Staged

    staged = Staged(panel)
    staged.action = next(
        getattr(panel, method)
        for method in ("centre", "apply", "copy")
        if hasattr(panel, method)
    )
    shell = studio.shell
    shell.closed = False
    shell._actions = {}
    shell.tabs = NS(currentWidget=lambda: panel.widget)
    shell.refresh_button, shell.preview_button, shell.apply_button = (
        Button(),
        Button(),
        Button(),
    )
    shell._updating = False
    shell._show_actions = lambda: AppShell._show_actions(shell)
    shell._update_actions = lambda: AppShell._update_actions(shell)
    shell.update_actions = lambda: AppShell.update_actions(shell)
    shell._mark_primary = lambda primary: AppShell._mark_primary(shell, primary)
    shell.widget = NS(findChildren=lambda kind: [])  # set_primary looks for blue buttons
    AppShell.set_actions(
        shell,
        panel.widget,
        refresh=studio.reload,
        preview=staged.preview,
        apply=staged.apply,
        ready=staged.ready,
    )
    shell.run = lambda action: AppShell._run_action(shell, action)
    return staged, shell


def historical_text(path):
    """Read the menu source for static assertions."""
    from conftest import menu_bytes

    root = path.parents[2]
    return menu_bytes(root, path.relative_to(root).as_posix()).decode()


def spacing_writer(world, name, glyphs, selection=None):
    """Select an absorbed writer's actual tab action and unchanged control values."""
    studio, panel = spacing_panel(world, name, glyphs, selection)
    staged, shell = stage_panel(studio, panel)
    method = {
        "Equalize Sidebearings": "equalize",
        "Sidebearings Tuner": "tune",
        "Copy Metrics From Reference": "copy",
    }[name]
    staged.action = getattr(panel, method)
    if name == "Equalize Sidebearings":
        panel.rule.pick(1)
    elif name == "Sidebearings Tuner":
        panel.lsb_field.setText("5")
    else:
        panel.reference_field.setText("H")
    return studio, panel, staged, shell
