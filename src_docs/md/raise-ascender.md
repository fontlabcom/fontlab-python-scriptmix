---
this_file: src_docs/md/raise-ascender.md
---

# Raise Ascender

Choose **Contours → Transform Studio → Ascenders**. Enter the distance in
**Raise by** (default `10`) and choose **Layers**. **Selected layers** processes
the selection in order, including repeats. **First glyph, all foreground layers**
includes auxiliary layers but excludes backgrounds and `#instance`.
Click **Preview Changes**, check the skipped layers, then click **Raise Ascenders**.
The button stays disabled without a current preview containing changes.

Every own path node, including off-curve controls and quadratic nodes, moves by
the chosen distance when its current layer-space y is **strictly greater than xHeight + 10**
for that layer's associated master. Components remain unchanged. A repeated
negative move can cross the threshold, so the next occurrence then does nothing.
Each changed occurrence creates a separate native Undo notification. No-op
occurrences add no Undo step.

The original source is Simon Cozens' MIT `GlyphsScripts/Raise Ascender.py`.
The original loop and all target domains remain the contract. The FontLab writer
stages detached shapes, restores raw node flags/names and ShapeData notes after
native cloning, and keeps all untouched components/shapes attached. The complete
action is preflighted before the first history operation. Changes to font,
selection, metrics or geometry stop later occurrences. Failures are diagnosed,
notification is attempted after an attempted mutation, and no global Undo or
UpdateAll is invoked. Inspect any retained partial changes with Edit > Undo.
This balanced failure handling intentionally repairs the original swallowed,
potentially unbalanced Undo errors.

Native qualification is pending. Exact named masters and unambiguous imported
`masterName.auxName` associations are supported in source; an arbitrary auxiliary
association or implicit editor slot is not guessed from the active master.
The preview names skipped locked layers and glyphs with automatic layers.
Other eligible layers can still change. Automatic dependants can block the
whole edit. Check the status for pending updates and possible date changes.
Finite input/results are required for native safety; NaN/infinity are never
silently normalized. Metadata, history/Redo and full saved/reopened font
preservation still require owned FontLab qualification. No font selection,
master, live installation, preferences or clipboard is changed by opening UI.

Retained callbacks are inert after normal Close or parent destruction. A failed
Close keeps the live error diagnosis available while cleanup can be retried.
