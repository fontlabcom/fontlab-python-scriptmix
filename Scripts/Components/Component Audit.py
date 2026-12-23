# this_file: Scripts/Components/Component Audit.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Components · Component Audit
"""Component Audit: a map of the parts your composites depend on.
What: Find every use of a base glyph, look for missing bases and spot
components that contain other components. Check bracket layers too.
How: Composites shows how glyphs are assembled. Where used follows a
base in the other direction, to the glyphs that depend on it. In Composites,
copy the filtered rows as CSV or open the component graph. In Brackets,
read the report or open a proof of the affected glyphs. Reading
the reports and inspecting a glyph in the preview leave the font alone.
Use: Before replacing an accent, look it up in Where used and review
the affected letters. Check Missing bases for broken references.
To simplify a chain of components, open Nested, review the list and
choose Unnest only if you want to change those glyphs. Edit > Undo
reverses the unnesting in one step.
"""


def main() -> object:
    """Open Component Audit when the menu command runs."""
    from fly.ap.studios.component_audit import show

    return show()


if __name__ == "__main__":
    main()
