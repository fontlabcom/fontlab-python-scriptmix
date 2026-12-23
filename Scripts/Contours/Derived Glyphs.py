# this_file: Scripts/Contours/Derived Glyphs.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Derived Glyphs
"""Derived Glyphs: make small caps, figures and variants across masters.
What: Create copies or empty placeholders, set the default figures,
replace capitals with lowercase components or add outline effects.
How: In Copies, make small caps, tabular figures, superscripts or subscripts.
In Effects, add a shadow or replace drawings with hollow outlines.
Unicase removes anchors from the capitals it replaces in every master.
Use: For small caps, select capitals and choose Copies.
Pick Small caps, set the scale and click Preview Changes. Check names
such as h.sc for H before making copies. Undo once for the outlines,
then once per glyph to remove the empty glyphs.
Credits: the author's FontLab samples, Apache-2.0.
Source and full notices: https://github.com/fontlabcom/fontlab-python-scriptmix
"""

from typing import Any


def main() -> Any:
    """Open the six derived-glyph tasks in the shared App shell."""
    from fly.ap.studios.derived_glyphs.outline import show

    return show()


if __name__ == "__main__":
    main()
