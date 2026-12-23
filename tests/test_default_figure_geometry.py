# this_file: tests/test_default_figure_geometry.py
"""Only the studio shell owns geometry. The figures tab leaves legacy settings alone."""

# ruff: noqa: F811
import pytest
from _figure_settings_support import Settings
from test_issue122_G2 import components, components_world, derived, studio_host  # noqa: F401


@pytest.mark.parametrize("legacy", [b"owned", b"invalid"])
def test_tab_when_reopened_then_family_restores_without_touching_geometry(
    components, derived, legacy
):
    original = {"optionFigures": 3, "geometry": legacy, "unrelated": "keep"}
    store = Settings(original.copy())
    for _ in range(2):
        panel = derived(settings=store)
        assert panel.figure_family.currentIndex() == 3
        assert not panel.replace_contours.isChecked()
        panel.tool.shell.close()
        assert panel.grid.closed and not panel.tool.shell.connections
    assert not store.writes and store.data == original
    assert not components.notifications()


@pytest.mark.parametrize(
    "stage", ["saveGeometry", "readonly", "setValue", "sync", "status"]
)
def test_tab_when_settings_fail_then_shell_still_closes(
    components, derived, monkeypatch, stage
):
    store = Settings()
    panel = derived(settings=store)
    shell = panel.tool.shell

    def fail(*args):
        raise RuntimeError("geometry unavailable")

    if stage == "readonly":
        store.writable = False
    elif stage == "status":
        store.error = 1
    else:
        monkeypatch.setattr(
            shell.widget if stage == "saveGeometry" else store, stage, fail
        )
    shell.close()
    assert shell.closed and panel.grid.closed and not shell.connections
    assert not store.writes and not components.notifications()
