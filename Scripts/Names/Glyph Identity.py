# this_file: Scripts/Names/Glyph Identity.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Names · Glyph Identity
"""Glyph Identity: rename glyphs and resolve duplicate Unicode values.
What: Replace text in glyph names, change suffixes or assign Unicode
values from names. In Duplicates, check the whole font for shared codes.
How: Adding .alt can also clear a glyph’s Unicode value. Check the
preview for lost codes. Renaming leaves old names in feature code and
kerning. Check those references and components after a rename.
Use: Select glyphs in the Font window. Click Preview to check the names
before clicking Rename. For Unicode edits, close all Glyph windows and
activate the Font window. Unicode can assign U+0041 to uni0041 if no
other glyph uses it. In Duplicates, leave the glyph you want to keep
unticked. Click Preview, then Remove ticked to clear the other codes.
One Undo reverses the names and code points changed in the last batch.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.glyph_identity.app import show

    return show()


if __name__ == "__main__":
    main()
