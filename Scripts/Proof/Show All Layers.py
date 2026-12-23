# this_file: Scripts/Proof/Show All Layers.py
# SPDX-License-Identifier: Apache-2.0
"""Show All Layers: every drawing of the selected glyphs in a new tab.
What: See master and extra foreground layers together, including
alternate drawings you keep in the same glyph. Backgrounds stay out
of the proof. Your existing tabs and the font data stay as they are.
How: Each selected glyph starts a new line. Its layers appear in the
order stored in the glyph. The proof uses the layer names directly,
so two drawings of the same character can appear next to each other.
Use: Select glyphs in the Font window, then run Show All Layers.
Compare the same detail from light to bold or check a spare drawing
against your current one. Repeated glyphs appear again in the proof.
If you select nothing, the command opens no tab.
"""

from typing import Any


def main() -> Any:
    """Invoke the complete shared layer-aware proof only when selected."""
    from fly.ap.masters.layers.show_all.model import run

    return run()


if __name__ == "__main__":
    main()
