---
this_file: src_docs/md/background-cleaning.md
---

# Clear Backgrounds Across a Font

Open **Cleanup > Start From Scratch**. Choose **Whole font** and **All masters**,
then tick **Backgrounds** alone. Choose the layers before you press **Preview**.

- **All foreground layers** replaces Clear All Layer Backgrounds. It includes
  layers without a master association.
- **Master layers** replaces Clear Master Backgrounds. It includes declared
  masters even when they do not interpolate. It excludes auxiliary layers.

The table follows glyph and layer order. Review the rows and skipped layers.
Click **Clear backgrounds** and confirm to remove entire background objects,
including outlines, anchors, guidelines, images and stored properties.
Press **Preview** again after editing the font. Choosing other items on the
checklist switches back to the combined cleanup and its foreground layer counts.

Several layers can share one mask. All foreground layers removes it once.
Master layers refuses a mask shared with an excluded auxiliary layer. The
all-layer scan refuses unmapped masks. Both scopes reject ambiguous identities,
keep protected layers and check the preview again before writing. Pending
FontLab updates may change the modification dates of other glyphs.

An unchanged scan performs no history or date writes. A successful edit uses one
final native notification. If a native operation fails after removal begins,
the tool reports an explicit partial outcome and recommends **Edit > Undo**.
The writer attempts to restore the original objects after a failure. Check
the result before continuing.

These are independent Python 3.11 FontLab implementations of Pedro Arilla's
Apache-2.0 scripts **Clear background in all layers.py** and **Clear background
in all master layers.py** from `pedroarilla/glyphs-scripts`, with shared logic
available through `fly.ap.masters.background.clear.model`. The originals remain in the
source corpus, unchanged. See NOTICE for attribution.

## Qualification

Source and ordinary installed-artifact controls are separate from FontLab
acceptance. The complete native whole-font background mapping, survivor
metadata, one Undo/Redo, dirty state, timestamps and save/reopen workflow remain
pending owned-font qualification. Native limitations are not completion of the
original workflow. Existing source-migration denominators remain unchanged.

## Active and Locked Background Boundary

An active background cannot be removed while preserving that active layer.
The tool refuses it before history. Locked backgrounds are kept and reported.

The scan uses `updateActiveLayer(False)`, which does not assign a replacement.
It never reads `activeLayer` or `isActive`, whose native getters can initialize a
previously null active pointer. Null/unreadable resolution on a nonempty glyph
refuses the scan. Final source and pending-update fences occur after all staged
inputs, immediately before history preparation.

After any attempted removal, every pre/post date error is collected and exactly
one final notification is attempted even if stamping fails. A notification
failure remains an explicit partial outcome. No-op and no-attempt paths never
notify or write dates. Expected survivor order is prepared in checked per-glyph
passes before history, not a quadratic whole-font traversal after it.
