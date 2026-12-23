---
this_file: src_docs/md/scripts/masters/layer-manager.md
tags: ["Masters"]
categories: ["Masters"]
---

# Layer Manager

Layer Manager: backups and copies of glyph layers across masters.
What: Keep a spare drawing before a redraw, restore an earlier version
or copy layers between masters. You can also add intermediate layers,
clean up unused layers and send glyphs to another open font.
How: A list shows the layers that will change. Pick a row to inspect
the drawing and check the master. If the font changes after you make
the list, preview again before applying the changes.
Use: Start in Backups to duplicate a layer. To reuse a drawing in
another master, choose Copy between masters and check the direction
of the copy. Edit > Undo reverses the layer changes together. When
you deliver new glyphs, each added glyph has its own Undo step.

Run **Masters > Layer Manager** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `8b0dfc9ebdbf324b3cd1863458d1036707cc5864517a538073073e012d04d490`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Masters/Layer%20Manager.py)
