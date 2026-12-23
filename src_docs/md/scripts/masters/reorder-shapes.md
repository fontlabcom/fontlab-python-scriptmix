---
this_file: src_docs/md/scripts/masters/reorder-shapes.md
tags: ["Masters"]
categories: ["Masters"]
---

# Reorder Shapes

Match shape order across layers without rearranging individual contours.

Select glyphs whose shapes correspond across masters. This immediately sorts
outlines by node count and components by base name, then applies the
reference order to matching layers. Incompatible layers are skipped. Undo
reverses the batch.

Independent behaviour rewrite after Alex Slobzheninov,
Glyphs-Scripts/Glyphs/Reorder Shapes.py, Apache-2.0.
Repository: https://github.com/slobzheninov/Glyphs-Scripts . No code copied.

Run **Masters > Reorder Shapes** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `d746d8702d7625e0f35c388eec25e0c6610cfc0443bd4fffdb5cc73e80f255e0`

[Python source at `039f36005fed`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/039f36005fed6fed98aaa6e54e1b070ea1ed18c4/Scripts/Masters/Reorder%20Shapes.py)
