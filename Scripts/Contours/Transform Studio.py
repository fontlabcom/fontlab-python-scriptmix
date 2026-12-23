# this_file: Scripts/Contours/Transform Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Transform Studio
"""Transform Studio: slant glyphs while controlling their spacing.
What: Transform outlines, raise ascenders or rotate and reflect selected
nodes and components around their shared centre in each layer.
How: Smart slant can adjust the advance width to keep both sidebearings.
Or keep the width and centre the new drawing on the old ink centre.
The italic angle in Font Info stays put. Positive angles lean right.
Use: Select glyphs, choose Smart slant and set the angle and spacing.
Click Preview Changes and check each master before Apply Changes.
Undo a slant in one step. On Ascenders, undo each layer selection separately.
Credits: FontLab App and Scriptmix contributors, Apache-2.0; independent
adaptations after Simon Cozens' GlyphsScripts, MIT.
"""
# Original attribution and immutable source identities remain in Scriptmix NOTICE and provenance records.


def main() -> object:
    """Open the complete captured-font composition lazily through Fly/App."""
    from fly.ap.fontui import outline_studio

    return outline_studio("Transform Studio")


if __name__ == "__main__":
    main()
