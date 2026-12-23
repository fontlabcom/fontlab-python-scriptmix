# this_file: Scripts/Contours/Derived Glyphs.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Derived Glyphs
"""Build small caps, figures and variants from existing glyphs.

Select capitals and preview small caps in Copies. Check target names before
creating glyphs. Unicase replaces capital drawings and removes their anchors
in all masters. Undo the outlines first, then undo once per new glyph.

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
