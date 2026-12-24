---
this_file: PLAN.md
---

Scriptmix is the menu of practical tools. Shared code belongs in App, demonstrations in FontLab Python Examples and plugins in Plugmix. Single checks are in [TODO.md](TODO.md).

## 1. Release and clean installation

Publish App first, then Scriptmix, then Examples. Install the released packages in a clean FontLab 9.2 on macOS and Windows. Until then the new windows are checked only from source, on macOS, in the dark theme.

## 2. Tools that write

Go through the tools by area: metrics, kerning, outlines, anchors, components, layers and backgrounds, names, features. For each writer compare the whole font before and after, then Undo, Redo, save and reopen. For each report check that the font, the selection and the history stay the same. Work on a small font and restart FontLab when its memory grows, because FontLab 9.2 does not free the strings and objects it returns to Python (fontlab/fl#8772). Loops over a whole font read through FontGate for this reason. Exception: FontGate cuts the location off a layer name (`Brace:wt=400` becomes `Brace`), so never use its layer names to find such layers: read those names from `flGlyph.layers`.

Report FontLab defects as issues with a small example. Waiting for FontLab: glyph-only marks (fontlab/fl#8564), text model of proofs (fontlab/fl#8576), guide display after Undo (fontlab/fl#8574) and ttfautohint options per font.

## 3. Original workflows

Keep the list of 130 original workflows (68 passed in the past), the 350 classified scripts, the source hashes and the licences. Compare the merged tools with the functions of the original scripts, then close the Reset gaps and the remaining tools of issue 111. Issue 123 stays paused. The scripts reserved by decision D31 stay reserved.

## 4. Less code in the menu

Most scripts only open an App tool. Ten still have code of their own for layer selection, components and history. Move what other tools can use into App. Keep the controls and results of each tool.

## 5. Documentation and licences

Finish the review of the browser files on the site and of the sources named in NOTICE. Replace references to records that readers cannot open.
