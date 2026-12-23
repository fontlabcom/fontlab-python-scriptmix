# this_file: tests/test_literal_node_actions.py
"""Distinct original actions execute the real App policy/native-shaped pipeline."""

import importlib
import importlib.util
from pathlib import Path
from typing import Literal

import pytest
from conftest import resolve_app_sources

CASES = (
    (
        "Duplicate Nodes All Foreground Layers",
        "all",
        1,
    ),
    (
        "Duplicate Nodes Current Layer",
        "current",
        1,
    ),
    (
        "Duplicate Nodes with Two Handles",
        "handles",
        3,
    ),
)


def load_menu(title):
    from types import SimpleNamespace
    from fontlabapp.studios.node_editor import duplicate_selected_nodes

    mode = next(case[1] for case in CASES if case[0] == title)
    return SimpleNamespace(main=lambda: duplicate_selected_nodes(mode))


@pytest.fixture(name="boundary")
def boundary(monkeypatch):
    source = resolve_app_sources()
    root = (
        source.parents[1]
        if source.parent.name == "src"
        else Path(__file__).resolve().parents[2] / "fontlab-fontlabapp"
    )
    path = root / "tests/test_node_duplicator_native.py"
    spec = importlib.util.spec_from_file_location("owned_node_fixtures", path)
    fixtures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    api = importlib.import_module("fontlabapp.contours.nodes.duplicator.native")
    capture = importlib.import_module("fontlabapp.contours.nodes.duplicator._capture")

    def prepare(mode):
        owned, native, qt, notifications, contour, provider, selected = fixtures.host(
            mode
        )
        monkeypatch.setattr(
            api, "_native", lambda name: native if name == "fontlab" else qt
        )

        def selected_layers(deadline: float, *, editing: Literal["outline"]):
            assert editing == "outline"
            return provider(deadline)

        monkeypatch.setattr(capture, "selected_layers", selected_layers)
        return owned, native, qt, notifications, contour, selected

    prepare.host = fixtures.host
    return prepare


@pytest.mark.parametrize("title,mode,count", CASES)
def test_action_when_run_then_actual_profile_preserves_target_node_copy_data(
    boundary, title, mode, count
):
    owned, native, qt, notifications, contour, selected = boundary(mode)
    original = contour.nodes()[0]
    result = load_menu(title).main()
    assert result["profile"] == mode and result["inserted"] == count
    assert len(contour.nodes()) == count + 1 and len(notifications) == 1
    assert contour.nodes()[0] is original and original.nodeState == 0x1029
    copied = contour.nodes()[-1]
    assert copied.name == "n" and copied.getProperty("corner_smooth") == 0.375
    assert copied.getProperty("hoi_point_id") == "exact"
    assert (copied.position.x(), copied.position.y()) == (0.125, 0.375)
    assert [node.nodeState & 7 for node in contour.nodes()] == (
        [1, 4, 4, 1] if mode == "handles" else [1, 1]
    )
    assert result["native_acceptance"] is False


@pytest.mark.parametrize("title,mode,count", CASES)
def test_action_when_selection_is_empty_then_refuses_without_history(
    boundary, title, mode, count
):
    owned, native, qt, notifications, contour, selected = boundary(mode)
    selected.occurrences = ()
    with pytest.raises(ValueError, match="Select a glyph layer"):
        load_menu(title).main()
    assert len(contour.nodes()) == 1 and not notifications


@pytest.mark.parametrize("title,mode,count", CASES)
def test_action_when_old_rescued_adapter_lacks_guarded_entrypoint_then_never_calls_it(
    monkeypatch, title, mode, count
):
    api = importlib.import_module("fontlabapp.contours.nodes.duplicator.native")
    monkeypatch.delattr(api, "duplicate_selected_nodes")
    monkeypatch.setattr(
        api, "execute", lambda *args: pytest.fail("Do not call stale guards")
    )
    with pytest.raises(AttributeError, match="duplicate_selected_nodes"):
        load_menu(title).main()


@pytest.mark.parametrize("title,mode,count", CASES)
def test_menu_file_when_executed_as_main_then_runs_actual_owned_operation(
    boundary, title, mode, count
):
    owned, native, qt, notifications, contour, selected = boundary(mode)
    load_menu(title).main()
    assert len(contour.nodes()) == count + 1 and len(notifications) == 1
