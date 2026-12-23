# this_file: tests/test_anchor_menu_polish.py
"""Check exact helper typing without adding native annotation lookups."""

import ast
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from test_anchor_copy import copying  # noqa: F401
from test_components import components  # noqa: F401
from test_guides import guides  # noqa: F401
from test_masters import masters  # noqa: F401

MENU = Path(__file__).parents[1] / "Scripts/Anchors/Copy Anchors From Glyph.py"


def test_helpers_explain_their_exact_existing_runtime_types():
    tree = ast.parse(MENU.read_text(), feature_version=(3, 11))
    fmt = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "fmt"
    )
    owner = next(
        node
        for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "CopyAnchors"
    )
    source = next(
        node
        for node in owner.body
        if isinstance(node, ast.FunctionDef) and node.name == "source_glyph"
    )
    assert ast.unparse(fmt.args.args[0].annotation) == "tuple[int, int] | None"
    assert ast.unparse(fmt.returns) == "str"
    assert ast.literal_eval(source.returns) == "fontlab.flGlyph | None"
    assert ast.get_docstring(fmt) and ast.get_docstring(source)


@pytest.mark.parametrize(
    "point,expected", [(None, "removed"), ((0, 0), "0, 0"), ((-17, 688), "-17, 688")]
)
def test_format_preserves_existing_integer_point_and_removal_text(
    copying,
    point,
    expected,  # noqa: F811
):
    menu = copying.menu()
    assert menu.fmt(point) == expected
    assert (
        menu.CopyAnchors.source_glyph.__annotations__["return"]
        == "fontlab.flGlyph | None"
    )


@pytest.mark.parametrize(
    "name,has_package", [("", True), ("  ", True), ("n", False), (" n ", True)]
)
def test_source_lookup_preserves_optional_result_and_exact_native_object(
    copying,
    name,
    has_package,  # noqa: F811
):
    menu = copying.menu()
    calls = []
    glyph = object()
    package = (
        NS(findName=lambda value: calls.append(value) or glyph) if has_package else None
    )
    panel = NS(package=package, source=NS(text=name))
    result = menu.CopyAnchors.source_glyph(panel)
    assert result is (glyph if has_package and name.strip() else None)
    assert calls == ([name.strip()] if has_package and name.strip() else [])
