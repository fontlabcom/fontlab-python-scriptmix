---
this_file: src_docs/md/scripts/anchors/anchor-transfer.md
tags: ["Anchors"]
categories: ["Anchors"]
---

# Anchor Transfer

Anchor Transfer: anchor positions from an existing design or a CSV file.
What: Copy anchors from a glyph, another master or another open font.
You can also derive anchors from components or read them from a file.
How: Each tab shows the anchors it would write before you apply the
changes. Check the glyph names, layers and coordinates in the list,
especially when the destination already has anchors of the same name.
Use: To reuse the anchors of a related face, open both fonts and choose
Between fonts. Check which font will receive the anchors. Preview the
copy and compare a few letters before applying it. If you edit either
font in the meantime, preview again. In the destination font, choose
Edit > Undo to reverse the whole transfer in one step.

Run **Anchors > Anchor Transfer** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `89568efd1a3a957839e11d6d7f3f9b97aa2c118e1a500835bf401ede4c9f0f7d`

[Python source at `0eb48efba029`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/0eb48efba029e3e296de8757ef9b9c50e577a738/Scripts/Anchors/Anchor%20Transfer.py)
