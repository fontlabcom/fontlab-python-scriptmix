---
this_file: src_docs/md/scripts/cleanup/start-from-scratch.md
tags: ["Cleanup"]
categories: ["Cleanup"]
---

# Start From Scratch

Clear selected parts of glyphs before redrawing them.

Choose glyphs, masters and layers. Tick what to remove, then Preview.
Colour marks affect whole glyphs. Kerning classes change in every master.
Clearing metric expressions also sets widths to 600 units.
For sticker counts and protected layers, choose All masters and tick only
Stickers. Choose All layers including backgrounds to include unassociated layers.
Clear stickers removes them from the selection. Whole font asks first.
For a background table, choose Whole font, All masters and Backgrounds only.
Edit > Undo reverses the cleanup in one step.
Setup: App>=1.2.44 for masks. Sticker previews need the newer sticker tools.

Independent behaviour rewrite after Pedro Arilla, glyphs-scripts,
Cleaning/Start-from-scratch.py, Apache-2.0.
Repository: https://github.com/pedroarilla/glyphs-scripts . No source code
copied.

Run **Cleanup > Start From Scratch** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `6f90c228d3b926c29cdc2b5a0d2df6989ff5210372c365c91b41454183100629`

[Python source at `e20edb2366b9`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/e20edb2366b900fa38be11f1563ab989bf4d87ac/Scripts/Cleanup/Start%20From%20Scratch.py)
