# this_file: Scripts/Contours/Shape Generators.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Shape Generators
"""Cut ribbons into strips, punch holes or turn curves into angular outlines.

Choose Comb for straight-ended ribbons, Sandblast for holes or Angularizzle
for straight segments. Preview before changing outlines. Undo reverses a
Comb pass. For Medial ra, undo the outlines first, then each new glyph.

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
