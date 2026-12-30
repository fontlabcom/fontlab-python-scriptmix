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
Setup: App>=1.2.45 for masks.

Independent behaviour rewrite after Pedro Arilla, glyphs-scripts,
Cleaning/Start-from-scratch.py, Apache-2.0.
Repository: https://github.com/pedroarilla/glyphs-scripts . No source code
copied.

Run **Cleanup > Start From Scratch** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `c8acb79e6b8e10a390765e9c79ebe942f6418b5968b4fc96d95c511f35a38094`

[Python source at `b827ee9be3e5`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/b827ee9be3e59a9f2f0cf6ff2c46f4d273ef6557/Scripts/Cleanup/Start%20From%20Scratch.py)
