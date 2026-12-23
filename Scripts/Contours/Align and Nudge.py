# this_file: Scripts/Contours/Align and Nudge.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Align and Nudge
"""Line up, distribute or move nodes with their handles.

Select on-curve nodes in the Glyph window. In Nudge, enter the distances and
check the smooth joins in the preview. Overlap moves a corner onto a tip
without joining the paths. Keep the foreground active through Apply. Switching
to a background can still change the foreground. Undo reverses the last batch.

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
