# this_file: Scripts/Masters/Interpolation Doctor.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Masters · Interpolation Doctor
"""Interpolation Doctor: a closer look at why two masters fail to blend.
What: Find differences in outlines, anchors and components. Compare
node counts across layers and see a blend over the original drawing.
Select mismatches in Check, or use Master node report and Explain
incompatibility. In Node counts, choose Point report for foreground
layers or Master point report for masters alone.
How: Check lists compatibility problems. Node counts helps you spot
an extra point or a missing contour. Preview shows a blend or the
second master as an overlay. These three views leave the font alone.
Use: Select a glyph, run Check and compare the two drawings. On Fix,
preview the proposed changes and review the layers before choosing
Make compatible. Layers with PostScript hints need your permission
to edit. Check the result at several points between masters. Use
Edit > Undo to reverse the compatibility edits for that glyph.
"""


def main() -> object:
    """Open Interpolation Doctor when the menu command runs."""
    from fly.ap.studios.interpolation_doctor import show

    return show()


if __name__ == "__main__":
    main()
