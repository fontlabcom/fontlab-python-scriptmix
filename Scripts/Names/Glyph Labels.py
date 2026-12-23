# this_file: Scripts/Names/Glyph Labels.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Names · Glyph Labels
"""Add notes, tags and colour marks to groups of glyphs.

Use Batch notes to append a reminder before a spacing pass. An empty
replacement clears existing notes. Tags and Marks apply across masters. Undo
reverses the last edit. Select only changes the selection.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.glyph_labels.app import show

    return show()


if __name__ == "__main__":
    main()
