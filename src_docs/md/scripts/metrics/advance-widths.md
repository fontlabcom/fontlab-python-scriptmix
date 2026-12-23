---
this_file: src_docs/md/scripts/metrics/advance-widths.md
tags: ["Metrics"]
categories: ["Metrics"]
---

# Advance Widths

Advance Widths: even figures and predictable spacing for marks.
What: Compare glyph widths in a table or chart. Round or scale widths,
check whether figures line up in columns and give combining marks a
zero advance so they take up no extra space after a base letter.
How: You can check a set of figures without changing it. For edits,
the preview lists the layers that would change. For marks, choose
where the drawing should sit when its advance becomes zero.
Use: Select your tabular figures and choose the masters to check.
On Tabular, look for a figure with a different width. Set the target
width, review the list and apply. Use Edit > Undo to reverse the
width and drawing changes from the last batch in one step.

Run **Metrics > Advance Widths** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `bf247512d8e2978872310c04c4f398826a2c4fb2d553fcbcdca95fee199f9ab6`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Metrics/Advance%20Widths.py)
