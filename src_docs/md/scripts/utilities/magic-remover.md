---
this_file: src_docs/md/scripts/utilities/magic-remover.md
tags: ["Utilities"]
categories: ["Utilities"]
---

# Magic Remover

Magic Remover: remove matching details across compatible masters.
What: Preview selected polygon nodes, whole contours and components
in the masters and intermediate layers of one glyph. Anchors stay put.
How: If one compatible layer must keep an item, all keep it. The list
explains why. To remove part of a curve, use FontLab’s Delete instead.
Use: Select items in one glyph in the Glyph window. Run Magic Remover.
After a new selection, click Use selection to check the list again.
Click Remove to edit the current selection. Use Edit > Undo to undo
the removals on all affected layers together.
Independent behaviour rewrite after Reza Bohloul, RezaBohloul,
Edit/Magic Remover.py; no licence declared.
Repository: https://github.com/RezaBohloul/RezaBohloul . No source code copied.

Run **Utilities > Magic Remover** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `805f4b8685b0c6b4d0691d3c10419f19e273f12c91bc31a4cf230b8c2a8dceef`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Utilities/Magic%20Remover.py)
