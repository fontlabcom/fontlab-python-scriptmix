---
this_file: src_docs/md/scripts/metrics/vertical-metrics.md
tags: ["Metrics"]
categories: ["Metrics"]
---

# Vertical Metrics

Vertical Metrics: alignment zones based on the letters you drew.
What: Compare vertical measurements in a diagram and adjust the zones
around the baseline, x-height and cap height for each master.
Double-click a master in Overview to activate it. Edit heights in Metrics
table or set the Italic angle. Use Calculate to derive values from outlines
or compare open fonts. In Diagram, select glyphs with nodes near a zone.
How: The overshoot suggestions compare H with O and x with o. They use
the actual outlines, so a change to a curve can change the proposed
zone. Check which existing zones each suggestion would replace.
Use: Choose a master and inspect the diagram. In Zones, edit a row or
ask for suggestions. Switch masters to compare positions and widths.
Review every master in the list before applying, as the changes go
into the font together. Edit > Undo reverses that set of zone edits
in one step. The diagram itself makes no changes to the font.

Run **Metrics > Vertical Metrics** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `538dbd020b6766c25ae8b2b21ae4636f72071696c724e1921b5dc33cfb623d86`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Metrics/Vertical%20Metrics.py)
