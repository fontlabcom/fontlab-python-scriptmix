# this_file: Scripts/Contours/Hint Tools.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Hint Tools
"""Hint Tools: add or remove PostScript hints on selected glyphs.
What: Autohint uses the font’s hint settings. Remove hints can clear
horizontal hints, vertical hints or both. TrueType instructions stay.
How: Preview lists current hint counts and skips locked and automatic
layers. After applying, compare the New H and New V counts with H and V.
Use: Set alignment zones and standard stems in Font Info first. Select
glyphs in the Font window, open Hint Tools and choose All masters or
keep the opening master. Click Preview, then Autohint or Remove hints.
Undo reverses the hint edit in one step. If you edit composite bases,
rebuilt composites can lose anchors or locks that Undo cannot recover.
Credits: FontLab sample authors and App
contributors, Apache-2.0. Source: https://github.com/fontlabcom/fontlab-python-scriptmix
"""

from typing import Any


def main() -> Any:
    """Open both hint tasks in the shared App shell."""
    from fly.ap.studios.hint_tools import show

    return show()


if __name__ == "__main__":
    main()
