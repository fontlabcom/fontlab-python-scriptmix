# this_file: Scripts/Anchors/Mark Attachment.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Anchors · Mark Attachment
"""Mark Attachment: a preview of marks on base letters and tools for joins.
What: See how combining marks sit on letters, align components by
their anchors or add entry and exit anchors for a cursive script.
How: Mark preview leaves the glyphs alone. Align by anchor lists the
layers that would move. Cursive uses a saved sample to place anchors.
Saving the sample creates a file and makes no change to the font.
Use: Start with a base and a mark you know should fit. Check the gap
and the horizontal position in the preview. For a composite, choose
Align by anchor and check the proposed offsets before applying them.
Use Edit > Undo to reverse the last alignment or batch of new anchors.
Undo in the font leaves a saved sample file in place.
"""


def main() -> object:
    """Open Mark Attachment when the menu command runs."""
    from fly.ap.studios.mark_attachment import show

    return show()


if __name__ == "__main__":
    main()
