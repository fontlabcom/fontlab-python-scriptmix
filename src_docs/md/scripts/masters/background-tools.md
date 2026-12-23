---
this_file: src_docs/md/scripts/masters/background-tools.md
tags: ["Masters"]
categories: ["Masters"]
---

# Background Tools

Background Tools: keep reference outlines behind your drawings.
What: Copy each glyph’s outline to its own background, put the same
contours behind many glyphs or adjust the size and position of a
background. Transform scales about the origin or shifts horizontally.
How: In Copy to background, choose the current master or all masters.
Add to mask keeps existing shapes. Replace mask removes the old
background contours and components. Check the preview before copying.
Use: To compare stems against a common shape, select whole contours
in a Glyph window. Open Selection to all glyphs and check the master
scope and skipped layers. This replaces the backgrounds of every
editable glyph in that scope. Switch to the Font window and click
Replace backgrounds. Use Edit > Undo to reverse the change.

Run **Masters > Background Tools** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `603b8580061dbae69e73ff005b309e472e91070f6e7c4bfec9f65e3d914107a1`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Masters/Background%20Tools.py)
