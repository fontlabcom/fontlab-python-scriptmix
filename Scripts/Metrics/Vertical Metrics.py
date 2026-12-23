# this_file: Scripts/Metrics/Vertical Metrics.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Metrics · Vertical Metrics
"""Vertical Metrics: alignment zones based on the letters you drew.
What: Compare vertical measurements in a diagram and adjust the zones
around the baseline, x-height and cap height for each master.
Double-click a master in Overview to activate it. Edit heights in Metrics
table or set the Italic angle. Use Calculate to derive values from outlines
or compare open fonts. In Diagram, select glyphs with nodes near a zone.
How: The overshoot suggestions compare H with O and x with o. They use
the actual outlines, so a change to a curve can change the proposed
zone. Check which existing zones each suggestion would replace.
Use: Choose a master and inspect the diagram. In Zones, edit a row or
ask for suggestions. Switch masters to compare positions and widths.
Review every master in the list before applying, as the changes go
into the font together. Edit > Undo reverses that set of zone edits
in one step. The diagram itself makes no changes to the font.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.vertical_metrics.app import show_vertical_metrics

    return show_vertical_metrics()


if __name__ == "__main__":
    main()
