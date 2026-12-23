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
In Clean-up, delete empty layers or tick individual layers to remove.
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

SHA256: `7ed08f1d5236b0020d0437c82d5066f2d2b6bba482a8d03d090f346bbd785b1b`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Masters/Layer%20Manager.py)
