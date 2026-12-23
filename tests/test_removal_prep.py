# this_file: tests/test_removal_prep.py
"""Absent external archives skip byte audits; partial restores still fail."""

from pathlib import Path

import pytest
from conftest import original_source

ROOT = Path(__file__).parents[1]
SOURCE = (
    "fontlab-python-examples/_old/part4/fontlab-samples/samples/report_empty_glyphs.py"
)


def test_original_source_when_external_archive_absent_then_clear_skip(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("FONTLAB_PRESERVED_ROOT", str(tmp_path))
    with pytest.raises(
        pytest.skip.Exception, match="External historical sources absent"
    ):
        original_source(ROOT, SOURCE)


def test_original_source_when_partial_archive_then_missing_file_fails(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("FONTLAB_PRESERVED_ROOT", str(tmp_path))
    (tmp_path / "rescued").mkdir()
    with pytest.raises(AssertionError, match="Missing requested original"):
        original_source(ROOT, SOURCE)


def test_original_source_when_external_file_exists_then_resolves_only_that_file(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("FONTLAB_PRESERVED_ROOT", str(tmp_path))
    target = tmp_path / "rescued/samples/report_empty_glyphs.py"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"owned audit fixture")
    assert original_source(ROOT, SOURCE) == target, (
        "The override must never fall back to a canonical checkout"
    )


def test_missing_uncovered_script_does_not_fall_back_to_git(tmp_path):
    from conftest import menu_bytes

    (tmp_path / "menu.toml").write_text("tool = []\n")
    with pytest.raises(FileNotFoundError):
        menu_bytes(tmp_path, "Scripts/Reports/Removed.py")
