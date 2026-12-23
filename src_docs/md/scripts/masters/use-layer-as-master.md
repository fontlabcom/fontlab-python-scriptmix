---
this_file: src_docs/md/scripts/masters/use-layer-as-master.md
tags: ["Masters"]
categories: ["Masters"]
---

# Use Layer As Master

Promote a displayed backup or alternate to replace its master drawing.

Show the layer you want in each selected Glyph window slot, then run the
command. The old master becomes a dated backup. Backgrounds move with their
drawings. Check interpolation afterwards. Undo reverses the swaps together.
Old backups with @ in the name are renamed first, in a separate Undo step,
because FontLab cuts layer names at @ on Undo.

Setup: App>=1.2.44 via Fly.

Credit:
    Behaviour after Pedro Arilla's Glyphs script "Use layer as master"
    (Apache-2.0). Independent rewrite. No source code was copied.

Run **Masters > Use Layer As Master** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `2b1cdb8ab7888c3485afe5b3971412d9ea79d8aa37512e1774fdc575e7ec513c`

[Python source at `039f36005fed`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/039f36005fed6fed98aaa6e54e1b070ea1ed18c4/Scripts/Masters/Use%20Layer%20As%20Master.py)
