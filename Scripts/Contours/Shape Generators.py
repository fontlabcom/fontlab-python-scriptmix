# this_file: Scripts/Contours/Shape Generators.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Shape Generators
"""Shape Generators: cut ribbons into strips or punch holes in outlines.
What: Comb needs ribbons with straight ends. Sandblast cuts holes.
Angularizzle replaces curves with straight segments and marks the layers.
How: Sansomatic draws geometric capitals in supported empty layers and
sets their widths. Medial ra builds Myanmar variants in every master.
Use: For Comb, set the strip count and fill percentage. Click
Preview Changes and check each glyph and master before applying.
One Undo reverses the last Comb pass. For Medial ra, undo the outlines
first, then use Undo once for each new glyph you want to remove.
Credits: NaN Angularizzle and independent rewrites after Simon Cozens, MIT;
App integration Apache-2.0. Full notices and sources:
https://github.com/fontlabcom/fontlab-python-scriptmix
"""

from typing import Any


def main() -> Any:
    """Open all five specialized shape generators in the shared App shell."""
    from fly.ap.studios.shape_generators.app import show

    return show()


if __name__ == "__main__":
    main()
