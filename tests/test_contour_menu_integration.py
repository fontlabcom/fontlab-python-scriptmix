# this_file: tests/test_contour_menu_integration.py
"""Preserve attribution for contour selection adaptations."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_contour_notice_points_to_existing_complete_apache_terms():
    notice = (
        (ROOT / "NOTICE")
        .read_text()
        .split("Pedro Arilla contour selection adaptations", 1)[1]
    )
    assert "complete terms in LICENSE." in notice
    terms = (ROOT / "LICENSE").read_text()
    assert "Apache License" in terms and "Version 2.0, January 2004" in terms
    assert "END OF TERMS AND CONDITIONS" in terms
