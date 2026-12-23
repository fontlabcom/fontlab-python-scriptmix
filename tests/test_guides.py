# this_file: tests/test_guides.py
# SPDX-License-Identifier: Apache-2.0
"""Drive Guide Studio's Create tab through real offscreen widgets and writers."""

from types import SimpleNamespace as NS

import pytest
from _wp03_studio_support import studio_host  # noqa: F401
from test_guide_rewrite import rewrite as guides  # noqa: F401


def create_tab(env, mode):
    shell = env.shell
    shell.tabs.setCurrentIndex(2)
    tab = shell.children[2]
    tab.kind.setCurrentText(mode)
    assert tab.kind.currentText() == mode
    return tab


@pytest.mark.parametrize("mode", ["Named guide", "Grid", "Metric reference lines"])
def test_create_without_font_keeps_diagnosis_and_close(guides, mode):  # noqa: F811
    guides.host.package = None
    tab = create_tab(guides, mode)
    shell = guides.shell
    assert tab.accepted is None and "font" in shell.status.text().lower()
    assert not shell.apply_button.isEnabled() and shell.close_button.isEnabled()
    shell.close_button.click()
    assert shell.closed and tab.closed and not tab.connections


def test_font_guides_complete_scope_name_position_and_plan_controls(guides):  # noqa: F811
    tab = create_tab(guides, "Named guide")
    assert tab.font_guides.isReadOnly()
    assert tab.font_guides.text() == "Overshoot, (unnamed)"
    assert (tab.position.minimum(), tab.position.maximum()) == (-5000, 5000)
    assert [tab.direction.itemText(i) for i in range(2)] == ["Horizontal", "Vertical"]
    assert not guides.shell.apply_button.isEnabled()
    tab.guide_name.setText("Owned guide")
    tab.position.setValue(432)
    assert guides.shell.apply_button.isEnabled()
    assert tab.run().rows == [
        (f"{name} · Bold", "Owned guide", "Add", 0, 432, 0) for name in ("H", "O", "n")
    ]
    assert tab.table.rowCount() == 3
    tab.scope.all_box.setChecked(True)
    assert tab.table.rowCount() == 6
    tab.direction.setCurrentIndex(1)
    assert tab.run().rows == [
        (f"{name} · {master}", "Owned guide", "Add", 432, 0, 90)
        for name in ("H", "O", "n")
        for master in ("Bold", "Light")
    ]


def test_font_guides_stale_selection_refuses_before_any_writer(guides, monkeypatch):  # noqa: F811
    tab = create_tab(guides, "Named guide")
    tab.guide_name.setText("Owned guide")
    assert not guides.shell.apply_button.isEnabled()
    tab.guide_name.editingFinished.emit()
    assert guides.shell.apply_button.isEnabled()
    calls = []
    monkeypatch.setattr(guides.api, "add_guides", lambda *a: calls.append(a))
    guides.selected.clear()
    guides.shell.apply_button.click()
    assert not calls and not guides.history and tab.accepted is None
    assert not guides.shell.apply_button.isEnabled()
    assert "changed" in guides.shell.status.text()
    assert not tab.font_guides.text()


def test_metric_change_after_preview_refuses_and_refresh_uses_new_height(
    guides, monkeypatch  # noqa: F811
):
    import fontlab

    heights = {"Bold": 820, "Light": 800}
    monkeypatch.setattr(
        fontlab,
        "FontMetrics",
        lambda p, m: NS(
            xHeight=500, capsHeight=700, descender=-200, ascender=heights[m]
        ),
    )
    tab = create_tab(guides, "Metric reference lines")
    for label, box in tab.metric_checks.items():
        box.setChecked(label == "Ascender")
    tab.scope.all_box.setChecked(True)
    tab.offset.setValue(-17)
    assert guides.shell.apply_button.isEnabled()
    heights["Light"] += 1
    guides.shell.apply_button.click()
    assert not guides.history and not guides.shell.apply_button.isEnabled()
    guides.shell.preview_button.click()
    guides.shell.apply_button.click()
    assert len(guides.history) == 1
    for layers in guides.layers.values():
        for master, layer in layers.items():
            assert guides.api.guide_record(layer.guidelines[0]) == (
                0,
                heights[master] - 17,
                0,
                "Ascender",
            )


@pytest.mark.parametrize(
    "mode,title,count",
    [
        ("Named guide", "Font Guides Panel", 6),
        ("Grid", "Grid Generator", 36),
        ("Metric reference lines", "Metric Reference Lines", 6),
    ],
)
def test_complete_guide_controls_apply_real_backend_and_second_apply_is_exact_noop(
    guides, mode, title, count  # noqa: F811
):
    from PySide6.QtGui import QPainterPath, QTransform

    if mode == "Grid":
        path = QPainterPath()
        path.addRect(10, 0, 120, 400)
        guides.layers["H"]["Bold"].shapes.append(
            NS(
                isComponent=False,
                contours=[],
                getContours=list,
                closedPath=path,
                openedPath=None,
                transform=QTransform(),
            )
        )
    tab = create_tab(guides, mode)
    shell = guides.shell
    assert not tab.scope.all_box.isChecked()
    assert tab.scope.names() == ["Bold"]
    assert len(tab.scope.all_names()) == 2
    if mode == "Named guide":
        tab.guide_name.setText("Owned guide")
        tab.position.setValue(432)
    elif mode == "Grid":
        assert [tab.lines.itemText(i) for i in range(3)] == [
            "Horizontal and vertical",
            "Horizontal",
            "Vertical",
        ]
        assert [(spin.minimum(), spin.maximum()) for spin in tab.numbers] == [
            (-5000, 5000),
            (1, 5000),
            (1, 100),
        ]
        for spin, value in zip(tab.numbers, (11, 80, 3), strict=True):
            spin.setValue(value)
        assert tab.grid_preview.path.boundingRect() == path.boundingRect()
        assert tab.grid_preview.frame == (-200, 800)
        assert tab.grid_preview.advance == 200
    else:
        assert list(tab.metric_checks) == [
            "Baseline",
            "x-height",
            "Cap height",
            "Ascender",
            "Descender",
        ]
        assert (tab.offset.minimum(), tab.offset.maximum()) == (-2000, 2000)
        for label, check in tab.metric_checks.items():
            check.setChecked(label == "Baseline")
        tab.offset.setValue(17)
    tab.scope.all_box.setChecked(True)
    assert shell.apply_button.isEnabled(), shell.status.text()
    assert tab.table.rowCount() == count
    shell.apply_button.click()
    assert shell.status.text() == f"Added {count} guides on 6 layers."
    assert [label for label, _ in guides.history] == [title]
    assert not shell.apply_button.isEnabled()

    def records():
        return [
            [guides.api.guide_record(g) for g in layer.guidelines]
            for rows in guides.layers.values()
            for layer in rows.values()
        ]

    snapshot = records()
    assert len(snapshot) == 6 and all(len(row) == count // 6 for row in snapshot)
    assert not tab.run().jobs
    tab.apply()
    assert len(guides.history) == 1
    assert records() == snapshot


def test_grid_failed_error_hook_still_clears_native_paths_and_releases_painter(
    guides, monkeypatch  # noqa: F811
):
    from fontlabapp.proof.inspect.views import QtGui

    tab = create_tab(guides, "Grid")
    view = tab.grid_preview
    assert (
        view.path is not None and view.records and guides.shell.apply_button.isEnabled()
    )
    ended = []
    painter = NS(isActive=lambda: False, end=lambda: ended.append(True) or True)
    monkeypatch.setattr(QtGui, "QPainter", lambda owner: painter)

    def failed_hook(text):
        raise RuntimeError("owned error hook fault")

    view.on_error = failed_hook
    view.paintEvent(None)
    assert ended == [True]
    assert tab.accepted is None and view.path is None and not view.records
    assert not guides.shell.apply_button.isEnabled()
    assert "owned error hook fault" in view.paint_error
    assert "owned error hook fault" in guides.shell.status.text()
