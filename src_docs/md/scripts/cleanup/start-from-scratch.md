---
this_file: src_docs/md/scripts/cleanup/start-from-scratch.md
tags: ["Cleanup"]
categories: ["Cleanup"]
---

# Start From Scratch

Start From Scratch: clear parts of a glyph without deleting the glyph.
What: Clear outlines, backgrounds, images, stickers, anchors or layer guides.
You can also remove colour marks, kerning class memberships or entire
non-master layers, or clear metric expressions and set widths to 600 units.
How: Choose glyphs, masters and layers. Tick only what you want to clear.
Marks affect whole glyphs. Kerning classes change in every master.
Use: Press Preview, check the counts, then confirm what to clear.
For a table of whole backgrounds, choose Whole font and All masters,
tick only Backgrounds and choose Master layers or All foreground layers.
The latter includes unassociated layers. Preview lists protected skips.
Edit > Undo reverses this cleanup in one step. Setup: App>=1.2.44 via Fly.
Independent behaviour rewrite after Pedro Arilla, glyphs-scripts,
Cleaning/Start-from-scratch.py, Apache-2.0.
Repository: https://github.com/pedroarilla/glyphs-scripts . No source code
copied.

Run **Cleanup > Start From Scratch** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `f634500cbf22bc21c8995cb98b5bfd967863b616af345b0b5271fdc24709efa4`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Cleanup/Start%20From%20Scratch.py)
