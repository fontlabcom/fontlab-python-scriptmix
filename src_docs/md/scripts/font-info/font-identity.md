---
this_file: src_docs/md/scripts/font-info/font-identity.md
tags: ["Font Info"]
categories: ["Font Info"]
---

# Font Identity

Font Identity: make trial copies or update names, credits and versions.
What: Build trial fonts from static OTF or TTF files you already exported.
Keep the glyphs you select, .notdef and the components they need.
How: Each trial font gets a name prefix. Your open font and existing
files stay unchanged. FontLab’s Undo cannot remove the trial copies.
Use: Select glyphs in the Font window. In Trial copies, choose the
export folder and a different output folder. Enter a prefix and click
Preview. Check the files and glyphs, then click Make copies.
To edit the open font, preview the fields in Names & credits or Version.
The style name belongs to the current master. Family, credits and
version apply to the whole font. After editing these fields you may
need to use Undo twice to get the previous values back.

Run **Font Info > Font Identity** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `708bf354dca49accf926c2b18cdaef8f46328d3a75849343e8dc84bc46568aaa`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Font%20Info/Font%20Identity.py)
