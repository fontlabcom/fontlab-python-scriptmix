# this_file: tests/test_crossfont_anchors_menu.py
"""Keep the cross-font implementation credit and licence after moving to Anchor Transfer."""

from pathlib import Path


def test_notice_preserves_attribution():
    notice = (Path(__file__).resolve().parents[1] / "NOTICE").read_text()
    assert "Mozilla Public License Version 2.0" in notice
    assert "TR-CopyAnchors 2.3 workflow, copyright Vassil Kateliev" in notice
