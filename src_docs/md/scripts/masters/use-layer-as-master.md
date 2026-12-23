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
Old backups with @ in the name are renamed first, in a separate step. So is
"Alt@x" if the glyph also has a layer "Alt". In that case undo only one step:
FontLab cuts layer names at @ when it undoes the rename. Unlock such layers
first.

Setup: App>=1.2.45 via Fly.

Credit:
    Behaviour after Pedro Arilla's Glyphs script "Use layer as master"
    (Apache-2.0). Independent rewrite. No source code was copied.

Run **Masters > Use Layer As Master** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `89d317857c8190ccbbc913ba4cec7678a32db4d884f25b9e9d72ea8a0bb6f798`

[Python source at `20847b55bbe5`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/20847b55bbe5f7ae231cd0adbc22e8e30f94b17f/Scripts/Masters/Use%20Layer%20As%20Master.py)
