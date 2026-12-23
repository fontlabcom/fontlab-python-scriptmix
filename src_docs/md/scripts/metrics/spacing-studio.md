---
this_file: src_docs/md/scripts/metrics/spacing-studio.md
tags: ["Metrics"]
categories: ["Metrics"]
---

# Spacing Studio

Spacing Studio: sidebearings you can judge in unkerned text.
What: Balance the space on either side of a glyph, copy spacing from
a reference glyph or adjust the spacing of an italic. Use Strings to
check the rhythm of a line without kerning getting in the way.
In Reference, sync sidebearings across masters using the same values
or scale them in proportion to the width of the ink.
How: Work on one master or all masters. When you move a base glyph,
a composite that uses the moving base is left alone so the drawing
does not receive the same adjustment twice.
Use: Select related letters and compare them between straight and
round neighbours. Choose a reference or set the sidebearings, then
review the proposed changes before applying them. Check the string
again. Edit > Undo reverses the spacing changes from that batch.
The Strings window needs fontlabapp.fontui.tmetrics.

Run **Metrics > Spacing Studio** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `ca8ee270e742d882827d62362c64d8ca08ade8c4f380da5d812e4c0e40322dbf`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Metrics/Spacing%20Studio.py)
