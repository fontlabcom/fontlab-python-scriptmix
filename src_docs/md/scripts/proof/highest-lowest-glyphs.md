---
this_file: src_docs/md/scripts/proof/highest-lowest-glyphs.md
tags: ["Proof"]
categories: ["Proof"]
---

# Highest & Lowest Glyphs

Highest & Lowest Glyphs: see which layers reach furthest above and below.

What: A new Glyph tab shows the two layers side by side. The report lists
their glyph and layer names and the top and bottom positions in font units.
Tick Current master only to restrict the search before you run it.
How: By default the tool checks all masters and auxiliary layers, including empty
layers, and skips backgrounds. The first match in font order wins a tie.
If one layer reaches both extremes, it appears twice in the tab.
Use: Open a font and choose Proof > Highest & Lowest Glyphs. No selection
is needed. Double-click a row to open its layer. Click Run Again after
editing to compare the results in another tab. The font stays unchanged.
Modified from slobzheninov--Glyphs-Scripts/Testing/Highest & Lowest Glyphs.py; see NOTICE/additional-tools.json.
The port fixes zero being mistaken for an unset extrema value.

Run **Proof > Highest & Lowest Glyphs** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `ade64110d14cb66a6fc68dfde834a392c0dbbd7340741337bf552aeebeda5211`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Proof/Highest%20%26%20Lowest%20Glyphs.py)
