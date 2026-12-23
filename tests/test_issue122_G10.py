# this_file: tests/test_issue122_G10.py
# SPDX-License-Identifier: Apache-2.0
"""Preserve public imports and both MasterBlaster and CommonGlyphs credits."""

import ast
from pathlib import Path

from conftest import app_names_used, check_real_app_names

ROOT = Path(__file__).resolve().parents[1]
MENUS = (
    ROOT / "Scripts/Proof/Proof Studio.py",
    ROOT / "Scripts/Names/Character Consistency.py",
)


def test_real_app_imports_use_installed_distribution() -> None:
    check_real_app_names(app_names_used(MENUS))


def test_both_original_credits_are_retained() -> None:
    notice = (ROOT / "NOTICE").read_text()
    assert "Luke Prowse" in notice and "MIT" in notice
    assert "MasterBlaster/MasterBlaster.py" in notice and "CommonGlyphs.py" in notice


def test_public_files_are_python311_and_do_not_directly_write_history() -> None:
    for path in MENUS:
        text = path.read_text()
        ast.parse(text, feature_version=(3, 11))
        assert not any(
            word in text.lower()
            for word in ("archived", "unresolved", "issue 122", "batch g10")
        ), "Public language only"
        assert not any(
            word in text
            for word in (
                "notifyChangesApplied",
                "initHistoryState",
                "set_glyph",
                "UpdateAll",
            )
        ), "Read-only tools must not write history"


def test_scripts_use_only_public_app_attributes() -> None:
    used = app_names_used(MENUS)
    assert all(
        not part.startswith("_") for module in used for part in module.split(".")
    ), used
    assert all(not name.startswith("_") for names in used.values() for name in names), (
        "Keep App implementation details behind public helpers"
    )


def test_explicit_fly_app_paths_have_no_private_names() -> None:
    """Also catch full fly.ap.module._member paths without import aliases."""
    for path in MENUS:
        for node in ast.walk(ast.parse(path.read_text())):
            if not isinstance(node, ast.Attribute):
                continue
            parts = []
            current = node
            while isinstance(current, ast.Attribute):
                parts.insert(0, current.attr)
                current = current.value
            if (
                isinstance(current, ast.Name)
                and current.id == "fly"
                and parts[0] == "ap"
            ):
                assert all(not part.startswith("_") for part in parts), (path, parts)
