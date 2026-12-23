# this_file: Scripts/Contours/Node Editor.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Node Editor
"""Duplicate nodes or inspect their coordinates while drawing.

Select nodes in a Glyph window. Choose Per glyph, Duplicate nodes or Two
handles and preview the new points. Undo reverses the applied edit.
Coordinates only reads and copies positions. Reopen the tool to work in a
different font.

Credit: Independent behaviour rewrite after Fernando Díaz, Reset Type Studio,
https://github.com/Reset-Type-Studio/Glyphs-Scripts (Apache-2.0 in README).
"""


def main():
    """Open the shared App Node Editor without importing sibling menu scripts."""
    from fly.ap.studios.node_editor import show

    return show()


if __name__ == "__main__":
    main()
