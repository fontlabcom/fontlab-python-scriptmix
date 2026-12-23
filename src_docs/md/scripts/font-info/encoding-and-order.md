---
this_file: src_docs/md/scripts/font-info/encoding-and-order.md
tags: ["Font Info"]
categories: ["Font Info"]
---

# Encoding and Order

Encoding and Order: save a custom glyph order for the Font window.
What: Export a sorted list of glyph names or save a FontLab encoding.
Coverage shows Unicode ranges and missing characters by codepage.
How: Glyph order sorts by Unicode, name or script. Export order saves
one glyph name per line as UTF-8 text. The font’s indices stay the same.
In Paste names, the preview moves the glyphs you list just before the
first selected glyph. It skips repeated names and flags unknown ones.
Use: Select the insertion point in the Font window. In Paste names,
paste a list such as zero one two. Click Preview, then Save encoding.
Import the new .enc file with File > Import > Encoding.
Choose the encoding in the Font window to see the new order.
Undo cannot recover a text file you replace when exporting an order.

Run **Font Info > Encoding and Order** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `ec6417974692cc6d9a346faf987618bc05edfe6f120815cfd57282a8cbb1408f`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Font%20Info/Encoding%20and%20Order.py)
