# this_file: Scripts/Proof/Highest & Lowest Glyphs.py
# SPDX-License-Identifier: Apache-2.0
"""Highest & Lowest Glyphs: see which layers reach furthest above and below.

What: A new Glyph tab shows the two layers side by side. The report lists
their glyph and layer names and the top and bottom positions in font units.
Tick Current master only to restrict the search before you run it.
How: By default the tool checks all masters and auxiliary layers, including empty
layers, and skips backgrounds. The first match in font order wins a tie.
If one layer reaches both extremes, it appears twice in the tab.
Use: Open a font and choose Proof > Highest & Lowest Glyphs. No selection
is needed. Double-click a row to open its layer. Click Run again after
editing to compare the results in another tab. The font stays unchanged.
Modified from slobzheninov--Glyphs-Scripts/Testing/Highest & Lowest Glyphs.py; see NOTICE/additional-tools.json.
The port fixes zero being mistaken for an unset extrema value.
"""

from typing import Any


def main() -> Any:
    """Open the two layers and show their coordinates."""
    from fly.ap.proof.extrema.model import show_all
    from fly.ap.ui import frameless, polish, set_help

    window = show_all()
    window.resize(540, 184)
    frameless(window.output)
    window.subtitle.setText(
        "Choose the scope, then run the comparison. Double-click a row to open its layer."
    )
    window.output.setPlaceholderText("Open a font with glyphs, then click Run again.")
    window.refresh_button.setText("Run again")
    window.refresh_button.setDefault(True)
    window.refresh_button.setFocus()
    set_help(
        window.subtitle,
        "Layers",
        "Checks every glyph, including empty layers. Backgrounds are skipped.",
    )
    set_help(
        window.output,
        "Coordinates",
        "Shows the highest and lowest positions in font units. Double-click a row to open its layer. The first match wins a tie.",
    )
    set_help(
        window.status, "Glyph tab", "Tells you whether both layers opened in a new tab."
    )
    set_help(
        window.refresh_button,
        "Run again",
        "Checks the current font again and opens both layers in a new Glyph tab.",
    )
    set_help(
        window.close_button,
        "Close",
        "Closes the report and leaves the Glyph tabs open.",
    )
    polish(window)
    return window


if __name__ == "__main__":
    main()
