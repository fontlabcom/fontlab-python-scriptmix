---
this_file: src_docs/md/use.md
tags:
  - Python
categories:
  - Guides
---

# Work with an open font

Keep the font that supplied a preview open until you apply the change.
Editors refuse an Apply operation if that font or its relevant source values
have changed. Refresh the preview after editing the font.

## The tool window

Most tools open in the same kind of window.

- The preview is at the top, if the tool has one. The tabs and controls are below it.
- All buttons are in one bar at the bottom. The blue button does the main action of the tab.
- **Refresh** reads the font and the selection again. **Preview Changes** shows what an edit will do.
- **Options** shows or hides the settings at the right. They apply also while they are hidden.
- **i** shows the sources, authors and licence of the tool. Hold F1 over a control for its help.
- Escape closes the window. If you have edits that are not applied, the window stays open and tells you.

Press Return in **Glyph Grid** to read the selection again, in **Selection Layer
Navigator** to go to the next layer, and in **Live Glyph Info** to close the window.

## Reports and selection

Reports inspect font data. Some reports can select the glyphs in their results.
Selection is a change to the workspace, even when the font data stays intact.
Rescan a report after switching fonts. A failed scan clears partial results.

## Editors and history

Check the preview for skipped glyphs and layers. For example, Outline Doctor’s
Round Coordinates action can skip a locked target and round the rest. If **Apply** is disabled,
read the status line. A message such as “Nothing to change: fractional shape
offset, kept” explains why the editor left a shape alone. An empty preview
adds no Undo step. Refresh after changing the selection.

In **Contours → Transform Studio → Rotate & reflect**, one click on a 1°, 10°
or 45° button previews and applies the rotation. To inspect the result first,
enter an angle in the field instead. Use **Edit → Undo** to reverse a turn.

**Preview again after switching to the background.** The outline tools refuse a
preview that was made on the foreground, and change nothing.

## Anchor overlays

Open a Glyph window and choose **Anchors > Anchor Studio > Overlays** for the
anchor cloud and live rings. See [Where did my script go?](moved.md) for other
former reporter commands.
