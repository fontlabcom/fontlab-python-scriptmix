# this_file: Scripts/Kerning/Kerning Browser.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Kerning · Kerning Browser
"""Compare pairs, classes and exceptions across masters.

When a pair looks wrong, check Pairs and Classes before opening Exceptions.
Browsing leaves the font unchanged. Remove ticked deletes the checked
exceptions together. Undo brings them back.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.kerning_browser import show

    return show(consolidated=True)


if __name__ == "__main__":
    main()
