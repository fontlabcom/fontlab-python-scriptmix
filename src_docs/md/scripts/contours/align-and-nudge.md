---
this_file: src_docs/md/scripts/contours/align-and-nudge.md
tags: ["Contours"]
categories: ["Contours"]
---

# Align and Nudge

Align and Nudge: space nodes evenly or move them with their handles.
What: Align nodes, whole contours or components in the Glyph window.
Superaligner matches contour starts and directions to the first master.
Use Overlap nodes to move a corner onto a tip without joining paths.
How: Distribution keeps the two outer nodes fixed along the chosen axis.
Nudge scales nearby handles as you move on-curve nodes. Check smooth joins.
Use: Select on-curve nodes, choose Nudge and set the X and Y distances.
Click Preview Changes. Check each layer before you click Apply Changes.
One Undo reverses the nudge across the layers you changed.
Credits: FontLab App and Scriptmix contributors, Apache-2.0; independent
adaptations after Simon Cozens' GlyphsScripts, MIT.

Run **Contours > Align and Nudge** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `d6ebcfa315cf15e136453e445a5f36c1130fd6ef10aa0b36e418c4985efe37fc`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Contours/Align%20and%20Nudge.py)
