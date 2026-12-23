---
this_file: src_docs/md/scripts/masters/transform-background.md
tags: ["Masters"]
categories: ["Masters"]
---

# Transform Background

Scale or shift the background of the selected glyph layers.

What it does:
    Open a small floating panel with two actions. "Scale" multiplies the
    background of every selected glyph layer by a percentage, around the origin
    (0, 0). "Shift" moves the background horizontally by a number of units.
    Positive units move right, negative units move left.

How it works:
    The background of a FontLab layer is its mask layer. The script finds it
    through App and skips layers without a background. The transform moves
    contours, components and any anchors belonging to a separate mask.
    Foreground anchors, metrics and guides stay put. The panel names locked
    and automatic layers it skips. It counts only backgrounds whose geometry
    changed after FontLab rounded the result. One Undo step covers each edit.
    A shift of zero or a scale of 100% leaves the font and Undo list alone.

Why this design:
    - One panel replaces the two Glyphs scripts. It stays open, so you can
      scale, shift and repeat while you compare with the foreground.
    - The Glyphs scripts read a number from a text box once per run and close.
      They break on invalid input. This panel checks the number and shows the
      reason in the status line.
    - The Glyphs scale script ignores components. This script moves them too.
    - A glyph that has an automatic layer, or is a base of one (also through
      manual composites), is skipped. FontLab cannot undo an edit that reaches
      an automatic layer. The shared module fly.ap.core.history.glyphs checks
      dependencies and reports pending glyph updates.
    - Zero, negative, empty and non-finite scale values are refused. A scale of
      0 would destroy the background; a negative scale would mirror it.

Setup: App>=1.2.44 via Fly.

How to use:
    Select glyphs in the Font window, or open a Glyph window. Type a number.
    Press Return or click the button. Use Edit > Undo to revert.

Benefit:
    Fit a traced or imported background to your drawing without redrawing it.

Credit:
    Behaviour after Pedro Arilla's Glyphs scripts "Scale background in selected
    glyphs" and "Shift background in selected glyphs" (Apache-2.0). Independent
    rewrite. No source code was copied.

Run **Masters > Transform Background** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `dd522fa06e1943ecbe4d68d16e8ef8002eb7fb12624598ef909213946df8b394`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Masters/Transform%20Background.py)
