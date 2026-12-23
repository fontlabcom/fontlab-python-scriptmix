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

    def addShape(self, shape: Any) -> Any:
        self.shapes.append(shape)
        self.ownerLayer.hasEmbeddedMask = True
        return shape

    def removeShape(self, shape: Any) -> None:
        if shape in self.shapes:
            self.shapes.remove(shape)
        self.ownerLayer.hasEmbeddedMask = bool(self.shapes)

    def clearMask(self) -> None:
        """A view has no mask of its own to clear."""
        return None

    def getMaskLayer(self, create: bool) -> Any:
        return self.ownerLayer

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

    def get_mask(create: bool) -> Any:
        if view.shapes:
            return view
        separate = old_mask(False)
        return view if create and separate is None else separate

    def clear() -> None:
        if view.shapes:
            view.shapes.clear()
            layer.hasEmbeddedMask = False
        elif (separate := old_mask(False)) is not None:
            glyph.removeLayer(separate)

    def remove_layer(target: Any) -> None:
        if not isinstance(target, MaskView):
            remove(target)
            layer.hasLegacyMask = old_mask(False) is not None

    layer.getMaskLayer = get_mask
    layer.clearMask = clear
    glyph.removeLayer = remove_layer
    return view
