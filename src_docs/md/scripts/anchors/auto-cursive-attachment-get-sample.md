---
this_file: src_docs/md/scripts/anchors/auto-cursive-attachment-get-sample.md
tags: ["Anchors"]
categories: ["Anchors"]
---

# Auto Cursive Attachment Get Sample

Save a reusable cursive attachment sample from the current FontLab layer.

What: Measure existing entry/exit pins for the right-to-left fitting tool.
How: In one selected body layer, measure mean ink distances and polygon-edge
tangent estimates around entry/exit pins. Save the master name and profile
to a new JSON file. Use nonzero winding on closed decomposed outlines.
The font is read only; existing files stay unchanged.
Why: A file survives closing the panel or FontLab and can be reused in
another font with the same master name.
Use: Select one layer with entry or exit inside ink, run the script, and
choose a new file name. The save chooser starts in the home folder.
Benefit: Reuse one attachment standard with Auto Cursive Attachment Add Anchors.

Source: Simon Cozens, https://github.com/simoncozens/GlyphsScripts,
MIT, copyright 2017 Simon Cozens. Independent behaviour rewrite; no source
code was copied.

Run **Anchors > Auto Cursive Attachment Get Sample** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `031fa07d1b5dbed1df897e662bcf6256f19f0bf4d7a3e920a9b07334e4771c8b`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Anchors/Auto%20Cursive%20Attachment%20Get%20Sample.py)
