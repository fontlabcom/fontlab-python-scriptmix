# this_file: Scripts/Contours/Curve Editor.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Curve Editor
"""Curve Editor: turn lines into curves or straighten curved segments.
What: Convert whole contours, straighten short, flat curves, retract
handles or simplify a selection of nodes along a polygon.
How: Use To curves to add cubic handles and mark on-curve nodes smooth.
Use To lines to remove handles and leave the endpoints in place.
Select nodes to choose whole contours. Leave all nodes clear for all paths.
Use: Choose glyphs and masters. Click Preview Changes and check the
segment counts, especially at corners. Then click Apply Changes.
One Undo reverses that edit across the affected glyphs and masters.
Sources: FontLab App contributors, Apache-2.0; independent adaptations after
Simon Cozens (MIT) and Pedro Arilla (Apache-2.0). See Scriptmix NOTICE and the
preserved provenance manifests for the complete original source identities.
"""


def main():
    """Open the owned studio through Fly."""
    from fly.ap.fontui.outline_editing import show

    return show("Curve Editor")


if __name__ == "__main__":
    main()
