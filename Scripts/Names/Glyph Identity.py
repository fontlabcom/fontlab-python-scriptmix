# this_file: Scripts/Names/Glyph Identity.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Names · Glyph Identity
"""Rename glyphs, change suffixes and resolve duplicate Unicode values.

Preview names and any codes that would be cleared. Check feature code,
kerning and component references after renaming. For Unicode edits, close
Glyph windows and activate the Font window. Undo reverses the last batch.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.glyph_identity.app import show

    return show()


if __name__ == "__main__":
    main()
