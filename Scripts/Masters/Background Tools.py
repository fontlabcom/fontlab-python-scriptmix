# this_file: Scripts/Masters/Background Tools.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Masters · Background Tools
"""Copy outlines to backgrounds or scale and shift existing backgrounds.

Use Copy to background before redrawing. Choose whether to add to or replace
the mask. Selection to all glyphs replaces every editable background in
scope with the selected contours. Transform scales about the origin or
shifts horizontally. Undo reverses the last batch.
"""


def main() -> object:
    """Open Background Tools when the menu command runs."""
    from fly.ap.studios.background_tools import show

    return show()


if __name__ == "__main__":
    main()
