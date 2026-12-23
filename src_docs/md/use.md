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

## Reports and selection

Reports inspect font data. Some reports can select the glyphs in their results.
Selection is a change to the workspace, even when the font data stays intact.
Rescan a report after switching fonts. A failed scan clears partial results.

## Editors and history

Check the preview for skipped glyphs and layers. For example, Round Coordinates
can leave a locked target alone and round the rest. If **Apply** is disabled,
read the status line. A message such as “Nothing to change: fractional shape
offset, kept” explains why the editor left a shape alone. An empty preview
adds no Undo step. Refresh after changing the selection.

In **Contours → Transform Studio → Rotate & reflect**, one click on a 1°, 10°
or 45° button previews and applies the rotation. To inspect the result first,
enter an angle in the field instead. Use **Edit → Undo** to reverse a turn.

**Keep the foreground active in Align and Nudge.** On the Align and Overlap
tabs, if you switch to an embedded background after previewing, **Apply**
can still move foreground nodes. Return to the foreground and reload the
selection before continuing.

## Canvas reporters

Open a Glyph window before you start a reporter. Set its direction or handle size
in the panel. **Disable** or **Close** removes the overlay. Reopen the reporter
after switching the font, master or Glyph window. These foreground adaptations
do not implement Glyphs' background ordering or automatic tool suppression.
