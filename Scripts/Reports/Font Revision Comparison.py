# this_file: Scripts/Reports/Font Revision Comparison.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Reports · Font Revision Comparison
"""Font Revision Comparison: glyphs and composites that differ between fonts.
What: Find glyphs missing from a revision and compare the way composite
glyphs are built. Each report compares the current font with the other
open fonts. You can read the results without changing either design.
Choose Compare Open Font Revisions to pick both fonts and masters,
filter differences and inspect a single row.
How: The glyph set report checks which glyphs each font contains.
The composite report helps you spot differences in the parts of a glyph.
Use: Open two revisions and make the one you want to check active.
Run the comparison, choose a report and look up a changed letter.
Switch reports to see whether a missing part also appears in the glyph
list. Refresh after opening another revision or editing a font.
Source: Adapted from Jens Kutilek's MIT Glyphs-Scripts (Copyright (c) 2017 Jens Kutilek) on shared App report providers; FontLab additions Apache-2.0.
"""

from typing import Any


def main() -> Any:
    """Open the Font Revision Comparison app."""
    from fly.ap.fontui.font_revision_comparison import show

    return show()


if __name__ == "__main__":
    main()
