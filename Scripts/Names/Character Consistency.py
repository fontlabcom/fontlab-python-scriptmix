# this_file: Scripts/Names/Character Consistency.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Names · Character Consistency
"""Check character coverage, case pairs and style links.

Paste a text sample into Coverage or find partners for selected glyphs in
Case Pairs. These checks leave the font unchanged. In Style links, preview
the matches before applying. Undo reverses changes to style groups and Bold
and Italic flags.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.character_consistency.app import show

    return show()


if __name__ == "__main__":
    main()
