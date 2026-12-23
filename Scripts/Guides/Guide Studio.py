# this_file: Scripts/Guides/Guide Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Guides · Guide Studio
"""Create grids and named or metric guides, then copy them between masters.

Select glyphs and choose Grid, Named guide or Metric reference lines in
Create. Preview the positions before adding guides. Copy can replace
existing guides. Edit works on the first selected glyph. Check the filter in
Clear before removing guides. Undo reverses the last batch.
"""


def main() -> object:
    """Open Guide Studio when the menu command runs."""
    from fly.ap.studios.guide_studio import show

    return show()


if __name__ == "__main__":
    main()
