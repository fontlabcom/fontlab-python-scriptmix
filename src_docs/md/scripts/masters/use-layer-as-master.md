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

SHA256: `97d4ffdca9dc1ddd30e9db7b89ea7514e9d56db34f7e3bf91b3ac3646f86ece8`

[Python source at `b827ee9be3e5`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/b827ee9be3e59a9f2f0cf6ff2c46f4d273ef6557/Scripts/Masters/Use%20Layer%20As%20Master.py)
