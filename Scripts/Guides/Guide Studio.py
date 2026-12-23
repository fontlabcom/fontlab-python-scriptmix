# this_file: Scripts/Guides/Guide Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Guides · Guide Studio
"""Guide Studio: keep glyph guides consistent across masters.
What: Copy guides between masters, edit their positions, angles and
names, create a grid or remove guides by direction and name.
How: Copy can scale the horizontal positions and angles to suit each
master’s advance width. Add keeps existing guides. Replace removes
guides missing from the source. Edit lists the first selected glyph’s
guides. Create can also draw perpendiculars from selected nodes and
centre guides through selected components.
Use: To carry stem guides from Light to Bold, select the glyphs in
the Font window. In Copy, choose Light as the source, tick Bold and
untick the other masters. Check the preview and click Copy guides.
To remove temporary guides, open Clear, choose the masters and enter
part of the guide name. Check the list before clicking Remove guides.
"""


def main() -> object:
    """Open Guide Studio when the menu command runs."""
    from fly.ap.studios.guide_studio import show

    return show()


if __name__ == "__main__":
    main()
