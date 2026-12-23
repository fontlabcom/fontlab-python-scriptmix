# this_file: Scripts/Metrics/Advance Widths.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Metrics · Advance Widths
"""Advance Widths: even figures and predictable spacing for marks.
What: Compare glyph widths in a table or chart. Round or scale widths,
check whether figures line up in columns and give combining marks a
zero advance so they take up no extra space after a base letter.
In Chart, tick Show ink area to compare the weight of each drawing.
How: You can check a set of figures without changing it. For edits,
the preview lists the layers that would change. For marks, choose
where the drawing should sit when its advance becomes zero.
Use: Select your tabular figures and choose the masters to check.
On Tabular, look for a figure with a different width. Set the target
width, review the list and apply. Use Edit > Undo to reverse the
width and drawing changes from the last batch in one step.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.advance_widths import show

    return show()


if __name__ == "__main__":
    main()
