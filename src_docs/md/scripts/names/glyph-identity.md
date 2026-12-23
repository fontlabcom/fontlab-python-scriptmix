---
this_file: src_docs/md/scripts/names/glyph-identity.md
tags: ["Names"]
categories: ["Names"]
---

# Glyph Identity

Glyph Identity: rename glyphs and resolve duplicate Unicode values.
What: Replace text in glyph names, change suffixes or assign Unicode
values from names. In Duplicates, check the whole font for shared codes.
How: Adding .alt can also clear a glyph’s Unicode value. Check the
preview for lost codes. Renaming leaves old names in feature code and
kerning. Check those references and components after a rename.
Use: Select glyphs in the Font window. Click Preview to check the names
before clicking Rename. For Unicode edits, close all Glyph windows and
activate the Font window. Unicode can assign U+0041 to uni0041 if no
other glyph uses it. In Duplicates, leave the glyph you want to keep
unticked. Click Preview, then Remove ticked to clear the other codes.
One Undo reverses the names and code points changed in the last batch.

Run **Names > Glyph Identity** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `cc7c7a9290924a9d806c8a951362e832b661c4cc2d8a4129bc0d502116ead8d3`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Names/Glyph%20Identity.py)
