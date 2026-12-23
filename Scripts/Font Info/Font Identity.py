# this_file: Scripts/Font Info/Font Identity.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Font Info · Font Identity
"""Font Identity: make trial copies or update names, credits and versions.
What: Build trial fonts from static OTF or TTF files you already exported.
Keep the glyphs you select, .notdef and the components they need.
How: Each trial font gets a name prefix. Your open font and existing
files stay unchanged. FontLab’s Undo cannot remove the trial copies.
Use: Select glyphs in the Font window. In Trial copies, choose the
export folder and a different output folder. Enter a prefix and click
Preview. Check the files and glyphs, then click Make copies.
To edit the open font, preview the fields in Names & credits or Version.
The style name belongs to the current master. Family, credits and
version apply to the whole font. After editing these fields you may
need to use Undo twice to get the previous values back.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.font_identity.app import show

    return show()


if __name__ == "__main__":
    main()
