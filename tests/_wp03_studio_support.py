# this_file: tests/_wp03_studio_support.py
"""Reuse App's offscreen fixture for old menu assertions on actual studio widgets."""

import importlib
import importlib.util
import sys
from types import SimpleNamespace as NS

import pytest
from conftest import resolve_app_sources


TEXT_FIELD = "fontlabapp.fontui._text_field"


@pytest.fixture
def studio_host(monkeypatch):
    source = resolve_app_sources().parent.parent / "tests" / "_studio_qt.py"
    spec = importlib.util.spec_from_file_location("wp03_app_qt_fixture", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # The field class that an earlier test made from its own Qt doubles.
    monkeypatch.delitem(sys.modules, TEXT_FIELD, raising=False)
    fixture = module.studio_qt.__wrapped__(monkeypatch)
    qt = next(fixture)
    # A studio module left by an earlier test would keep that test's FlyPage.
    for name in sorted(sys.modules, reverse=True):  # children before parents
        if name.startswith("fontlabapp.studios."):
            parent, _, child = name.rpartition(".")
            if child in vars(sys.modules.get(parent, NS())):
                monkeypatch.delattr(sys.modules[parent], child)
            monkeypatch.delitem(sys.modules, name)
    from fontlabapp.core import scripting
    import fontlabapp.kerning.batch as batch

    state = NS(package=None, notified=[], updates=0, qt=qt)

    def notified(*args):
        # An empty notification only stops the autosave (fl#8771); it is no history step.
        if args != ("Read kerning", []):
            state.notified.append(args)

    def update():
        state.updates += 1

    native = NS(
        flWorkspace=NS(instance=lambda: NS(currentPackage=state.package)),
        flItems=NS(notifyChangesApplied=notified),
        fl=NS(font=None),
        UpdateAll=update,
    )
    monkeypatch.setattr(scripting, "_native", lambda _name: native)
    monkeypatch.setattr(batch, "_native", lambda _name: native)

    def open_studio(name="kerning_batch"):
        studio = importlib.import_module("fontlabapp.studios." + name)
        shell = studio.show(
            package=lambda: state.package,
            font=lambda: {},
            preview=lambda *_args: None,
            consolidated=True,
        )
        qt.owned.append(shell)
        tool = shell.kerning_tool
        panels = {
            view.__self__.__class__.__name__: view.__self__ for view in tool.views
        }
        return NS(shell=shell, tool=tool, panels=panels)

    state.open = open_studio
    yield state
    try:
        next(fixture)
    except StopIteration:
        pass
    sys.modules.pop(TEXT_FIELD, None)
    for name in tuple(sys.modules):
        if name.startswith("fontlabapp.studios."):
            monkeypatch.delitem(sys.modules, name, raising=False)


def rows(panel):
    """Actual model rows, in source-plan order before the user changes sorting."""
    return [[row.glyph_name, *map(str, row.values)] for row in panel.grid.rows]


def bar_button(panel):
    """Open ``panel`` in its Kerning Batch window as a user does; return the Apply button of the bar."""
    shell = panel.tool.shell
    for index in range(shell.tabs.count()):
        page = shell.tabs.widget(index)._owner_ref()
        owners = getattr(page, "owners", [page])
        if any(owner is panel.page for owner in owners):
            shell.tabs.setCurrentIndex(index)
            if len(owners) > 1:
                page.selectors[0].setCurrentIndex(owners.index(panel.page))
    assert panel.active() and shell.apply_button.text() == panel.ACTION
    return shell.apply_button
