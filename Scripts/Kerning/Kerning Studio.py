# this_file: Scripts/Kerning/Kerning Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Kerning · Kerning Studio
"""Kerning Studio: pair adjustments you can compare across masters.
What: Set kerning for a pair in several masters, tighten a pair or
match the spacing of the next pair. You can also delete pairs and
work on punctuation kerning. Check the result in the text preview.
In Pair Editor, use Task to choose Pairs from text, Text proof or Symmetry.
How: In the pair editor each master has its own column. You can enter
several values and check them together before writing to the font.
Deleting a pair removes its own value. Class kerning may still apply.
Use: Start with a short sample containing the pair you want to edit.
Compare its light and bold settings, enter the new values and check
the preview before applying. Edit > Undo reverses the pair edits from
one application. Refresh after Undo or Redo to see the latest values.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.kerning_studio import show

    return show(consolidated=True)


if __name__ == "__main__":
    main()
