# this_file: Scripts/Metrics/Spacing Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Metrics · Spacing Studio
"""Spacing Studio: sidebearings you can judge in unkerned text.
What: Balance the space on either side of a glyph, copy spacing from
a reference glyph or adjust the spacing of an italic. Use Strings to
check the rhythm of a line without kerning getting in the way.
In Reference, sync sidebearings across masters using the same values
or scale them in proportion to the width of the ink.
How: Work on one master or all masters. When you move a base glyph,
a composite that uses the moving base is left alone so the drawing
does not receive the same adjustment twice.
Use: Select related letters and compare them between straight and
round neighbours. Choose a reference or set the sidebearings, then
review the proposed changes before applying them. Check the string
again. Edit > Undo reverses the spacing changes from that batch.
The Strings window needs fontlabapp.fontui.tmetrics.
"""

INSTALL_HINT = (
    "Spacing Studio needs a FontLabApp build providing fontlabapp.studios.spacing_studio "
    "and fontlabapp.fontui.tmetrics, with Fontport and fontlab-fly: "
    "install 'fontlab-fontlabapp[fontport]' and fontlab-fly into FontLab's Python."
)


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    try:
        from fly.ap.studios.spacing_studio import show
    except ImportError as error:
        print(f"{INSTALL_HINT} ({error})")
        return None

    return show()


if __name__ == "__main__":
    main()
