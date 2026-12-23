# this_file: Scripts/Masters/Selection Layer Navigator.py
# SPDX-License-Identifier: Apache-2.0
# ruff: noqa: PLR0402 -- Fly submodules require explicit import aliases.
"""Selection Layer Navigator: compare layers across selected glyphs.
What: Show matching layers by name or step along one design axis.
Layer > Next (Alt+.) and Previous (Alt+,) move the active glyph only.
How: Layer order skips locked layers. An axis keeps other coordinates fixed.
Only the view changes. There is no Undo step.
Use: Select glyphs in a Glyph window, choose a mode and click Next or Previous.
In a Font window, choose an axis to switch masters.
Credit: Alex Slobzheninov, https://github.com/slobzheninov/Glyphs-Scripts,
Apache-2.0, copyright 2020 Alex Slobzheninov. Independent behaviour rewrite of
App/Next Layer in Selection.py, Previous Layer in Selection.py, Toggle Axis
1.py through Toggle Axis 4.py, Toggle Italic.py and ToggleAxis.py. No source
code, identifiers or comments were copied beyond public API names.
"""

from math import isfinite
from time import monotonic
from typing import Any

TITLE = "Selection Layer Navigator"
KEY = "masters_selection_layer_navigator"
SECONDS = 2.0
OPEN_FONT = "Open a font, then click Use current font."
SELECT_GLYPHS = "Select glyphs in a Glyph window, then click Previous or Next."


def ordered_target(names: list[str], current: str, step: int) -> str:
    """Choose a neighbour in native layer order; reject ambiguous names."""
    if step not in (-1, 1) or len(names) < 2 or len(set(names)) != len(names):
        raise ValueError("Need two distinct layer names and a direction of -1 or 1.")
    if current not in names:
        raise ValueError(f"Layer '{current}' has no eligible neighbour.")
    return names[(names.index(current) + step) % len(names)]


def axis_target(
    rows: list[tuple[str, tuple[float, ...]]], current: str, axis: int, step: int
) -> str:
    """Sort only locations on the same axis line; refuse coordinate ties."""
    values = dict(rows)
    if current not in values or len(values) != len(rows):
        raise ValueError(f"Layer '{current}' has no unique axis location.")
    origin = values[current]
    if not 0 <= axis < len(origin):
        raise ValueError("The requested axis is missing.")
    if any(len(v) != len(origin) or not all(map(isfinite, v)) for v in values.values()):
        raise ValueError("Axis locations must be complete and finite.")
    related = [
        (v[axis], n)
        for n, v in rows
        if all(v[i] == origin[i] for i in range(len(origin)) if i != axis)
    ]
    if len({v for v, _ in related}) != len(related):
        raise ValueError("Multiple layers share a location on this axis line.")
    return ordered_target([n for _, n in sorted(related)], current, step)


def axis_index(package: Any, mode: str) -> int:
    """Resolve font axis short names, or the first Italic/Slant tag."""
    for index, axis in enumerate(package.axes):
        if (mode == "italic" and str(axis.tag) in ("ital", "slnt")) or (
            mode != "italic" and str(axis.shortName) == mode
        ):
            return index
    raise ValueError("The requested axis is not in the current font.")


def body_layers(glyph: Any, *, skip_locked: bool = False) -> list[Any]:
    """Keep body layers; layer-order navigation also skips locked drawings."""
    return [
        layer
        for layer in glyph.layers
        if not (layer.isNull or layer.isMaskLayer or layer.isService)
        and not (skip_locked and layer.isLocked)
    ]


def positioned(package: Any, layers: list[Any]) -> list[tuple[str, tuple[float, ...]]]:
    """Use native layer positions; do not guess absent intermediate coordinates."""
    rows = []
    keys = [str(axis.shortName) for axis in package.axes]
    for layer in layers:
        name = str(layer.name)
        location = (
            package.location(name)
            if name in package.masters
            else layer.getMasterPosition()
        )
        if location is not None and all(key in location for key in keys):
            rows.append((name, tuple(float(location[key]) for key in keys)))
    return rows


def display_slot(selection: Any, occurrence: Any, target: str, deadline: float) -> None:
    """Change only the selected slot; verify context and read the result back."""
    import fly.ap.masters.layers.selection as layer_selection
    import fly.ap.qt.safe as qtsafe

    if layer_selection.document_context(deadline) != selection.context:
        raise ValueError("Document changed; select the glyphs again.")
    blocks = qtsafe.qt_list(selection.carriers[0].textBlocks)
    block = next((b for b in blocks if int(b.id) == occurrence.block_id), None)
    if block is None:
        raise ValueError("The selected text block changed.")
    info = block.getGlyphAt(occurrence.index)
    if info is None or int(info.glyph.id) != occurrence.glyph_id:
        raise ValueError("The selected glyph slot changed.")
    shown = str(info.symbol.layerName) or str(info.glyph.activeLayer.name)
    if shown != occurrence.layer_name or not (info.isSelected or info.isActive):
        raise ValueError("The selected layer or selection changed.")
    try:
        explicit = bool(str(info.symbol.layerName))
        if explicit:
            info.symbol.layerName = target
        else:
            occurrence.glyph.findLayer(target).setActive()
        block.changed()
        shown = (
            str(block.getGlyphAt(occurrence.index).symbol.layerName)
            if explicit
            else str(occurrence.glyph.updateActiveLayer(False).name)
        )
        if shown != target:
            raise RuntimeError("FontLab did not display the requested layer.")
    except (ValueError, RuntimeError, TimeoutError) as error:
        raise RuntimeError(
            f"{error} Display may have changed; choose a layer again."
        ) from error


def navigate(mode: str | None, step: int, expected_id: int | None) -> list[str]:
    """Plan from current data; keep individual refusals and continue the selection."""
    import fly.ap.core.scripting as scripting
    import fly.ap.masters.layers.selection as layer_selection
    import fly.ap.masters.switcher.model as master_switcher

    package = scripting.current_package()
    if package is None:
        raise ValueError(OPEN_FONT)
    if int(package.id) != expected_id:
        raise ValueError("The current font changed. Click Use current font.")
    deadline = monotonic() + SECONDS
    selection = layer_selection.capture(deadline)
    index = axis_index(package, mode) if mode is not None else None
    if selection.context[:2] != (int(package.id), str(package.master)):
        raise ValueError("The current font or master changed; try again.")
    if selection.context[2] == "font":
        if index is None:
            raise ValueError("Layer order needs a Glyph window.")
        try:
            rows = [
                (
                    str(name),
                    tuple(
                        float(package.location(name)[a.shortName]) for a in package.axes
                    ),
                )
                for name in package.masters
            ]
        except (KeyError, TypeError) as error:
            raise ValueError(
                "A font master has an incomplete axis location."
            ) from error
        target = axis_target(rows, str(package.master), index, step)
        try:
            master_switcher.switch(package, target)
            if str(package.master) != target:
                raise RuntimeError("FontLab did not switch to the requested master.")
        except (ValueError, RuntimeError, TimeoutError) as error:
            raise RuntimeError(f"{error} Current master may have changed.") from error
        return [f"Current master: {target}"]
    if not selection.occurrences:
        raise ValueError(SELECT_GLYPHS)
    if layer_selection.document_context(deadline) != selection.context:
        raise ValueError("Document changed; select the glyphs again.")
    shared = None
    reference_errors: dict[int, str] = {}
    if index is None:
        for number, reference in enumerate(selection.occurrences):
            try:
                shared = ordered_target(
                    [
                        str(layer.name)
                        for layer in body_layers(reference.glyph, skip_locked=True)
                    ],
                    reference.layer_name,
                    step,
                )
            except (ValueError, RuntimeError, TimeoutError) as error:
                reference_errors[number] = f"reference cannot choose a layer: {error}"
            else:
                break
    messages = []
    for number, occurrence in enumerate(selection.occurrences):
        if number in reference_errors:
            messages.append(f"kept {occurrence.glyph_name}: {reference_errors[number]}")
            continue
        if monotonic() >= deadline:
            messages.append(f"kept {occurrence.glyph_name}: navigation time limit.")
            continue
        try:
            layers = body_layers(occurrence.glyph, skip_locked=index is None)
            target = (
                shared
                if index is None
                else axis_target(
                    positioned(package, layers), occurrence.layer_name, index, step
                )
            )
            if target not in [str(layer.name) for layer in layers]:
                raise ValueError(f"Layer '{target}' is not available.")
            display_slot(selection, occurrence, target, deadline)
            messages.append(
                f"{occurrence.glyph_name}: {occurrence.layer_name} -> {target}"
            )
        except RuntimeError as error:
            messages.append(f"{occurrence.glyph_name}: {error}")
        except (KeyError, TypeError, ValueError, TimeoutError) as error:
            messages.append(f"kept {occurrence.glyph_name}: {error}")
    return messages


def panel_type() -> type:
    """Build a small modeless panel with native colours and owned signals."""
    import fly.ap.core.scripting as scripting
    import fly.ap.masters.layers.selection as layer_selection
    from fly import qt
    from fly.ap.qt.properties import value
    from fly.ap.ui import compact_layout, polish, set_help

    class Navigator(qt.QtGui.QDialog):
        """Read fresh selection per click; bind the font only on explicit request."""

        def __init__(self, parent: Any = None) -> None:
            super().__init__(parent)
            self._connections: list = []
            self.bound_id: int | None = None
            self.options: list[str | None] = []
            self.setWindowTitle(TITLE)
            self.setModal(False)
            self.resize(430, 260)
            root = compact_layout(qt.QtGui.QVBoxLayout(self))
            self.mode_box = qt.QtGui.QComboBox()
            root.addWidget(self.mode_box)
            set_help(
                self.mode_box,
                "Layer order or axis",
                "Layer order uses one unlocked layer name for the selection. "
                "Choose an axis to move each glyph along it, or to switch masters "
                "in a Font window.",
            )
            self.results = qt.QtGui.QPlainTextEdit()
            self.results.setReadOnly(True)
            root.addWidget(self.results)
            set_help(
                self.results,
                "Layers",
                "See the layers shown for your selection. After each move, "
                "check which glyphs changed layers and why others stayed put.",
            )
            self.status = qt.QtGui.QLabel("Each click uses the current selection.")
            root.addWidget(self.status)
            set_help(
                self.status,
                "Selection",
                "Select other glyphs without closing this window. Repeated glyphs "
                "that follow the active layer change together.",
            )
            buttons = compact_layout(qt.QtGui.QHBoxLayout(), margin=0)
            for title, hint, callback in (
                (
                    "Use current font",
                    "Load this font’s axes and selection. Start in layer order.",
                    lambda *a: self.bind_font(),
                ),
                (
                    "Previous",
                    "Step back one layer or axis position. The first wraps to the last.",
                    lambda *a: self.travel(-1),
                ),
                (
                    "Next",
                    "Advance one layer or axis position. The last wraps to the first.",
                    lambda *a: self.travel(1),
                ),
                (
                    "Close",
                    "Keep the layers in view and close this window.",
                    lambda *a: self.close(),
                ),
            ):
                button = qt.QtGui.QPushButton(title)
                set_help(button, title, hint)
                if title == "Previous":
                    buttons.addStretch()
                if title == "Next":
                    button.setDefault(True)
                buttons.addWidget(button)
                scripting.connect_guarded(self, button.clicked, callback)
            root.addLayout(buttons)
            self.bind_font()
            polish(self)
            self.mode_box.setFocus()

        def bind_font(self) -> None:
            """Populate the current font's axes after explicit user intent."""
            package = scripting.current_package()
            self.mode_box.clear()
            self.options = [None]
            self.mode_box.addItem("Layer order — same name")
            self.bound_id = None if package is None else int(package.id)
            if package is None:
                self.results.setPlainText(OPEN_FONT)
                return
            for axis in package.axes:
                self.options.append(str(axis.shortName))
                self.mode_box.addItem(f"Axis {axis.tag} ({axis.shortName})")
            if any(str(axis.tag) in ("ital", "slnt") for axis in package.axes):
                self.options.append("italic")
                self.mode_box.addItem("Italic or slant axis")
            try:
                selection = layer_selection.capture(monotonic() + SECONDS)
            except (ValueError, RuntimeError, TimeoutError) as error:
                self.results.setPlainText(str(error))
                return
            if selection.context[2] == "font":
                hint = (
                    "Choose an axis to switch masters."
                    if package.axes
                    else SELECT_GLYPHS
                )
                self.results.setPlainText(f"Current master: {package.master}\n{hint}")
            else:
                self.results.setPlainText(
                    "\n".join(
                        f"{row.glyph_name}: {row.layer_name}"
                        for row in selection.occurrences
                    )
                    or SELECT_GLYPHS
                )

        def travel(self, step: int) -> None:
            """Report every slot, including refusals, without closing the panel."""
            try:
                self.results.setPlainText(
                    "\n".join(
                        navigate(
                            self.options[int(value(self.mode_box, "currentIndex"))],
                            step,
                            self.bound_id,
                        )
                    )
                )
            except (ValueError, RuntimeError, TimeoutError) as error:
                self.results.setPlainText(str(error))

        def closeEvent(self, event: Any) -> None:
            scripting.close_script_dialog(self, event, KEY)

    return Navigator


def main() -> Any:
    """Show one retained navigator through the shared App lifecycle."""
    import fly.ap.core.scripting as scripting

    try:
        return scripting.show_script_dialog(panel_type(), KEY)
    except (ValueError, RuntimeError, TimeoutError) as error:
        print(f"{TITLE}: {error}")
        return None


if __name__ == "__main__":
    main()
