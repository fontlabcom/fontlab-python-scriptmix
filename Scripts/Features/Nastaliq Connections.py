# this_file: Scripts/Features/Nastaliq Connections.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Features · Nastaliq Connections
"""Nastaliq Connections: choose how pairs of Qalmi glyphs join.
What: Compare numbered alternates where one letter joins the next.
Check the join in each master before saving a rule for the whole font.
How: The preview aligns the entry and exit anchors in the chosen master.
Save connection writes a contextual substitution in the rlig feature.
The rule applies to all masters. The outlines and anchors stay put.
Use: Open a font with Qalmi names such as BEm1, BEi1 and BEf1.
Choose a medial or final form on the left and a medial or initial
family on the right. Step through its alternates and check the join.
Click Preview to check the code, then Save connection. Compile and test
rlig in the Features panel. Refresh can discard unsaved pair changes.
One Undo reverses the last change to the saved connections in rlig.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.nastaliq_connections.app import show

    return show()


if __name__ == "__main__":
    main()
