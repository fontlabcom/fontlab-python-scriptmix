---
this_file: src_docs/md/scripts/proof/highest-lowest-glyphs.md
tags: ["Proof"]
categories: ["Proof"]
---

# Highest & Lowest Glyphs

Highest & Lowest Glyphs: see which layers reach furthest above and below.

What: A new Glyph tab shows the two layers side by side. The report lists
their glyph and layer names and the top and bottom positions in font units.
How: The tool checks all masters and auxiliary layers, including empty
layers, and skips backgrounds. The first match in font order wins a tie.
If one layer reaches both extremes, it appears twice in the tab.
Use: Open a font and choose Proof > Highest & Lowest Glyphs. No selection
is needed. Double-click a row to open its layer. Click Run again after
editing to compare the results in another tab. The font stays unchanged.
Modified from slobzheninov--Glyphs-Scripts/Testing/Highest & Lowest Glyphs.py; see NOTICE/additional-tools.json.
The port fixes zero being mistaken for an unset extrema value.

Run **Proof > Highest & Lowest Glyphs** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `520a701c9746dd0ffd309f74ebdc42bfde94e9f9903c1f4795c6d93b17cb7d8a`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Proof/Highest%20%26%20Lowest%20Glyphs.py)
