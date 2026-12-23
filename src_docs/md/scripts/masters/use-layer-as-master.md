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
Old backups with @ in the name are renamed first, in a separate step. In that
case undo only one step: FontLab cuts layer names at @ when it undoes the
rename. Unlock old backups with @ first.

Setup: App>=1.2.44 via Fly.

Credit:
    Behaviour after Pedro Arilla's Glyphs script "Use layer as master"
    (Apache-2.0). Independent rewrite. No source code was copied.

Run **Masters > Use Layer As Master** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `977b3ae9a25bd88e7621fc25b0204f39f830b61df543f28fd79e80251705302d`

[Python source at `292128d66aac`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/292128d66aaceca0cc3440d3fca4eaf82324a27f/Scripts/Masters/Use%20Layer%20As%20Master.py)
