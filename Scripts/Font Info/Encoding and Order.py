# this_file: Scripts/Font Info/Encoding and Order.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Font Info · Encoding and Order
"""Check coverage and export a custom glyph order for the Font window.

Use Glyph order to sort names or Paste names to place a list before the
selected glyph. Save the encoding and import it in FontLab. Font indices
stay unchanged. Undo cannot recover an overwritten file.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.encoding_order.app import show

    return show()


if __name__ == "__main__":
    main()
