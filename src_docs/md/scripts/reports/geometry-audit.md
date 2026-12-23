---
this_file: src_docs/md/scripts/reports/geometry-audit.md
tags: ["Reports"]
categories: ["Reports"]
---

# Geometry Audit

Find open contours, near misses and risky handles.

Inspect endpoint gaps in Open Contours or compare Master points before
interpolating. Use SVG paths to read the drawing as path commands. Selecting
flagged glyphs leaves the outlines unchanged.

Source: Adapted from Simon Cozens (MIT: Close But No Cigar, Dump to SVG), Alex Slobzheninov (Apache-2.0: Dangerous Offcurves, Point Counter) and an independent implementation inspired by Reza Bohloul (no licence declared, no code copied: Point Counter (Master Layers)) on shared App report providers; FontLab additions Apache-2.0.

Run **Reports > Geometry Audit** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `1a1595458145150a380c609e1c394a17666b887d8e1ccc082f1ed1c57826be5f`

[Python source at `039f36005fed`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/039f36005fed6fed98aaa6e54e1b070ea1ed18c4/Scripts/Reports/Geometry%20Audit.py)
