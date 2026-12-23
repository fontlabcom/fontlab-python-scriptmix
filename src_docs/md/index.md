---
this_file: src_docs/md/index.md
tags:
  - Python
categories:
  - Guides
---

# FontLab Scriptmix

Use these 47 tools in FontLab 9 to draw and space letters, check interpolation and proof a family. Choose a tool below for its controls and Undo behaviour. Hold F1 over a control in FontLab for help.

[Install Scriptmix](install.md) · [Find an old command](moved.md) · [Work with scripts](use.md) · [Clear backgrounds](background-cleaning.md)

The [catalogue](scripts/index.md) includes source hashes. These tools require FontLab App 1.2.44 or later. See [Building the docs](contribute.md) for the site workflow.

## Metrics

- **[Spacing Studio](scripts/metrics/spacing-studio.md)** — Balance sidebearings and judge spacing in unkerned text.
- **[Advance Widths](scripts/metrics/advance-widths.md)** — Compare widths, make figures tabular or give marks zero advance.
- **[Vertical Metrics](scripts/metrics/vertical-metrics.md)** — Compare heights across masters and set alignment zones.

## Proof

- **[Proof Studio](scripts/proof/proof-studio.md)** — Make spacing strings, find words and compare text across masters.
- **[Glyph Grid](scripts/proof/glyph-grid.md)** — Compare selected glyphs across masters at one scale.
- **[Show All Layers](scripts/proof/show-all-layers.md)** — Open a proof of all foreground layers, one row per glyph.
- **[Highest & Lowest Glyphs](scripts/proof/highest-lowest-glyphs.md)** — Find the drawings that extend furthest above and below the baseline.

## Masters

- **[Interpolation Doctor](scripts/masters/interpolation-doctor.md)** — Find incompatible masters and preview the blend before making repairs.
- **[Layer Manager](scripts/masters/layer-manager.md)** — Back up, restore, copy and clean up glyph layers.
- **[Background Tools](scripts/masters/background-tools.md)** — Copy outlines to backgrounds or scale and shift existing backgrounds.
- **[Selection Layer Navigator](scripts/masters/selection-layer-navigator.md)** — Compare matching layers by name or step along a design axis.
- **[Display Next Layer](scripts/masters/display-next-layer.md)** — Step forward through each selected glyph’s layers within its master.
- **[Display Previous Layer](scripts/masters/display-previous-layer.md)** — Step back through each selected glyph’s layers within its master.
- **[Use Layer As Master](scripts/masters/use-layer-as-master.md)** — Promote a displayed backup or alternate to replace its master drawing.
- **[Reorder Shapes](scripts/masters/reorder-shapes.md)** — Match shape order across layers without rearranging individual contours.

## Contours

- **[Outline Doctor](scripts/contours/outline-doctor.md)** — Find and fix outline problems across glyphs and masters.
- **[Outline Compatibility](scripts/contours/outline-compatibility.md)** — Compare contour order and node counts before interpolation.
- **[Align and Nudge](scripts/contours/align-and-nudge.md)** — Line up, distribute or move nodes with their handles.
- **[Curve Editor](scripts/contours/curve-editor.md)** — Convert lines and curves, retract handles or simplify outlines.
- **[Transform Studio](scripts/contours/transform-studio.md)** — Slant, rotate or reflect drawings and adjust ascenders.
- **[Node Editor](scripts/contours/node-editor.md)** — Duplicate nodes or inspect their coordinates while drawing.
- **[Contour Selection](scripts/contours/contour-selection.md)** — Select whole contours, runs of nodes or tiny shapes.
- **[Derived Glyphs](scripts/contours/derived-glyphs.md)** — Build small caps, figures and variants from existing glyphs.
- **[Hint Tools](scripts/contours/hint-tools.md)** — Add or remove PostScript hints on selected layers.
- **[Shape Generators](scripts/contours/shape-generators.md)** — Cut ribbons into strips, punch holes or turn curves into angular outlines.

## Anchors

- **[Anchor Studio](scripts/anchors/anchor-studio.md)** — Place, align and rename anchors across masters.
- **[Anchor Transfer](scripts/anchors/anchor-transfer.md)** — Reuse anchors from glyphs, masters, other fonts or a CSV file.
- **[Mark Attachment](scripts/anchors/mark-attachment.md)** — Check mark placement, align components and add cursive anchors.

## Components

- **[Component Studio](scripts/components/component-studio.md)** — Build composites, replace bases and edit or decompose components.
- **[Component Audit](scripts/components/component-audit.md)** — Trace component use and find missing bases or nested composites.

## Kerning

- **[Kerning Studio](scripts/kerning/kerning-studio.md)** — Edit kerning pairs across masters and judge the result in context.
- **[Kerning Browser](scripts/kerning/kerning-browser.md)** — Compare pairs, classes and exceptions across masters.
- **[Kerning Batch](scripts/kerning/kerning-batch.md)** — Round, scale, limit or copy kerning across masters.

## Reports

- **[Font Audit](scripts/reports/font-audit.md)** — Find empty glyphs, missing case partners and gaps in Unicode coverage.
- **[Geometry Audit](scripts/reports/geometry-audit.md)** — Find open contours, near misses and risky handles.
- **[Live Glyph Info](scripts/reports/live-glyph-info.md)** — Watch widths, sidebearings and bounds across masters as you draw.
- **[Font Revision Comparison](scripts/reports/font-revision-comparison.md)** — Compare glyph sets and composite construction in open fonts.

For a JSON checklist of contour problems, see FontLab Python Examples → Tools → [Path Problem Report](https://github.com/fontlabcom/fontlab-python-examples/blob/main/Scripts/Tools/Path%20Problem%20Report.py).

## Names

- **[Glyph Identity](scripts/names/glyph-identity.md)** — Rename glyphs, change suffixes and resolve duplicate Unicode values.
- **[Glyph Labels](scripts/names/glyph-labels.md)** — Add notes, tags and colour marks to groups of glyphs.
- **[Character Consistency](scripts/names/character-consistency.md)** — Check character coverage, case pairs and style links.

## Guides

- **[Guide Studio](scripts/guides/guide-studio.md)** — Create grids and named or metric guides, then copy them between masters.

## Font Info

- **[Font Identity](scripts/font-info/font-identity.md)** — Update names, credits and versions or make trial fonts from exported files.
- **[Encoding and Order](scripts/font-info/encoding-and-order.md)** — Check coverage and export a custom glyph order for the Font window.

## Features

- **[Feature Authoring](scripts/features/feature-authoring.md)** — Write OpenType substitutions and inspect classes, alternates and ligatures.
- **[Nastaliq Connections](scripts/features/nastaliq-connections.md)** — Compare joins between Qalmi alternates and save contextual substitutions.

## Cleanup

- **[Start From Scratch](scripts/cleanup/start-from-scratch.md)** — Clear selected glyph data, stickers or backgrounds without deleting glyphs.

## Utilities

- **[Magic Remover](scripts/utilities/magic-remover.md)** — Remove matching details from compatible masters and intermediate layers.

## Catalogue and acceptance scope

The catalogue lists 47 tools in 14 categories. The 31 demonstrations, including
the entire Font UI Lab category, moved to [FontLab Python Examples](https://github.com/fontlabcom/fontlab-python-examples/tree/main/Scripts).
Look up an old path in the `[[moved]]` entries of [menu.toml](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/main/menu.toml).
Under **Tools** in Examples, look for **Find Font Source Files** and **Font Reference Image Viewer**.
The latter replaces both Reference Image Viewer launchers.

The broader classified offline smoke covers 350 scripts; that classification is separate from native acceptance. The original native denominator remains 130, with only the historically qualified 68 smokes retained. New documentation renews none of those native results. Read the full [porting backlog](backlog.md) and [historical integration guide](guides/pre-integration.md).
