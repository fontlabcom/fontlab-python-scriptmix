# this_file: Scripts/Contours/Contour Selection.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Contour Selection
"""Select whole contours, runs of nodes or tiny shapes.

Pick a node for Whole contours or a pair for Between nodes. Use Small
contours to find specks by area. Apply Selection replaces the selection on
the first chosen layer. No outlines change and there is no Undo step.

Independent adaptations after Pedro Arilla, glyphs-scripts (2018–2022),
Apache-2.0. See NOTICE and additional-tools.json for original source identities.
"""


def main():
    """Open the owned three-tab selection studio through Fly."""
    from fly.ap.fontui.contour_selection import show

    return show()


if __name__ == "__main__":
    main()
