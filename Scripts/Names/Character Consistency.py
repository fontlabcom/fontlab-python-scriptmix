# this_file: Scripts/Names/Character Consistency.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Names · Character Consistency
"""Character Consistency: find the characters your font lacks.
What: Compare the font with a sample text, find upper- and lowercase
partners or check the style links between exportable instances.
Choose Common Glyphs in Coverage to copy the characters shared by open
fonts or the full comparison report.
How: Coverage lists missing characters and those the font encodes
but your text leaves out. It ignores spaces and unencoded alternates.
In Case Pairs, look up partners for glyphs selected in the Font window.
Use: Paste text into Coverage or choose a language. Copy the missing
characters to plan additions. In Case Pairs, tick Keep originals to
select both cases. Click Preview, then Select counterparts.
For style links, set the base style group in Font Info first. Click
Preview and check matches within each width before Apply style links.
Undo reverses the changes to style groups and Bold and Italic flags.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.character_consistency.app import show

    return show()


if __name__ == "__main__":
    main()
