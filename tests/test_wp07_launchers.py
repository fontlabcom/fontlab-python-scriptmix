# this_file: tests/test_wp07_launchers.py
"""The identity and feature studio menus reach the tabbed App tools lazily."""

import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
STUDIOS = {
    "Scripts/Features/Feature Authoring.py": "feature_authoring",
    "Scripts/Features/Feature Explorer.py": "feature_explorer",
    "Scripts/Features/Nastaliq Connections.py": "nastaliq_connections",
    "Scripts/Font Info/Font Identity.py": "font_identity",
    "Scripts/Font Info/Encoding and Order.py": "encoding_order",
    "Scripts/Names/Glyph Identity.py": "glyph_identity",
    "Scripts/Names/Glyph Labels.py": "glyph_labels",
    "Scripts/Names/Glyph Browser.py": "glyph_browser",
    "Scripts/Names/Character Consistency.py": "character_consistency",
}


@pytest.mark.parametrize("path,studio", STUDIOS.items())
def test_menu_when_imported_then_lazy_and_when_run_then_exact_tab(
    monkeypatch, path, studio
):
    calls = []

    def show(**kwargs):
        calls.append(kwargs)
        return "owner"

    monkeypatch.setitem(
        sys.modules, "fly.ap.studios." + studio + ".app", SimpleNamespace(show=show)
    )
    module = runpy.run_path(str(ROOT / path))
    assert calls == []
    assert module["main"]() == "owner"
    runpy.run_path(str(ROOT / path), run_name="__main__")
    assert calls == [{}] * 2
