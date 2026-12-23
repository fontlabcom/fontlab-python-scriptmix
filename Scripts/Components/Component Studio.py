# this_file: Scripts/Components/Component Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Components · Component Studio
"""Component Studio: composites built from recipes and precise component edits.
What: Build glyphs from parts, replace a base or turn components into
outlines. You can also copy offsets between masters, set component
locations and unlock components. The preview shows the glyph you pick.
How: Each task lists the changes before you apply them. In Build, use
Show selection to see how the selected composites are put together.
Use: To change an accent throughout a set of letters, select the
composites, choose Replace and specify the old and new bases. Check
the list and preview before applying. Edit > Undo reverses the batch
of replacements. Building can take more than one Undo step because
FontLab builds the layers after any missing master layers are added.
"""


def main() -> object:
    """Open Component Studio when the menu command runs."""
    from fly.ap.studios.component_studio import show

    return show()


if __name__ == "__main__":
    main()
