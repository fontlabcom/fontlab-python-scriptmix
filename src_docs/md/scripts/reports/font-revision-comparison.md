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
Choose Compare Open Font Revisions to pick both fonts and masters,
filter differences and inspect a single row.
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

SHA256: `67691b3f21dd68ad3c5d9b6f71c5e4d570f383fa1492dccd31f8935ca19ca1dc`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Reports/Font%20Revision%20Comparison.py)
