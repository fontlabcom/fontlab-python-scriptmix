# this_file: tests/test_portability.py
"""Regression coverage for dependency resolution before module replacement."""

import sys
from types import SimpleNamespace

import pytest
from conftest import app_source_path, resolve_app_sources


def test_installed_sources_resolve_with_module_double(monkeypatch):
    monkeypatch.delenv("SCRIPTMIX_APP_SOURCE", raising=False)
    monkeypatch.setitem(sys.modules, "fontlabapp", SimpleNamespace())
    before = set(sys.modules)
    root = resolve_app_sources(required_helpers=("scripting",))
    assert (root / "core/scripting.py").is_file(), (
        "Installed helper must be real source"
    )
    assert not ({"fontlab", "PythonQt"} & (set(sys.modules) - before)), (
        "Resolution imported native binaries"
    )


def test_explicit_missing_source_refused(monkeypatch, tmp_path):
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(tmp_path))
    with pytest.raises(AssertionError, match="Missing App helper"):
        resolve_app_sources()


def test_explicit_source_override_used(monkeypatch, app_sources):
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(app_sources))
    assert resolve_app_sources() == app_sources, "Explicit source directory ignored"


def test_pre_kerning_source_tree_refused(monkeypatch, tmp_path):
    """A current baseline wheel alone cannot satisfy forthcoming panel helpers."""
    for name in (
        "scripting",
        "_font_info_dialog",
        "_features_dialog",
        "feature_code",
        "_names_dialog",
    ):
        path = app_source_path(tmp_path, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Existing helper\n")
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(tmp_path))
    with pytest.raises(AssertionError, match="_kerning_dialog"):
        resolve_app_sources()


def test_pre_editor_source_tree_refused(monkeypatch, tmp_path):
    """The previous inspected-Kerning helper set cannot satisfy editor scripts."""
    for name in (
        "scripting",
        "_font_info_dialog",
        "_features_dialog",
        "feature_code",
        "_names_dialog",
        "_kerning_dialog",
    ):
        path = app_source_path(tmp_path, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Previous helper\n")
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(tmp_path))
    with pytest.raises(AssertionError, match="kerning_edit"):
        resolve_app_sources()


def test_pre_selected_editor_helper_set_refused(monkeypatch, tmp_path):
    """A prior App wheel must not silently satisfy the forthcoming selected editors."""
    for name in (
        "scripting",
        "_font_info_dialog",
        "_features_dialog",
        "feature_code",
        "_names_dialog",
        "_kerning_dialog",
        "kerning_edit",
        "kerning_batch",
        "_kerning_edit_dialog",
        "_kerning_value_dialog",
    ):
        path = app_source_path(tmp_path, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Previous helper\n")
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(tmp_path))
    with pytest.raises(AssertionError, match="kerning_selection"):
        resolve_app_sources()


def test_pre_proof_helper_set_refused(monkeypatch, tmp_path, app_sources):
    """App0.2.9 cannot silently satisfy forthcoming Proof helpers."""
    for path in app_sources.rglob("*.py"):
        if path not in {
            app_source_path(app_sources, name)
            for name in ("proof", "_proof_dialog", "_proof_views")
        }:
            target = tmp_path / path.relative_to(app_sources)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# Previous helper\n")
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(tmp_path))
    with pytest.raises(AssertionError, match="Missing App helper.*proof"):
        resolve_app_sources()


def test_pre_masters_helper_set_refused(monkeypatch, tmp_path, app_sources):
    """Released Proof helpers cannot silently satisfy the four new Masters tools."""
    for path in app_sources.rglob("*.py"):
        if path not in {
            app_source_path(app_sources, name)
            for name in ("masters", "_masters_dialog", "_masters_views")
        }:
            target = tmp_path / path.relative_to(app_sources)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# Previous helper\n")
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(tmp_path))
    with pytest.raises(AssertionError, match="Missing App helper.*masters"):
        resolve_app_sources()


def test_pre_inspector_helper_set_refused(monkeypatch, tmp_path, app_sources):
    """Released Masters helpers cannot silently satisfy the inspector menus."""
    for path in app_sources.rglob("*.py"):
        if path not in {
            app_source_path(app_sources, name)
            for name in ("inspectors", "_inspectors_dialog", "_inspectors_views")
        }:
            target = tmp_path / path.relative_to(app_sources)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# Previous helper\n")
    monkeypatch.setenv("SCRIPTMIX_APP_SOURCE", str(tmp_path))
    with pytest.raises(AssertionError, match="Missing App helper.*inspectors"):
        resolve_app_sources()
