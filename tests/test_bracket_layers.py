# this_file: tests/test_bracket_layers.py
"""Preserve attribution for both bracket-layer actions in Component Audit."""

from pathlib import Path


def test_notice_preserves_attribution():
    notice = (Path(__file__).resolve().parents[1] / "NOTICE").read_text()
    assert "Fernando Díaz" in notice and "Reset Type Studio" in notice
    assert "Bracket Layers/Report Glyphs containing BL.py" in notice
    assert "Bracket Layers/New Tab with Glyphs containing BL.py" in notice
