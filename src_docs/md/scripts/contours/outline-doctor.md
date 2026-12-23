---
this_file: src_docs/md/scripts/contours/outline-doctor.md
tags: ["Contours"]
categories: ["Contours"]
---

# Outline Doctor

Outline Doctor: clean up outlines across glyphs and masters.
What: Add extremes, remove close points, round coordinates and repair
zero-length handles. Check contour direction and starting points.
How: Choose one fix at a time. Clean up can remove overlaps, duplicate
contours or shapes below an area limit. Small dots may be intentional.
Use: Choose the glyphs and masters. Unlock their layers and elements.
For small contours, set the area limit. Click Preview Changes.
Check the results in each master before Apply Changes. Preview again after
changing a setting. One Undo reverses the last batch of outline edits.
Sources: FontLab App contributors, Apache-2.0; independent adaptations after
Simon Cozens (MIT) and Pedro Arilla (Apache-2.0). See Scriptmix NOTICE and the
preserved provenance manifests for the complete original source identities.

Run **Contours > Outline Doctor** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `808643b7e93c5536ca2ad3f0f4280603819bdb8e25445fe31a9ae6fec4920bbe`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Contours/Outline%20Doctor.py)
