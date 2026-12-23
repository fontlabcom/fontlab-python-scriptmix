# this_file: tests/test_common_glyphs_menu.py
"""Coverage and real GlyphData mappings never disguise unknown fallback."""

from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest
from fontlabapp.glyphs.identity_tools.character_consistency.common import metadata


def test_coverage_routes_complete_report_and_contains_refusals(
    monkeypatch, offscreen_panel
):
    from fontlabapp.glyphs.common import controller
    from fontlabapp.glyphs.identity_tools.character_consistency import common
    from fontlabapp.glyphs.identity_tools.character_consistency.character_set_compare import (
        CharsetCompare,
    )

    show = Mock()
    monkeypatch.setattr(controller, "show", show)
    tab = NS(status=Mock())
    CharsetCompare.show_common(tab)
    show.assert_called_once_with(common.metadata)
    for error in (
        ValueError("Open fonts"),
        RuntimeError("held native writer"),
        TimeoutError("deadline"),
    ):
        show.side_effect = error
        CharsetCompare.show_common(tab)
        tab.status.setText.assert_called_with(f"Common Glyphs: {error}")


@pytest.mark.parametrize(
    "name,production,status",
    [
        ("A", "A", "database"),
        ("A-cy", "uni0410", "database"),
        ("afii10017", "uni0410", "database"),
        ("fi", "fi", "database"),
        ("A-cy.alt", "uni0410.alt", "derived"),
        ("f_i", "f_i", "derived"),
        ("a_idotaccent", "a_i.loclTRK", "derived"),
        ("idotaccent.alt", "i.loclTRK.alt", "derived"),
        ("A-cy_a", "uni04100061", "derived"),
        ("_helper", None, "unknown"),
        ("unknown_custom_thing", None, "unknown"),
    ],
)
def test_actual_public_glyphdata_field_and_explicit_unknown_mapping(
    name, production, status
):
    calls = []
    record = metadata(name, checkpoint=lambda: calls.append(1))
    assert (record.name, record.status) == (production, status), (
        "Use verified production metadata; never silent stored-name fallback"
    )
    assert len(calls) >= 3, "Propagate budget through metadata lookup"


@pytest.mark.parametrize("name", ["idotaccent_a", "a_idotaccent_a", "idotaccent_a.alt"])
def test_nonfinal_dotted_component_when_glyphdata_punts_then_unknown(name):
    from glyphsLib import glyphdata

    assert glyphdata.get_glyph("idotaccent").production_name == "i.loclTRK"
    assert glyphdata.get_glyph(name).production_name == name, (
        "Real GlyphData deliberately sanitizes this invalid nonfinal-dot derivation"
    )
    record = metadata(name, checkpoint=lambda: None)
    assert (record.name, record.status) == (None, "unknown"), (
        "Known components do not prove conversion when GlyphData takes its fallback"
    )


@pytest.mark.parametrize(
    "name,fallback",
    [("CR_a", "CR_a"), ("descender-cy_a", "descendercy_a"), ("CR.alt", "CR.alt")],
)
def test_known_name_without_semantic_production_when_glyphdata_punts_then_unknown(
    name, fallback
):
    from glyphsLib import glyphdata

    assert glyphdata.get_glyph(name).production_name == fallback
    record = metadata(name, checkpoint=lambda: None)
    assert (record.name, record.status) == (None, "unknown"), (
        "A known component without a production entry or AGL meaning still falls back"
    )


def test_metadata_cancellation_and_dependency_failure_remain_explicit(monkeypatch):

    def cancel():
        raise InterruptedError("cancelled")

    with pytest.raises(InterruptedError):
        metadata("A", checkpoint=cancel)
    from glyphsLib import glyphdata

    monkeypatch.setattr(
        glyphdata, "get_glyph", Mock(side_effect=RuntimeError("metadata read failed"))
    )
    with pytest.raises(RuntimeError, match="metadata read failed"):
        metadata("A", checkpoint=lambda: None)
