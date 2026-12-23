# this_file: Scripts/Contours/Align and Nudge.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Align and Nudge
"""Align and Nudge: space nodes evenly or move them with their handles.
What: Align nodes, whole contours or components in the Glyph window.
Superaligner matches contour starts and directions to the first master.
Use Overlap nodes to move a corner onto a tip without joining paths.
How: Distribution keeps the two outer nodes fixed along the chosen axis.
Nudge scales nearby handles as you move on-curve nodes. Check smooth joins.
Use: Select on-curve nodes, choose Nudge and set the X and Y distances.
Click Preview Changes. Check each layer before you click Apply Changes.
One Undo reverses the nudge across the layers you changed.
Credits: FontLab App and Scriptmix contributors, Apache-2.0; independent
adaptations after Simon Cozens' GlyphsScripts, MIT.
"""
# Original attribution and immutable source identities remain in Scriptmix NOTICE and provenance records.


def main() -> object:
    """Open the complete captured-font composition lazily through Fly/App."""
    from fly.ap.fontui import outline_studio

    return outline_studio("Align and Nudge")


if __name__ == "__main__":
    main()
