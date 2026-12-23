---
this_file: src_docs/md/scripts/reports/geometry-audit.md
tags: ["Reports"]
categories: ["Reports"]
---

# Geometry Audit

Geometry Audit: near misses, awkward handles and point counts.
What: Find points that almost line up and off-curve points that may
cause trouble. Count points or inspect the drawing as SVG path commands.
In Open Contours, inspect the gap between endpoints and select glyphs
with open paths across masters.
How: Each tab shows a separate report. Use the point counts across
master layers to spot an extra node, then compare the drawings to see
where they differ. Equal counts alone do not guarantee a smooth blend.
Use: Open a glyph and choose the report for the detail you want to
check. Compare the listed positions with the outline before moving a
point. Select report text to copy it. The reports leave the
outlines alone.
Source: Adapted from Simon Cozens (MIT: Close But No Cigar, Dump to SVG), Alex Slobzheninov (Apache-2.0: Dangerous Offcurves, Point Counter) and an independent implementation inspired by Reza Bohloul (no licence declared, no code copied: Point Counter (Master Layers)) on shared App report providers; FontLab additions Apache-2.0.

Run **Reports > Geometry Audit** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `cad22af533234de0ee974f7a5bb522936f1b5c78d136f7adbc382ecba40efd17`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Reports/Geometry%20Audit.py)
