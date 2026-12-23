---
this_file: src_docs/md/scripts/cleanup/clear-all-layer-backgrounds.md
tags: ["Cleanup"]
categories: ["Cleanup"]
---

# Clear All Layer Backgrounds

Inspect every current-font glyph, then clear entire mapped backgrounds.

What it does:
    All physical foreground layers are included. Refresh rereads the original
    font; Clear removes complete background objects in one history batch. Shared
    master/auxiliary masks are removed once; automatic-layer dependencies refuse
    before writing.
    See the background-cleaning guide for scope and supported background types.

How it works:
    Delegate background inspection and removal to the shared App workflow. Map
    every physical foreground layer, deduplicate shared masks and refuse invalid
    mappings or automatic dependencies.

Why this design:
    Removing a complete background object differs from deleting only its
    outlines, so the preview shows the actual mapped scope.

How to use:
    Run Cleanup > Clear All Layer Backgrounds. Inspect the preview for the
    current font, use Refresh after changes and press Clear only for the shown
    proposal. Read the background-cleaning guide for supported domains.

Benefit:
    Clear mapped backgrounds across foreground layers in one recorded history
    batch.

Run **Cleanup > Clear All Layer Backgrounds** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `81694b6fd19ad15e80bd32f930754aa8fe91ea91aae3c92983af9892d74713b5`

[Python source at `0eb48efba029`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/0eb48efba029e3e296de8757ef9b9c50e577a738/Scripts/Cleanup/Clear%20All%20Layer%20Backgrounds.py)
