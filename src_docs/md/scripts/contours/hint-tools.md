---
this_file: src_docs/md/scripts/contours/hint-tools.md
tags: ["Contours"]
categories: ["Contours"]
---

# Hint Tools

Hint Tools: add or remove PostScript hints on selected glyphs.
What: Autohint uses the font’s hint settings. Remove hints can clear
horizontal hints, vertical hints or both. TrueType instructions stay.
How: Preview lists current hint counts and skips locked and automatic
layers. After applying, compare the New H and New V counts with H and V.
Use: Set alignment zones and standard stems in Font Info first. Select
glyphs in the Font window, open Hint Tools and choose All masters or
keep the opening master. Click Preview, then Autohint or Remove hints.
Undo reverses the hint edit in one step. If you edit composite bases,
rebuilt composites can lose anchors or locks that Undo cannot recover.
Credits: FontLab sample authors and App
contributors, Apache-2.0. Source: https://github.com/fontlabcom/fontlab-python-scriptmix

Run **Contours > Hint Tools** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `cacf42793a05ad32724ac307acbb0ae7c60a29c526ec6ba37f0cf38b8d1c08b8`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Contours/Hint%20Tools.py)
