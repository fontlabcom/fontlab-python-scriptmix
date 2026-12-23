---
this_file: src_docs/md/scripts/metrics/vertical-metrics.md
tags: ["Metrics"]
categories: ["Metrics"]
---

# Vertical Metrics

Vertical Metrics: alignment zones based on the letters you drew.
What: Compare vertical measurements in a diagram and adjust the zones
around the baseline, x-height and cap height for each master.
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

SHA256: `9d3c4416c5a49c32dd32ce1d8801010fc4dac5e4aa5ca9f0c2717beec51c176f`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Metrics/Vertical%20Metrics.py)
