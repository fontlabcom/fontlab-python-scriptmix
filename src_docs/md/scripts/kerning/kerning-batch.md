---
this_file: src_docs/md/scripts/kerning/kerning-batch.md
tags: ["Kerning"]
categories: ["Kerning"]
---

# Kerning Batch

Kerning Batch: a whole set of kerning edits in one pass.
What: Round or scale kerning values, limit the largest adjustments,
remove small pairs or copy kerning from one master to others.
How: A preview lists the pairs that would change. Remove small looks
at the size of each adjustment in font units, in either direction.
With a limit of 5 it includes −4, 0 and 4, but leaves −5 and 5 alone.
Use: Choose a task and the masters to edit. For a copy, check which
master supplies the values and which masters will receive them.
Review the pairs before applying, especially zero pairs that may
cancel class kerning. If the kerning changes, preview again. Use
Edit > Undo to reverse the last batch of kerning edits together.

Run **Kerning > Kerning Batch** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `26e199c9396dac67bfe2acf8ae5a0367c451fe4496c8dfbbe5ca578d210c016d`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Kerning/Kerning%20Batch.py)
