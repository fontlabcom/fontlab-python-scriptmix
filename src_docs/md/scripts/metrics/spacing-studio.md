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

SHA256: `1a261a96b0fce35e423861048246b05d08e8fdabaf06594a065ef938628596b7`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Metrics/Spacing%20Studio.py)
