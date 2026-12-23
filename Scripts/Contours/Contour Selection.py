# this_file: Scripts/Contours/Contour Selection.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Contour Selection
"""Contour Selection: pick whole contours, stretches of nodes or tiny shapes.
What: Change only the selection on the first layer you picked. No Undo.
How: Pick a node or handle and use Whole contours to select its path.
Use Between nodes to select from one selected node to the next.
An unpaired node can extend that run into the following contour.
On Small contours, paths below an area limit replace your selection.
The tool measures open paths as if closed and clears other selections.
Use: To find specks, choose Small contours and set Area below in square
font units. Click Preview Changes. Compare Now and After for each path,
then click Apply Selection.
Independent adaptations after Pedro Arilla, glyphs-scripts (2018–2022),
Apache-2.0. See NOTICE and additional-tools.json for original source identities.
"""


def main():
    """Open the owned three-tab selection studio through Fly."""
    from fly.ap.fontui.contour_selection import show

    return show()


if __name__ == "__main__":
    main()
