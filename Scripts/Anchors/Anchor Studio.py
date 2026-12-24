# this_file: Scripts/Anchors/Anchor Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Anchors · Anchor Studio
"""Place, align and rename anchors across masters.

Compare letters in Overlays with Anchor cloud. Use Rename & delete to preview
a rename or Clean-up to find duplicates. Check blocked glyphs before
applying. Undo reverses the last batch of anchor edits.
"""


def main() -> object:
    """Open Anchor Studio when the menu command runs."""
    from fly.ap.studios.anchor_studio import show

    return show()


if __name__ == "__main__":
    main()
