# this_file: Scripts/Anchors/Anchor Transfer.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Anchors · Anchor Transfer
"""Reuse anchors from glyphs, masters, other fonts or a CSV file.

In From glyph, choose the source and check the proposed coordinates before
Copy. For transfers between fonts, check the destination and existing anchor
names. Use Undo in the destination font to reverse the transfer.
"""


def main() -> object:
    """Open Anchor Transfer when the menu command runs."""
    from fly.ap.studios.anchor_transfer import show

    return show()


if __name__ == "__main__":
    main()
