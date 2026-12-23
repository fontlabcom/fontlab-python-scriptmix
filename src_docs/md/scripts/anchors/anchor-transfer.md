---
this_file: src_docs/md/scripts/anchors/anchor-transfer.md
tags: ["Anchors"]
categories: ["Anchors"]
---

# Anchor Transfer

Anchor Transfer: anchor positions from an existing design or a CSV file.
What: Copy anchors from a glyph, another master or another open font.
You can also derive anchors from components or read them from a file.
For Myanmar, choose Myanmar Unicode families in From glyph.
How: Each tab shows the anchors it would write before you apply the
changes. Check the glyph names, layers and coordinates in the list,
especially when the destination already has anchors of the same name.
Use: To reuse the anchors of a related face, open both fonts and choose
Fonts. Check which font will receive the anchors. Preview the
copy and compare a few letters before applying it. If you edit either
font in the meantime, preview again. In the destination font, choose
Edit > Undo to reverse the whole transfer in one step.

Run **Anchors > Anchor Transfer** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `b0ed03689aabfc1ec13fba8804594d7e4a454154b9365acdfd68ce9aac343301`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Anchors/Anchor%20Transfer.py)
