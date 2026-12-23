# this_file: Scripts/Kerning/Kerning Browser.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Kerning · Kerning Browser
"""Kerning Browser: kerning pairs, classes and exceptions side by side.
What: Look up a stored pair or find pairs with no kerning. See which
glyphs share a class and compare the values for a pair across masters.
How: Pick a pair to preview its spacing. The Masters tab also flags
values that may change when you save and reopen the font as a VFJ.
Browsing these reports leaves your kerning intact.
Use: When two letters look too close, check their pair first, then
look up the classes on both sides. Check Exceptions for a value that
overrides the class pair. To remove an exception, tick its row and
review the other ticks before removing them. Edit > Undo brings back
the exceptions you removed together in the last step.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.kerning_browser import show

    return show(consolidated=True)


if __name__ == "__main__":
    main()
