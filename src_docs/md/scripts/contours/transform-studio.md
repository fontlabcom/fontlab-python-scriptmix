---
this_file: src_docs/md/scripts/contours/transform-studio.md
tags: ["Contours"]
categories: ["Contours"]
---

# Transform Studio

Transform Studio: slant glyphs while controlling their spacing.
What: Transform outlines, raise ascenders or rotate and reflect selected
nodes and components around their shared centre in each layer.
How: Smart slant can adjust the advance width to keep both sidebearings.
Or keep the width and centre the new drawing on the old ink centre.
The italic angle in Font Info stays put. Positive angles lean right.
Use: Select glyphs, choose Smart slant and set the angle and spacing.
Click Preview Changes and check each master before Apply Changes.
Undo a slant in one step. On Ascenders, undo each layer selection separately.
Credits: FontLab App and Scriptmix contributors, Apache-2.0; independent
adaptations after Simon Cozens' GlyphsScripts, MIT.

Run **Contours > Transform Studio** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `46b981791dadf4c19543472afeb566b8ef0d696aae75cac1aef25e200885fb09`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Contours/Transform%20Studio.py)
