---
this_file: src_docs/md/scripts/masters/interpolation-doctor.md
tags: ["Masters"]
categories: ["Masters"]
---

# Interpolation Doctor

Interpolation Doctor: a closer look at why two masters fail to blend.
What: Find differences in outlines, anchors and components. Compare
node counts across layers and see a blend over the original drawing.
Select mismatches in Check, or use Master node report and Explain
incompatibility. In Node counts, choose Point report for foreground
layers or Master point report for masters alone.
How: Check lists compatibility problems. Node counts helps you spot
an extra point or a missing contour. Preview shows a blend or the
second master as an overlay. These three views leave the font alone.
Use: Select a glyph, run Check and compare the two drawings. On Fix,
preview the proposed changes and review the layers before choosing
Make compatible. Layers with PostScript hints need your permission
to edit. Check the result at several points between masters. Use
Edit > Undo to reverse the compatibility edits for that glyph.

Run **Masters > Interpolation Doctor** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `4db4da125ecccfbcc48b96734fcaa9d5e71b56de9dd081eb3bf3e5e6eb6de8bb`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Masters/Interpolation%20Doctor.py)
