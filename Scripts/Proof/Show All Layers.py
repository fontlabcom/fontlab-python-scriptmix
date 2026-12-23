# this_file: Scripts/Proof/Show All Layers.py
# SPDX-License-Identifier: Apache-2.0
"""Show All Layers opens a new proof tab with every foreground drawing.

What: Compare master and auxiliary layers without changing the font or
existing tabs. Masks and service layers stay out of the proof.
How: Choose One row per glyph to line up the layers of several glyphs,
or Single strip to compare them side by side. Both layouts keep the
stored layer order, exact layer names and repeated glyphs.
Use: Select glyphs in the Font window or select slots in a Glyph window.
Active slots are included too. With no selection or active slot, no tab opens.

Independent behaviour rewrite after Alex Slobzheninov,
Glyphs-Scripts/Glyphs/Show All Layers.py, Apache-2.0.
Repository: https://github.com/slobzheninov/Glyphs-Scripts . No code copied.
"""

from time import monotonic
from typing import Any

TITLE = "Show All Layers"


def open_strip() -> int:
    """Read exact foreground layers before opening a verified new proof tab."""
    from fly.ap.core.scripting import current_package
    from fly.ap.masters.layers.selection import capture
    from fly.ap.proof.tabs.named import open_layer_tab

    deadline = monotonic() + 2.0
    captured = capture(deadline)
    package = current_package()
    if package is None or not captured.occurrences:
        raise ValueError("Open a font and select glyphs first.")
    if (package.id, str(package.master)) != captured.context[:2]:
        raise ValueError("The active font or master changed; select the glyphs again.")
    layers = []
    for occurrence in captured.occurrences:
        glyph_deadline = monotonic() + 2.0
        for layer in occurrence.glyph.layers:
            if monotonic() >= glyph_deadline:
                raise TimeoutError("Layer scan exceeded its time limit; no tab opened.")
            if not (layer.isMaskLayer or layer.isService):
                layers.append((occurrence.glyph_name, str(layer.name)))
    if not layers:
        raise ValueError("The selected glyphs have no foreground layers.")
    open_layer_tab(
        tuple(layers),
        expected_id=package.id,
        master=str(package.master),
        deadline=monotonic() + max(2.0, 2.0 * len(captured.occurrences)),
    )
    return len(layers)


def build_dialog(box: Any) -> None:
    """Offer the two proof layouts without changing the current selection."""
    from fly import qt
    from fly.ap.ui import polish, set_help

    message = qt.QtGui.QMessageBox
    box.setWindowTitle(TITLE)
    box.setText("How should the layers appear in the new proof tab?")
    rows = box.addButton("One row per glyph", message.AcceptRole)
    strip = box.addButton("Single strip", message.ActionRole)
    cancel = box.addButton(message.Cancel)
    box.setDefaultButton(rows)
    set_help(
        rows,
        "One row per glyph",
        "Start a new line for each selected glyph so you can compare its layers with the row above.",
    )
    set_help(
        strip,
        "Single strip",
        "Show all foreground layers side by side in selection order, including repeated glyphs.",
    )
    set_help(
        cancel, "Cancel", "Leave the font and tabs unchanged without opening a proof."
    )
    polish(box)


def run() -> int | None:
    """Capture the selection only after the user picks a layout."""
    from fly import qt
    from fly.ap.masters.layers.show_all.model import run as open_rows
    from fly.ap.qt.dialogs import run_owned_dialog

    message = qt.QtGui.QMessageBox
    role = run_owned_dialog(
        message(), build_dialog, lambda box, result: box.buttonRole(box.clickedButton())
    )
    if role == message.AcceptRole:
        return open_rows()["layers"]
    if role == message.ActionRole:
        return open_strip()
    return None


def main() -> None:
    """Report the proof size or a diagnosed refusal without clearing Output."""
    try:
        count = run()
        if count is not None:
            print(f"{TITLE}: {count} foreground layer occurrences.")
    except (ValueError, RuntimeError, TimeoutError) as error:
        print(f"{TITLE}: {error}")


if __name__ == "__main__":
    main()
