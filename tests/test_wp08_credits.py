# this_file: tests/test_wp08_credits.py
"""WP08 candidate launchers name the real authors and licences of the originals they adapt."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "Scripts"
EXPECTED = {
    "Reports/Font Revision Comparison.py": (
        "Jens Kutilek",
        "MIT",
        "Copyright (c) 2017",
    ),
    "Reports/Geometry Audit.py": (
        "Simon Cozens",
        "Alex Slobzheninov",
        "Reza Bohloul",
        "independent implementation inspired by",
        "no code copied",
    ),
}


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_launcher_when_docstring_read_then_source_line_names_original_authors(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    source = next(line for line in text.splitlines() if line.startswith("Source:"))
    for needle in EXPECTED[name]:
        assert needle in source, (name, needle)
    assert "Original workflows" not in source


def test_font_audit_when_docstring_read_then_credits_line_names_original_authors():
    text = (ROOT / "Reports/Font Audit.py").read_text(encoding="utf-8")
    start = text.index("Credits:")
    credits = " ".join(text[start : text.index("See NOTICE", start)].split())
    for needle in (
        "FontLab App contributors (Apache-2.0)",
        "mekkablue",
        "(Apache-2.0)",
        "Simon Cozens",
        "(MIT)",
    ):
        assert needle in credits, needle


def test_notice_when_kutilek_adaptations_ship_then_upstream_mit_notice_is_retained():
    notice = (ROOT.parent / "NOTICE").read_text(encoding="utf-8")
    assert "Copyright (c) 2017 Jens Kutilek" in notice
    assert (
        "Permission is hereby granted, free of charge"
        in notice[notice.index("Jens Kutilek (Glyphs-Scripts)") :]
    )


def test_merged_report_credits_stay_in_notice():
    notice = " ".join((ROOT.parent / "NOTICE").read_text().split())
    for credit in (
        "Fernando Díaz & Reset Type Studio’s Master Node Compatibility Report (Apache-2.0, 2025)",
        "Simon Cozens’ Why You Not Compatible (MIT)",
        "Pedro Arilla’s Vertical Metrics Reporter (Apache-2.0)",
        "Open Contours App in Geometry Audit and Nodes Near Zones App in Vertical Metrics",
        "Glyph Names, Notes and Unicode/Casefolding Report.py",
        "Smallcaps/Check Smallcap Consistency.py",
    ):
        assert credit in notice
