# this_file: Scripts/Masters/Background Tools.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Masters · Background Tools
"""Background Tools: keep reference outlines behind your drawings.
What: Copy each glyph’s outline to its own background, put the same
contours behind many glyphs or adjust the size and position of a
background. Transform scales about the origin or shifts horizontally.
How: In Copy to background, choose the current master or all masters.
Add to mask keeps existing shapes. Replace mask removes the old
background contours and components. Check the preview before copying.
Use: To compare stems against a common shape, select whole contours
in a Glyph window. Open Selection to all glyphs and check the master
scope and skipped layers. This replaces the backgrounds of every
editable glyph in that scope. Switch to the Font window and click
Replace backgrounds. Use Edit > Undo to reverse the change.
"""


def main() -> object:
    """Open Background Tools when the menu command runs."""
    from fly.ap.studios.background_tools import show

    return show()


if __name__ == "__main__":
    main()
