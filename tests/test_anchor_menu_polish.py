# this_file: tests/test_anchor_menu_polish.py
"""Check displayed copy values and source lookup on the actual From glyph panel."""

import pytest
from test_issue122_S5 import anchor_world, studio_host  # noqa: F401


@pytest.mark.parametrize(
    "point,expected", [(None, "removed"), ((0, 0), "0, 0"), ((-17, 688), "-17, 688")]
)
def test_format_preserves_existing_integer_point_and_removal_text(
    world, point, expected
):
    from fontlabapp.studios.anchor_transfer import transfer

    world.glyph("source", anchors={"Light": [("top", *point)] if point else []})
    world.glyph("target", anchors={"Light": [("top", 10, 10)]})
    rows = transfer.copy_changes(
        world.layer("source"), world.layer("target"), False, True
    )
    assert rows[0].new == expected


@pytest.mark.parametrize(
    "name,has_package", [("", True), ("  ", True), ("n", False), (" n ", True)]
)
def test_source_lookup_preserves_optional_result_and_exact_native_object(
    world, name, has_package, monkeypatch
):
    glyph = world.glyph("n")
    world.no_font = not has_package
    panel = world.panel("FromGlyphPanel")
    panel.source.setText(name)
    calls = []
    monkeypatch.setattr(
        world.package, "findName", lambda value: calls.append(value) or glyph
    )
    result = panel.source_glyph()
    assert result is (glyph if has_package and name.strip() else None)
    assert calls == ([name.strip()] if has_package and name.strip() else [])
