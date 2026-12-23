# this_file: Scripts/Font Info/Encoding and Order.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Font Info · Encoding and Order
"""Encoding and Order: save a custom glyph order for the Font window.
What: Export a sorted list of glyph names or save a FontLab encoding.
Coverage shows Unicode ranges and missing characters by codepage.
How: Glyph order sorts by Unicode, name or script. Export order saves
one glyph name per line as UTF-8 text. The font’s indices stay the same.
In Paste names, the preview moves the glyphs you list just before the
first selected glyph. It skips repeated names and flags unknown ones.
Use: Select the insertion point in the Font window. In Paste names,
paste a list such as zero one two. Click Preview, then Save encoding.
Import the new .enc file with File > Import > Encoding.
Choose the encoding in the Font window to see the new order.
Undo cannot recover a text file you replace when exporting an order.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.encoding_order.app import show

    return show()


if __name__ == "__main__":
    main()
