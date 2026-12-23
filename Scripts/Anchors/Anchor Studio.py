# this_file: Scripts/Anchors/Anchor Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Anchors · Anchor Studio
"""Anchor Studio: consistent anchor positions across a family.
What: Add top and bottom anchors, align them to the ink or advance,
rename a set of anchors or remove extras from marks. Use Overlays
to see where the same anchor falls on a group of different glyphs.
How: Place uses the bounds of each outline. Align can centre anchors
or snap them to font metrics. Optical alignment uses the preview
master only. Align can also round coordinates to a grid. Rename & delete
can remove anchors by name. Clean-up opens the duplicate finder across
masters. In Overlays, open live rings to mark coincident anchors as you draw.
Use: Select glyphs, choose a master and pick the task you need.
For example, compare the top anchors on your lowercase letters
before centring the ones that sit too far to one side. Preview the
changes, check the positions, then apply. Edit > Undo reverses the
anchor changes from that action together.
"""


def main() -> object:
    """Open Anchor Studio when the menu command runs."""
    from fly.ap.studios.anchor_studio import show

    return show()


if __name__ == "__main__":
    main()
