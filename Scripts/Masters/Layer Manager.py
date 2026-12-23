# this_file: Scripts/Masters/Layer Manager.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Masters · Layer Manager
"""Layer Manager: backups and copies of glyph layers across masters.
What: Keep a spare drawing before a redraw, restore an earlier version
or copy layers between masters. You can also add intermediate layers,
clean up unused layers and send glyphs to another open font.
In Copy, choose Twins to copy any combination of contours, components,
anchors and metrics between masters for selected glyphs or the whole font.
In Clean-up, delete empty layers or tick individual layers to remove.
How: A list shows the layers that will change. Pick a row to inspect
the drawing and check the master. If the font changes after you make
the list, preview again before applying the changes.
Use: Start in Backups to duplicate a layer. To reuse a drawing in
another master, choose Copy between masters and check the direction
of the copy. Edit > Undo reverses the layer changes together. When
you deliver new glyphs, each added glyph has its own Undo step.
"""


def main() -> object:
    """Open Layer Manager when the menu command runs."""
    from fly.ap.studios.layer_manager import show

    return show()


if __name__ == "__main__":
    main()
