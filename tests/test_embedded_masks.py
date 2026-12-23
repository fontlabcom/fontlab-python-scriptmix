# this_file: tests/test_embedded_masks.py
"""Exercise the Scriptmix mask double against FontLab 9.2 collection rules."""

from types import SimpleNamespace as NS

from _embedded_masks import embed


def test_empty_view_when_shapes_change_then_only_mask_changes() -> None:
    foreground = object()
    layer = NS(id=12, name="Light", autoLayer=True, shapes=[foreground])
    layer.getMaskLayer = lambda create: None
    glyph = NS(layers=[layer])
    glyph.removeLayer = glyph.layers.remove
    view = embed(glyph, layer, [])
    assert layer.getMaskLayer(False) is None and layer.getMaskLayer(True) is view
    assert view == layer and view.name == layer.name and not view.autoLayer
    assert view.getMaskLayer(False) is layer and view.getMaskLayer(True) is layer
    shape = object()
    assert view.addShape(shape) is shape
    assert layer.hasEmbeddedMask and layer.getMaskLayer(False) is view
    view.removeShape(foreground)
    view.clearMask()
    glyph.removeLayer(view)
    assert view.shapes == [shape] and glyph.layers == [layer]
    view.removeShape(shape)
    assert not layer.hasEmbeddedMask and layer.getMaskLayer(False) is None
    assert layer.shapes == [foreground]


def test_clear_when_both_forms_exist_then_embedded_first_and_separate_next() -> None:
    layer, separate = NS(id=1), NS(id=2)
    glyph = NS(layers=[layer, separate])
    glyph.removeLayer = glyph.layers.remove
    layer.getMaskLayer = lambda create: separate if separate in glyph.layers else None
    view = embed(glyph, layer)
    view.clearMask()
    assert layer.hasEmbeddedMask
    layer.clearMask()
    assert not layer.hasEmbeddedMask and layer.hasLegacyMask
    assert layer.getMaskLayer(True) is separate
    layer.clearMask()
    assert not layer.hasLegacyMask and glyph.layers == [layer]
    assert layer.getMaskLayer(False) is None
