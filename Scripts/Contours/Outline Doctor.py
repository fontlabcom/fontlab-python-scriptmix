# this_file: Scripts/Contours/Outline Doctor.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Outline Doctor
"""Outline Doctor: clean up outlines across glyphs and masters.
What: Add extremes, remove close points, round coordinates and repair
zero-length handles. Check contour direction and starting points.
How: Choose one fix at a time. Clean up can remove overlaps, duplicate
contours or shapes below an area limit. Small dots may be intentional.
Use: Choose the glyphs and masters. Unlock their layers and elements.
For small contours, set the area limit. Click Preview Changes.
Check the results in each master before Apply Changes. Preview again after
changing a setting. One Undo reverses the last batch of outline edits.
Sources: FontLab App contributors, Apache-2.0; independent adaptations after
Simon Cozens (MIT) and Pedro Arilla (Apache-2.0). See Scriptmix NOTICE and the
preserved provenance manifests for the complete original source identities.
"""


def main():
    """Open the owned studio through Fly."""
    from fly.ap.fontui.outline_editing import show

    return show("Outline Doctor")


if __name__ == "__main__":
    main()
