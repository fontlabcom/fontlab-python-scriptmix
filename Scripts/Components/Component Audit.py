# this_file: Scripts/Components/Component Audit.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Components · Component Audit
"""Trace component use and find missing bases or nested composites.

Before replacing a base, check Where used. Composites shows how each glyph
is built. Brackets can open a proof. These reports leave the drawings alone.
In Nested, Unnest changes the listed glyphs. Undo reverses that batch.
"""


def main() -> object:
    """Open Component Audit when the menu command runs."""
    from fly.ap.studios.component_audit import show

    return show()


if __name__ == "__main__":
    main()
