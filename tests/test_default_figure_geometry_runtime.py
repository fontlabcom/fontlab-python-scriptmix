# this_file: tests/test_default_figure_geometry_runtime.py
"""Offscreen Derived Glyphs dismissal preserves family and ignores old panel geometry."""

# ruff: noqa: F811
import pytest
from test_issue122_G2 import components, components_world, derived, studio_host  # noqa: F401


@pytest.mark.parametrize("route", ["window", "button", "owner"])
@pytest.mark.parametrize("geometry", [b"invalid", b""])
def test_dismissal_releases_tab_and_preserves_owned_ini(
    tmp_path, derived, studio_host, route, geometry
):
    qt = studio_host.qt
    core = qt.QtCore
    path = str(tmp_path / "figures.ini")
    settings = core.QSettings(path, core.QSettings.IniFormat)
    settings.setValue("optionFigures", 2)
    settings.setValue("unrelated", "keep")
    settings.setValue("geometry", core.QByteArray(geometry))
    settings.sync()
    for _ in range(2):
        panel = derived(
            settings=core.QSettings(path, core.QSettings.IniFormat), bind=True
        )
        shell = panel.tool.shell
        shell.tabs.setCurrentWidget(panel.widget)
        shell.show()
        qt.app.processEvents()
        assert panel.figure_family.currentIndex() == 2
        assert not panel.replace_contours.isChecked()
        assert not shell.widget.isModal()
        removed = []
        panel.widget.destroyed.connect(
            lambda *args, removed=removed: removed.append(True)
        )
        shell.widget.resize(630, 400)
        panel.replace_contours.setChecked(True)
        if route == "window":
            shell.widget.close()
        elif route == "button":
            shell.close_button.click()
        else:
            shell.close()
        shell.close()
        assert shell.closed and not shell.connections and panel.grid.closed
        core.QCoreApplication.sendPostedEvents(None, core.QEvent.DeferredDelete)
        assert removed
    settings.sync()
    assert settings.value("unrelated") == "keep"
    assert bytes(settings.value("geometry")) == geometry
