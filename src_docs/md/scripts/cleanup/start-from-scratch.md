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

SHA256: `02a905753b547dc9af7a42a5736562a6058d2190f7c5d864f1f5e985407b53cb`

[Python source at `b85349d1152a`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/b85349d1152a93a6e1da342803be73e7e4bfe139/Scripts/Cleanup/Start%20From%20Scratch.py)
