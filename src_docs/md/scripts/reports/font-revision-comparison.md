---
this_file: src_docs/md/scripts/reports/font-revision-comparison.md
tags: ["Reports"]
categories: ["Reports"]
---

# Font Revision Comparison

Font Revision Comparison: glyphs and composites that differ between fonts.
What: Find glyphs missing from a revision and compare the way composite
glyphs are built. Each report compares the current font with the other
open fonts. You can read the results without changing either design.
How: The glyph set report checks which glyphs each font contains.
The composite report helps you spot differences in the parts of a glyph.
Use: Open two revisions and make the one you want to check active.
Run the comparison, choose a report and look up a changed letter.
Switch reports to see whether a missing part also appears in the glyph
list. Refresh after opening another revision or editing a font.
Source: Adapted from Jens Kutilek's MIT Glyphs-Scripts (Copyright (c) 2017 Jens Kutilek) on shared App report providers; FontLab additions Apache-2.0.

Run **Reports > Font Revision Comparison** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `d787b37285b846e8ab58a7ef3483fab80506bb249cd7e58ea6d607fdbe2b5724`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Reports/Font%20Revision%20Comparison.py)
