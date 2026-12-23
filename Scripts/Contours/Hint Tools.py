# this_file: Scripts/Contours/Hint Tools.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Hint Tools
"""Add or remove PostScript hints on selected layers.

Set zones and stems first. Preview hint counts before Autohint or Remove
hints. TrueType instructions stay. Undo reverses the hint edit, but rebuilt
composites can lose anchors or locks that Undo cannot recover.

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
