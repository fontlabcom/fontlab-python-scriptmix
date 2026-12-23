# this_file: tests/_embedded_masks.py
"""FontLab 9.2 mask views share owner identity and metadata, but not shapes."""

from typing import Any


class MaskView:
    isGeometryView = isMaskLayer = isService = True
    isMasterLayer = autoLayer = False
    hasMask = hasEmbeddedMask = hasLegacyMask = False

    def __init__(self, owner: Any, shapes: list[Any]) -> None:
        self.ownerLayer = owner
        self.shapes = shapes

    def __getattr__(self, name: str) -> Any:
        return getattr(self.ownerLayer, name)

    def __eq__(self, other: object) -> bool:
        return self.id == getattr(other, "id", None)


def embed(glyph: Any, layer: Any, shapes: list[Any] | None = None) -> MaskView:
    """Attach an embedded mask to an existing test layer, preserving legacy masks."""
    view = MaskView(layer, [object()] if shapes is None else shapes)
    old_mask = layer.getMaskLayer
    remove = getattr(glyph, "removeLayer", None)
    layer.hasLegacyMask = old_mask(False) is not None
    layer.hasEmbeddedMask = bool(view.shapes)

    def clear() -> None:
        view.shapes.clear()
        layer.hasEmbeddedMask = False

    def remove_layer(target: Any) -> None:
        if not isinstance(target, MaskView):
            remove(target)

    layer.getMaskLayer = (
        lambda create: view if view.shapes or create else old_mask(False)
    )
    layer.clearMask = clear
    glyph.removeLayer = remove_layer
    return view
