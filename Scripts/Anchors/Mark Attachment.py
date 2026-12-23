# this_file: Scripts/Anchors/Mark Attachment.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Anchors · Mark Attachment
"""Check mark placement, align components and add cursive anchors.

Compare a base and accent in Mark preview without editing them. Align by
anchor changes component offsets. Cursive adds entry and exit anchors from a
sample. Undo reverses the last edit but leaves saved sample files in place.
"""


def main() -> object:
    """Open Mark Attachment when the menu command runs."""
    from fly.ap.studios.mark_attachment import show

    return show()


if __name__ == "__main__":
    main()
