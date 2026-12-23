# this_file: Scripts/Reports/Font Audit.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Reports · Font Audit
"""Find empty glyphs, missing case partners and gaps in Unicode coverage.

Start in Overview to select glyphs by mark colour or suffix. Use Empty to
check blanks and Coverage to select a Unicode block. Refresh after edits.
Reports and selections leave font data unchanged. Undo cannot recover an
overwritten export.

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
