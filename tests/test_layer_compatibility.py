# this_file: tests/test_layer_compatibility.py
"""Run only first-party menu/core code; source originals remain read-only."""

import importlib.util
import sys

from conftest import resolve_app_sources


def test_actual_core_when_later_path_differs_after_anchors_then_full_report(
    monkeypatch,
):
    p = (
        resolve_app_sources(("layer_compatibility",))
        / "masters/layers/compatibility/model.py"
    )
    spec = importlib.util.spec_from_file_location("owned_compatibility_core", p)
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, mod)
    spec.loader.exec_module(mod)
    layers = (
        mod.Layer("A", (("line",),), frozenset({"top"})),
        mod.Layer("B", (("line",),)),
        mod.Layer("C", (("curve",),)),
    )
    text = mod.render((mod.GlyphLayers("second", layers),))
    assert "anchors differ:" in text and "B has line" in text and "C has curve" in text
