---
this_file: src_docs/md/scripts/masters/selection-to-all-backgrounds.md
tags: ["Masters"]
categories: ["Masters"]
---

# Selection To All Backgrounds

Copy the selected contours into the background of every glyph.

What it does:
    Take the selected contours of the shown glyph layer. Replace the
    background (mask layer) of the current-master layer of EVERY glyph in the
    font with copies of them. Use it to put one guide shape, such as a grid or
    a reference skeleton, behind all glyphs.

How it works:
    A contour counts as selected when all its nodes are selected (select a
    contour with a double click, or drag a box around it). A panel first
    shows what will happen: contour count, glyph count, backgrounds to be
    replaced and glyphs to be skipped. The panel stays open. "Refresh" in a
    Glyph window reads the selection again; when nothing is selected there,
    it clears the preview and turns off the button. "Refresh" in the Font
    window reads the planned contours again. Switch to the Font window, then
    press "Replace backgrounds". It reads the planned contours and the font
    again and stops if anything changed. Then it removes the old background
    shapes, creates missing backgrounds, and adds clones of the selected
    contours. One notification covers the whole font: one Undo step in the
    Font window. The shared module fly.ap.core.history.glyphs decides which glyphs are
    skipped and does the one-step write. Read-back checks every target
    background for the planned contour count and no components. A mismatch
    is reported with the Edit > Undo hint.

Why this design:
    - The change spans the whole font and overwrites backgrounds. So there is a
      preview and an explicit button; there is no silent run.
    - The write runs only while the Font window is active. While a Glyph
      window is active, FontLab records the Undo step for the shown glyph
      only: Edit > Undo then restores that glyph and leaves the other
      backgrounds changed (measured on FontLab 9.0.9790). Edit > Undo in a
      Glyph window after the write also undoes only the shown glyph.
    - The panel works only on the current master. Other masters keep their
      backgrounds.
    - Glyphs with an automatic layer, glyphs that are a base of one (also
      through manual composites), glyphs with a locked master layer or mask
      and glyphs without a layer for the current master are skipped and counted. An
      automatic layer must never be notified: it would rebuild every automatic
      glyph. In a font with many recipes, most base letters are skipped.
    - FontLab clone() drops shape notes and names and the raw state and name of
      nodes. The script copies them back, except selection bits.
    - Only contours move. Components in the selection are not copied.

Setup: App>=1.2.44 via Fly.

How to use:
    Open a Glyph window. Select the contours. Run the script. Read the summary.
    Switch to the Font window. Click "Replace backgrounds". Use Edit > Undo in
    the Font window to revert.

Benefit:
    One reference shape behind the whole font in one step.

Credit:
    Behaviour after Pedro Arilla's Glyphs script "Selection to all the
    backgrounds" (Apache-2.0). Independent rewrite. No source code was copied.
    Known limit: clone() recalculates smooth flags (fl#8516); the script
    restores node states.

Run **Masters > Selection To All Backgrounds** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `0951b33443d039453f7d7d4daa0292a031e853ead7bb1355b2a0425f67973297`

[Python source at `0eb48efba029`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/0eb48efba029e3e296de8757ef9b9c50e577a738/Scripts/Masters/Selection%20To%20All%20Backgrounds.py)
