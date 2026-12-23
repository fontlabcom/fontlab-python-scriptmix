# this_file: Scripts/Proof/Highest & Lowest Glyphs.py
# SPDX-License-Identifier: Apache-2.0
"""Find the drawings that extend furthest above and below the baseline.

Check for clipping before export. Choose Current master only or check all
foreground layers, then click Run. Ties use the first glyph in font order.
The new tab shows both extremes, even if they coincide. The font stays
unchanged.

Modified from slobzheninov--Glyphs-Scripts/Testing/Highest & Lowest Glyphs.py; see NOTICE/additional-tools.json.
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
    window.output.setPlaceholderText("Click Run to find the highest and lowest layers.")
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
        "Run",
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
