---
this_file: src_docs/md/index.md
tags:
  - Python
categories:
  - Guides
---

# FontLab Scriptmix

Scriptmix contains small scripts for FontLab's Scripts menu. Use the reports to
inspect an open font. Use the editors to preview a change before you apply it.
Canvas reporters draw on the Glyph window without changing the font.

Start with [installation](install.md). [Find a former script](moved.md) by its old name. See [background cleaning](background-cleaning.md) for the two whole-font scopes. The [script catalogue](scripts/index.md)
contains the purpose, full usage description, source hash and, for committed scripts, an immutable source link.

The [working with scripts](use.md) page explains font selection, previews and
window cleanup. The [documentation guide](contribute.md) explains how to rebuild
this site from the checked-out source.

These tools require a matching App build. The [lookup table](moved.md) describes the actions available in App `32f7b3b`.

| Menu | Tools |
| --- | --- |
| Anchors | Anchor Studio, Anchor Transfer, Mark Attachment |
| Cleanup | Start From Scratch |
| Components | Component Studio, Component Audit |
| Contours | Derived Glyphs |
| Features | Feature Authoring |
| Guides | Guide Studio |
| Kerning | Kerning Studio |
| Masters | Background Tools, Interpolation Doctor, Layer Manager |
| Metrics | Advance Widths, Spacing Studio, Vertical Metrics |
| Names | Character Consistency, Glyph Labels |
| Proof | Highest & Lowest Glyphs, Proof Studio, Show All Layers |
| Reports | Font Audit, Font Revision Comparison, Geometry Audit |

## Catalogue and acceptance scope

The catalogue lists 66 tools in 14 categories. The 31 demonstrations, including
the entire Font UI Lab category, moved to [FontLab Python Examples](https://github.com/fontlabcom/fontlab-python-examples/tree/main/Scripts).
Look up an old path in the `[[moved]]` entries of [menu.toml](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/main/menu.toml).
Under **Tools** in Examples, look for **Find Font Source Files** and **Font Reference Image Viewer**.
The latter replaces both Reference Image Viewer launchers.

The broader classified offline smoke covers 350 scripts; that classification is separate from native acceptance. The original native denominator remains 130, with only the historically qualified 68 smokes retained. New documentation renews none of those native results. Read the full [porting backlog](backlog.md) and [historical integration guide](guides/pre-integration.md).
