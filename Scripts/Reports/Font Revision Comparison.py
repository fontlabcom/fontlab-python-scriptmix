# this_file: Scripts/Reports/Font Revision Comparison.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Reports · Font Revision Comparison
"""Compare glyph sets and composite construction in open fonts.

Open two revisions and choose Components or Glyph sets. Use Compare Open
Font Revisions to choose both masters and filter the differences. Both fonts
stay unchanged.

Source: Adapted from Jens Kutilek's MIT Glyphs-Scripts (Copyright (c) 2017 Jens Kutilek) on shared App report providers; FontLab additions Apache-2.0.
"""

from typing import Any


def main() -> Any:
    """Open the Font Revision Comparison app."""
    from fly.ap.fontui.font_revision_comparison import show

    return show()


if __name__ == "__main__":
    main()
