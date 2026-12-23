---
this_file: src_docs/md/scripts/contours/outline-compatibility.md
tags: ["Contours"]
categories: ["Contours"]
---

# Outline Compatibility

Compare contour order, promote matching straight segments and inspect node counts.

What it does:
    Open Contour Order View, Make Compatible and Node Statistics in one tabbed
    window with a read-only glyph canvas. Compare every master with numbered
    contours, start dots and first-segment arrows. Inspect sortable count rows
    and select the flagged glyphs in the Font window without changing outlines.

How it works:
    The window captures its font and master. Make Compatible retains the
    original line-to-cubic policy: compare corresponding closed PostScript
    segments across every declared master, keep mismatched or unsupported
    glyphs, preserve endpoints and use the existing guarded history writer.
    Shared, locked and automatic outlines remain protected by the common guards.

How to use:
    Select glyphs, run Contours > Outline Compatibility, and choose a task.
    Align contour starts and directions before promoting segments. Use Preview
    Changes to review a write, then Apply Changes. Discard Preview before
    refreshing staged work. Changing the font or master requires reopening.
    Select a table row to inspect its captured glyph and master in the canvas.

Credits:
    FontLab sample inspectors, Apache-2.0. Make Compatible is an independent
    behaviour adaptation after Simon Cozens, GlyphsScripts (2017), MIT:
    https://github.com/simoncozens/GlyphsScripts . No original code was copied.
    Full source identities and licence notices are retained in Scriptmix NOTICE.
    Requires FontLab App with Outline Compatibility and the shared studio shell.

Run **Contours > Outline Compatibility** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `60b07baa9a34bb6ecd59c4c77c6b3bbb17ef8e4ad650732a4c7fda06c2b603e2`

[Python source at `0eb48efba029`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/0eb48efba029e3e296de8757ef9b9c50e577a738/Scripts/Contours/Outline%20Compatibility.py)
