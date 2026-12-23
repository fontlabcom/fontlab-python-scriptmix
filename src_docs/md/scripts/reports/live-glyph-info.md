---
this_file: src_docs/md/scripts/reports/live-glyph-info.md
tags: ["Reports"]
categories: ["Reports"]
---

# Live Glyph Info

Live Glyph Info: compare a glyph across masters as you draw.
What: See the width, left and right sidebearings and bounds in font units.
Each row also lists the component names and counts the contours, nodes
and anchors in one master. A dash replaces a missing sidebearing.
How: The panel follows the first glyph selected in the Font window.
With no selection it follows the glyph you are editing. It checks twice
a second and highlights differences in contour and node counts and in
component lists. The glyph name appears beside its Unicode values.
Use: Run Reports > Live Glyph Info. Select a glyph and compare the rows.
Tick Pause to keep the figures on screen while you try a different shape
or spacing. Clear Pause to see the new values. The report makes no edits.

Run **Reports > Live Glyph Info** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `f8d99a4c5efe7598c0341850864714b18a2f16e8dc0e52a56f9f28a53bad9e87`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Reports/Live%20Glyph%20Info.py)
