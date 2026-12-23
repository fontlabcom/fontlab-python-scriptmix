# this_file: tests/test_crossfont_anchors_menu.py
"""Check the Fly entry point and MPL notice."""

import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MENU = ROOT / "Scripts/Anchors/Copy Anchors Between Fonts.py"


def test_crossfont_anchor_menu_calls_actual_lazy_fly_facade(monkeypatch):
    import fontlabapp.anchors.crossfont.model as api

    calls = []
    monkeypatch.setattr(api, "show", lambda: calls.append("complete dialog") or "owned")
    namespace = runpy.run_path(str(MENU))
    assert (
        calls == [] and namespace["main"]() == "owned" and calls == ["complete dialog"]
    )
    runpy.run_path(str(MENU), run_name="__main__")
    assert calls == ["complete dialog", "complete dialog"]


def test_notice_preserves_attribution():
    assert "Mozilla Public License Version 2.0" in (ROOT / "NOTICE").read_text()
