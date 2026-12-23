# this_file: Scripts/Proof/Show All Layers.py
# SPDX-License-Identifier: Apache-2.0
"""Open a proof of all foreground layers, one row per glyph.

Select glyphs in the Font window or use selected or active Glyph window
slots. Each occurrence gets one row, with master and extra layers in stored
order. Backgrounds stay hidden. Close the tab to return to work. The font
stays unchanged.

Independent behaviour rewrite after Alex Slobzheninov,
Glyphs-Scripts/Glyphs/Show All Layers.py, Apache-2.0.
Repository: https://github.com/slobzheninov/Glyphs-Scripts . No code copied.
"""


def run() -> dict[str, int]:
    """Open the layer proof immediately, without a modal prompt."""
    from fly.ap.masters.layers.show_all.model import run

    return run()


def main() -> None:
    """Report the proof size or explain why no tab could open."""
    try:
        print(f"Show All Layers: {run()['layers']} foreground layer occurrences.")
    except (ValueError, RuntimeError, TimeoutError) as error:
        print(f"Show All Layers: {error}")


if __name__ == "__main__":
    main()
