# this_file: Scripts/Anchors/Anchor Transfer.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Anchors · Anchor Transfer
"""Anchor Transfer: anchor positions from an existing design or a CSV file.
What: Copy anchors from a glyph, another master or another open font.
You can also derive anchors from components or read them from a file.
For Myanmar, choose Myanmar Unicode families in From glyph.
How: Each tab shows the anchors it would write before you apply the
changes. Check the glyph names, layers and coordinates in the list,
especially when the destination already has anchors of the same name.
Use: To reuse the anchors of a related face, open both fonts and choose
Fonts. Check which font will receive the anchors. Preview the
copy and compare a few letters before applying it. If you edit either
font in the meantime, preview again. In the destination font, choose
Edit > Undo to reverse the whole transfer in one step.
"""


def main() -> object:
    """Open Anchor Transfer when the menu command runs."""
    from fly.ap.studios.anchor_transfer import show

    return show()


if __name__ == "__main__":
    main()
