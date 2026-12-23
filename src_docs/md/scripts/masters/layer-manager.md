---
this_file: src_docs/md/scripts/masters/layer-manager.md
tags: ["Masters"]
categories: ["Masters"]
---

# Layer Manager

Back up, restore, copy and clean up glyph layers.

Before redrawing, choose Backups > Back up. Pick displayed layers, the current
master or all masters. Check the suffix and skipped layers. Existing backups
stay intact and Undo removes the new copies together.

In Copy, choose Twins to transfer just contours, components, anchors or
metrics. Intermediate adds layers at chosen axis coordinates. Check the
target before applying. Undo reverses a layer edit. In Deliver, each new
glyph also has its own Undo step.

Run **Masters > Layer Manager** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `0e22ac03546dbdafe86c22b41a510fdf758cfd0353894061acfcb4ecbc9dd9cf`

[Python source at `292128d66aac`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/292128d66aaceca0cc3440d3fca4eaf82324a27f/Scripts/Masters/Layer%20Manager.py)
