# this_file: tests/test_additional_audit_menus.py
# SPDX-License-Identifier: Apache-2.0
"""Exercise additional menu routes through real App factories and lifecycle."""

import importlib
import sys
from pathlib import Path
from types import ModuleType
from types import SimpleNamespace as NS

import pytest
from conftest import app_source_path, menu_bytes, resolve_app_sources
from test_proof import Color, Signal, Widget

CASES = [
    (
        "kerning_persistence_dialog_type",
        "kerning_persistence_audit",
    ),
    (
        "revision_compare_dialog_type",
        "compare_open_font_revisions",
    ),
]


def test_persistence_audit_headers_and_one_category_depth():
    path = "Scripts/Kerning/Persistence Audit.py"
    lines = menu_bytes(Path(__file__).resolve().parents[1], path).decode().splitlines()
    assert lines[0].replace("#FLM:", "# FLM:") == "# FLM: Kerning · Persistence Audit"
    assert f"# this_file: {path}" in lines[:5]
    assert len(Path(path).parts) == 3


@pytest.fixture
def shared(monkeypatch):
    source = resolve_app_sources(
        (
            "scripting",
            "kerning_persistence",
            "_kerning_persistence_dialog",
            "revision_compare",
            "_revision_compare_dialog",
            "_names_dialog",
            "_proof_dialog",
        )
    )
    prior_names = {
        name
        for name in sys.modules
        if name == "fontlabapp" or name.startswith("fontlabapp.")
    }
    for name in prior_names:
        monkeypatch.delitem(sys.modules, name)

    class HostWidget(Widget):
        def __init__(self, *args):
            super().__init__(*args)
            self.currentIndex = -1
            self.itemSelectionChanged = Signal()
            self.destroyed = Signal()
            self.host_show_count = self.host_raise_count = 0

        def deleteLater(self):
            super().deleteLater()
            self.destroyed.emit()

        def addItems(self, values):
            self.items.extend(values)
            if self.items and self.currentIndex < 0:
                self.currentIndex = 0

        def verticalHeader(self):
            return self

        def horizontalHeader(self):
            return self

        def show(self):
            self.host_show_count += 1

        def raise_(self):
            self.host_raise_count += 1

    gui = NS(
        **{
            name: HostWidget
            for name in (
                "QDialog",
                "QWidget",
                "QVBoxLayout",
                "QHBoxLayout",
                "QGridLayout",
                "QLabel",
                "QLineEdit",
                "QComboBox",
                "QPlainTextEdit",
                "QPushButton",
                "QTableWidget",
            )
        }
    )
    gui.QColor = Color
    gui.QPalette = NS(Text=1, WindowText=2)
    gui.QAbstractItemView = NS(NoEditTriggers=1, SelectRows=2, NoSelection=3)
    gui.QHeaderView = NS(ResizeToContents=1)
    qt = NS(
        QtCore=NS(
            Qt=NS(ScrollBarAlwaysOff=0, ToolTipRole=3, WindowStaysOnTopHint=0x40000)
        ),
        QtGui=gui,
    )
    parent = HostWidget()
    native = NS(
        MainWindow=lambda: parent,
        flWorkspace=NS(instance=lambda: NS(currentPackage=None, packages=list)),
    )
    package = ModuleType("fontlabapp")
    package.__path__ = [str(source)]
    package._native = {"PythonQt": qt, "fontlab": native}.__getitem__
    monkeypatch.setitem(sys.modules, "fontlabapp", package)
    scripting = importlib.import_module("fontlabapp.core.scripting")
    assert Path(scripting.__file__) == app_source_path(source, "core.scripting")
    monkeypatch.setattr(sys, "_fontlab_samples", {}, raising=False)

    def show(factory, key):
        return scripting.show_script_dialog(getattr(scripting, factory)(), key)

    yield NS(show=show, scripting=scripting, source=source)
    for dialog in list(sys._fontlab_samples.values()):
        if isinstance(dialog, HostWidget) and not dialog.deleted:
            HostWidget.close(dialog)
    for name in list(sys.modules):
        if name.startswith("fontlabapp.") and name not in prior_names:
            sys.modules.pop(name)


@pytest.mark.parametrize("factory,key", CASES)
def test_real_factory_no_font_panel_and_shared_owned_close(shared, factory, key):
    assert not sys._fontlab_samples, "Importing App must not create its panel"
    dialog = shared.show(factory, key)
    actual_type = getattr(shared.scripting, factory)()
    assert type(dialog) is actual_type
    assert Path(sys.modules[actual_type.__module__].__file__) == app_source_path(
        shared.source, actual_type.__module__.removeprefix("fontlabapp.")
    )
    assert dialog.KEY == key and sys._fontlab_samples[key] is dialog
    assert (
        dialog.host_show_count == dialog.host_raise_count == 1 and dialog.close_button
    )
    assert "font" in dialog.status.text.lower()
    connections = list(dialog._connections)
    assert connections, "The actual App panel must own its signal connections"
    dialog.close_button.clicked.emit()
    assert (
        dialog.deleted and not dialog._connections and key not in sys._fontlab_samples
    )
    assert all(slot not in signal.slots for signal, slot in connections)


def test_two_keys_and_repeat_launch_replace_only_the_owned_panel(shared):
    first, second = CASES
    old, other = shared.show(*first), shared.show(*second)
    replacement = shared.show(*first)
    assert replacement is not old and old.deleted and not old._connections
    assert sys._fontlab_samples[first[1]] is replacement
    assert sys._fontlab_samples[second[1]] is other and not other.deleted


@pytest.mark.parametrize("factory,key", CASES)
def test_native_destruction_signal_drops_registry_and_late_owned_slots(
    shared, factory, key
):
    dialog = shared.show(factory, key)
    slots = [
        slot for signal, slot in dialog._connections if signal is not dialog.destroyed
    ]
    dialog.deleteLater()
    assert dialog._closed and dialog.deleted and key not in sys._fontlab_samples
    assert not dialog._connections
    assert not dialog._disconnect_errors, (
        "Native-shaped destruction must disconnect every owned callback"
    )
    for slot in slots:
        slot()
    assert not dialog.rows, "A retained callback must not refresh a destroyed panel"


@pytest.mark.parametrize("factory,key", CASES)
def test_refused_close_retains_original_owner(shared, monkeypatch, factory, key):
    old = shared.show(factory, key)
    connections = list(old._connections)
    monkeypatch.setattr(old, "close", lambda: False)
    assert shared.show(factory, key) is old and sys._fontlab_samples[key] is old
    assert not old.deleted and old._connections == connections
    assert old.host_show_count == old.host_raise_count == 2


@pytest.mark.parametrize("factory,key", CASES)
def test_factory_failure_propagates_without_registering_a_partial_panel(
    shared, monkeypatch, factory, key
):
    owner = object()
    sys._fontlab_samples["unrelated"] = owner

    def fail():
        raise RuntimeError("owned factory failure")

    monkeypatch.setattr(shared.scripting, factory, fail)
    with pytest.raises(RuntimeError, match="owned factory failure"):
        shared.show(factory, key)
    assert sys._fontlab_samples == {"unrelated": owner}
