# this_file: tests/_vfj.py
"""Serve the stored glyph VFJ of the FontLab fakes.

FontLab exports every component as an element of its layer. The Python shape
cannot tell the user's lock (``contentLocked`` is True for every component), so
the commands read it from this export. As in FontLab, a component can stand in the
element or inside ``elementData``; data that was written before is only its ``id``.
"""

import importlib


class Stored:
    """Component facts keyed by ``(glyph, layer, base)``, and the exports made."""

    def __init__(self):
        self.attached, self.locked = set(), set()
        self.unreadable, self.mismatched = set(), set()
        self.calls = []

    def data(self, package, glyph):
        name = str(glyph.name)
        self.calls.append(name)
        if name in self.unreadable:
            return {}
        layers = [
            {
                "name": str(layer.name),
                "elements": [self._element(name, layer, s) for s in layer.shapes],
            }
            for layer in glyph.layers
        ]
        if name in self.mismatched:
            for layer in layers:
                layer["elements"].append({})
        return {"layers": layers}

    def _element(self, glyph, layer, shape):
        if not shape.isComponent:
            return {"elementData": {}}
        base = str(shape.shapeData.componentGlyph)
        key = glyph, str(layer.name), base
        component = {"glyphName": base}
        if key in self.attached:
            component["attached"] = True
        element = {"component": component}
        if len(base) % 2:  # FontLab uses this form for shared or named data
            element = {"elementData": element}
        if key in self.locked:
            element["locked"] = True
        return element


def serve_vfj(monkeypatch):
    """Replace the glyph export of the loaded App with the fakes' own data."""
    stored = Stored()
    creation = importlib.import_module("fontlabapp.components.creation")
    monkeypatch.setattr(creation, "_glyph_data", stored.data)
    return stored
