---
this_file: src_docs/md/scripts/anchors/remove-extraneous-mark-anchors.md
tags: ["Anchors"]
categories: ["Anchors"]
---

# Remove Extraneous Mark Anchors

Remove opposite-side anchors from selected marks on all masters.

What: Remove bottom where \_top exists, and top where \_bottom exists.
How: Preview conditional removals across named masters. Keep all other pins
and automatic layers; refuse unsafe dependencies before writing.
Why: A conditional rule preserves useful stacking anchors that an
unconditional name-based removal would also delete.
Use: Select glyphs, inspect the non-modal preview, then click Remove.
Benefit: Clean mark attachments consistently across masters. Each
application is recorded as one Undo step.

Source: Simon Cozens, https://github.com/simoncozens/GlyphsScripts,
MIT, copyright 2017 Simon Cozens. Independent behaviour rewrite; no source
code was copied.

Run **Anchors > Remove Extraneous Mark Anchors** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `064d9c35c8505171e47508d5f33651ad476033965b58e818b1618c7f69152d49`

[Python source at `f4c16f20ef10`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/f4c16f20ef10163f48d550f3e8d74ab71620f1ec/Scripts/Anchors/Remove%20Extraneous%20Mark%20Anchors.py)
