# this_file: Scripts/Names/Glyph Labels.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Names · Glyph Labels
"""Glyph Labels: add notes, tags and colour marks to a group of glyphs.
What: Write a note for one glyph or many, label a group with a tag
or use mark colours to find the glyphs you want to work on next.
How: Batch notes can replace each note or append text on a new line.
An empty replacement clears the notes. Notes apply across masters.
In Tags, type a tag to add or tick tags to remove. In Marks, choose
a colour to replace the current marks or None to clear them.
Use: Select glyphs in the Font window. In Batch notes, append a note
such as “Check spacing”. Click Preview to compare notes, then Apply Changes.
One Undo reverses the last batch of note, tag or mark edits.
In Select, tick Add to extend the selection. Click Preview, then Select.
Use Other colours to add visible glyphs with marks your selection lacks.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.glyph_labels.app import show

    return show()


if __name__ == "__main__":
    main()
