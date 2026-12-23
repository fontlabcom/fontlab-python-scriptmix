# this_file: Scripts/Reports/Font Audit.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Reports · Font Audit
"""Font Audit: a check on glyph coverage, names and character codes.
What: Look for empty glyphs, gaps in case pairs and unexpected Unicode
assignments. Review categories and compare letters in the preview.
In Overview, select glyphs by mark colour or name suffix. In Coverage,
check small caps or select glyphs by Unicode block. Use Unreferenced to find glyphs that
other glyphs and features do not use.
How: Refresh after editing or switching fonts to read the active font.
Use: Start with the overview, then inspect the glyph list. Check the
uppercase and lowercase pairs in a proof before adding missing letters.
You can export results as CSV or copy category XML for a UFO file.
Credits: FontLab App contributors (Apache-2.0); mekkablue Casefolding Report
workflow (Apache-2.0); Simon Cozens Categories to XML lib key workflow (MIT).
See NOTICE for full source credits.
"""

from collections.abc import Callable
from typing import Any

from fly.gp.glyphsapp.glyph_info import glyph_categories


def metadata(
    name: str, codes: tuple[int, ...], *, checkpoint: Callable = lambda: None
) -> tuple[str | None, str | None]:
    """Use maintained GlyphData, distinguishing known uncategorized subtypes."""
    checkpoint()
    formatted = []
    for code in codes:
        checkpoint()
        formatted.append(f"{code:04X}")
    category, subcategory = glyph_categories(name, formatted)
    checkpoint()
    return (subcategory or "") if category else None, None


def preferred(text: str, *, checkpoint: Callable = lambda: None) -> str | None:
    """Resolve all scalar names through actual GlyphData; retain whole expansions."""
    from glyphsLib import glyphdata

    checkpoint()
    glyphdata.get_glyph("A")
    checkpoint()
    if text == "SS":
        return "SS"
    names = []
    for char in text:
        checkpoint()
        record = glyphdata.GLYPHDATA.unicodes.get(f"{ord(char):04X}")
        if record is None:
            return None
        names.append(record["name"])
    checkpoint()
    result = "_".join(names) or None
    checkpoint()
    return result


def main() -> Any:
    """Open the shared report owner with the original foreign metadata policies."""
    from fly.ap.studios.font_audit.practical import show

    return show(
        classify=glyph_categories, case_metadata=metadata, case_preferred=preferred
    )


if __name__ == "__main__":
    main()
