---
this_file: WORK.md
---

## Issue 280 T17fix1 — 2026-12-23

The four-part Scriptmix gate passed 4,820 tests with four existing skips,
zero failures and zero errors. It used the archived App
`9b1f20ab2350cdf8ae49b6e05daab8d74a42ff3e` with the 1.2.44 version
override, archived peers and Python 3.11 arm64. The unchanged Nastaliq
Reload test now passes.

| T17b cases | Count | Classification and check |
| --- | ---: | --- |
| G13 Sansomatic controls and unsupported glyph | 2 | A. Supply package-owned Unicode records and compare uni0048 with H. |
| G6 and G7 selection signatures | 2 | A. Model the keyword-only limit and check truncation and invalid limits. |
| S3 rename, queued updates, default and ticked Unicode clearing | 4 | A. Drive the connected edit and toggle signals before Apply. Check the preview and the renamed glyph records. |
| Spacing Studio requirements | 1 | Stale generated source hash. The existing assertion passes after regeneration. |

No class B or C failures remained among the nine cases. The Suffix Tool
starts in Add mode with Unicode clearing off. A separate offscreen Qt check
with a simulated font showed U+0061 in the removal column only after ticking
the box. Switching to Remove hid the option and kept the codes in the
write test.

Both new Fly modules resolved to the archived App entry points and both
launchers reached 100% branch-inclusive coverage. The menu check and
strict Python 3.13 hash-locked build passed. All 43 pipeline and 18 legacy
documentation tests passed. All 176 source snapshots and both page formats
matched the script hashes. The generator withholds immutable links for the
two new files until a commit contains them.

Independent review and changed-file Ruff 0.14.10 passed. Repository Ruff
still reports 15 findings in unchanged tests. The authored diff passes
the whitespace check. Generated HTML retains the theme's trailing spaces.
No native session, installation or publication took place.

## Issue 280 T17 — 2026-12-23

The four T10 logs contain 234 failures and six setup errors. Of those
240 cases, 114 needed fixture updates and 123 needed checks against the
current UI. Two were App faults. The remaining case is the known generated
Spacing Studio hash. Cases with both a fixture gap and a changed result
are counted by the result after repairing the fixture.

The four-part Scriptmix gate against archived App
`df5367d5b3dcf20a08a7ffb4b636b7f93d975c05` (version override 1.2.44)
passed 4,811 tests with two failures, four existing skips and no errors.
The editable environment used temporary copies of Pens, Fontport and Fly.
Ruff 0.14.10 reported the same 15 test findings before and after the edits.
No FontLab session ran.

- Open App fault. In `src/fontlabapp/features/identity_tools/nastaliq_connections/editor.py`,
  lines 506 and 535 direct users to Refresh. Use Reload in both messages
  to match the button on line 331. The original deleted-glyph test still fails.
- Fixed in this App pin. The T10 Highest & Lowest Glyphs traceback at
  `src/fontlabapp/proof/extrema/ui.py:54` used an undefined QtGui.
  Line 9 now imports it with QtCore. The unchanged test passes.
- Rebuild the Spacing Studio pages at release and recheck the source hash.

## Issue 280 T10 — 2026-12-23

1. All eight new menu scripts import their studio through Fly only on
   invocation. All eight App entry points accept `show()` without arguments.
   Launcher tests check the call, result, error propagation and menu discovery.
   The new `covers` lists are empty until the controller checks them live.
2. The tables below give the menu summaries and link to the full descriptions.
   All 39 descriptions fit 12 lines, all summaries fit 90 characters, and
   the existing 700-character minimum still passes. Two provenance sentences
   follow the credits as source comments to keep technical wording off the page.
3. All six windows passed `missing_help` checks with offscreen Qt.
   Start From Scratch names the selected data, defaults to No at confirmation
   and rechecks the selection before deletion. Selection Layer Navigator
   shows the current layers. Glyph Grid can reload the selection. Highest
   & Lowest Glyphs explains how to open a result. Live Glyph Info avoids
   the Unicode getter that can erase a note. Magic Remover explains what to
   select. The shared polish helper logged a warning about an internal
   PySide6 layout that had already been deleted. No clipping was visible in
   the inspected light and dark samples.
4. Five mask regressions failed before the fixes. Transform Background
   skips protected layers by name, checks the geometry after notification
   and reports unchanged results. Zero shift and 100% scale do not create
   an Undo step. It uses App's internal selection function `_capture` with
   the background resolver to keep protected layers available for reporting.
   Layer Cleanup protects separate masks of locked foregrounds, including
   after a preview. Copy Outline To Mask checks shared owners with
   `write_refusal`.
5. README and the authored site introduction list all eight tools. The menu
   check found 174 tools in 14 categories. Generated pages were left alone.

### Verification

Focused runs passed 727 tests plus 55 mask and cleanup checks. One optional
source audit was skipped. The 17 scripts with executable changes had 92–100%
branch-inclusive coverage in a separate focused run. Changed-file Ruff
0.14.10, the diff check and independent source review passed.

The four-part gate used Python 3.11 and App `d99f29f` with
`SETUPTOOLS_SCM_PRETEND_VERSION=1.2.44`. Temporary copies of Fly, Pens and
Fontport kept package builds from writing to sibling checkouts. App changed
during development, so the comparison uses the same App revision for both
the original Scriptmix source at `904edba6` and this worktree.

| Run | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Original Scriptmix | 4,524 | 241 | 6 | 4 |
| T10 part 0 | 699 | 80 | 0 | 0 |
| T10 part 1 | 2,959 | 135 | 6 | 2 |
| T10 part 2 | 580 | 18 | 0 | 2 |
| T10 part 3 | 336 | 0 | 0 | 0 |
| T10 total | 4,574 | 233 | 6 | 4 |

Nine G7 failures cleared. The only new failure is the source hash check
in `test_issue241_fontui_windows.py`. The checked-in Spacing Studio pages
still describe the previous source. Rebuild and verify them in the docs
round. The other 232 failures and six errors also occurred on the original
source. No FontLab session, native Undo checks or installation took place.

### Eight new launchers

| Menu | Tool | Description |
| --- | --- | --- |
| Anchors | [Anchor Studio](<Scripts/Anchors/Anchor Studio.py>) | Place, align and rename anchors or find duplicates across masters. |
| Anchors | [Anchor Transfer](<Scripts/Anchors/Anchor Transfer.py>) | Copy anchors between glyphs, masters or fonts, or import positions from CSV. |
| Anchors | [Mark Attachment](<Scripts/Anchors/Mark Attachment.py>) | Check mark placement, align components by anchor or add cursive entry and exit anchors. |
| Components | [Component Studio](<Scripts/Components/Component Studio.py>) | Build composites, replace bases and adjust or decompose components. |
| Components | [Component Audit](<Scripts/Components/Component Audit.py>) | Find missing bases and nested components, and see which glyphs use a component. |
| Masters | [Layer Manager](<Scripts/Masters/Layer Manager.py>) | Copy, back up, restore and clean up glyph layers or send them to another font. |
| Masters | [Interpolation Doctor](<Scripts/Masters/Interpolation Doctor.py>) | Find incompatible masters, compare node counts and preview a blend before fixing layers. |
| Proof | [Proof Studio](<Scripts/Proof/Proof Studio.py>) | Generate spacing strings, find words and compare proof text across masters. |

### The 31 KEEP tools

| Menu | Tool | Description |
| --- | --- | --- |
| Cleanup | [Start From Scratch](<Scripts/Cleanup/Start From Scratch.py>) | Clear selected glyph data or reset widths without deleting the glyphs. |
| Contours | [Align and Nudge](<Scripts/Contours/Align and Nudge.py>) | Line up, distribute or move selected nodes by a set distance. |
| Contours | [Contour Selection](<Scripts/Contours/Contour Selection.py>) | Select whole contours, parts of contours or small contours. |
| Contours | [Curve Editor](<Scripts/Contours/Curve Editor.py>) | Turn lines into curves, straighten curves, retract handles or simplify outlines. |
| Contours | [Derived Glyphs](<Scripts/Contours/Derived Glyphs.py>) | Build small caps, tabular figures and other variants from existing glyphs. |
| Contours | [Hint Tools](<Scripts/Contours/Hint Tools.py>) | Add or remove PostScript hints on selected layers. |
| Contours | [Outline Doctor](<Scripts/Contours/Outline Doctor.py>) | Add extremes, correct contour direction and remove overlaps. |
| Contours | [Shape Generators](<Scripts/Contours/Shape Generators.py>) | Make ribbon shapes, perforated outlines and angular versions of glyphs. |
| Contours | [Transform Studio](<Scripts/Contours/Transform Studio.py>) | Preview how glyphs look when you slant, rotate or flip them. |
| Features | [Feature Authoring](<Scripts/Features/Feature Authoring.py>) | Build substitutions from suffixes, inspect classes and generate random alternates. |
| Features | [Nastaliq Connections](<Scripts/Features/Nastaliq Connections.py>) | Adjust how pairs of Nastaliq glyphs join across masters. |
| Font Info | [Encoding and Order](<Scripts/Font Info/Encoding and Order.py>) | Review glyph order and save it as text or an encoding file. |
| Font Info | [Font Identity](<Scripts/Font Info/Font Identity.py>) | Review names and credits, change the font version or make a trial font. |
| Kerning | [Kerning Batch](<Scripts/Kerning/Kerning Batch.py>) | Round, scale or limit kerning values, remove small pairs or copy kerning across masters. |
| Kerning | [Kerning Browser](<Scripts/Kerning/Kerning Browser.py>) | Look up kerning pairs, compare masters and find exceptions or missing pairs. |
| Kerning | [Kerning Studio](<Scripts/Kerning/Kerning Studio.py>) | Edit kerning pairs across masters and check the spacing in context. |
| Masters | [Selection Layer Navigator](<Scripts/Masters/Selection Layer Navigator.py>) | Step through layers by name or along a design axis for the selected glyphs. |
| Metrics | [Advance Widths](<Scripts/Metrics/Advance Widths.py>) | Compare widths, make figures tabular or set combining marks to zero width. |
| Metrics | [Spacing Studio](<Scripts/Metrics/Spacing Studio.py>) | Adjust sidebearings, copy spacing from a reference glyph and check italic spacing. |
| Metrics | [Vertical Metrics](<Scripts/Metrics/Vertical Metrics.py>) | Edit alignment zones and see how they relate to the vertical metrics of a master. |
| Names | [Character Consistency](<Scripts/Names/Character Consistency.py>) | Check case pairs, character coverage and style links. |
| Names | [Glyph Identity](<Scripts/Names/Glyph Identity.py>) | Rename glyphs, change suffixes and find duplicate Unicode values. |
| Names | [Glyph Labels](<Scripts/Names/Glyph Labels.py>) | Edit glyph notes and tags, assign mark colours and select glyphs by mark. |
| Proof | [Glyph Grid](<Scripts/Proof/Glyph Grid.py>) | Compare selected glyphs across masters in a grid. |
| Proof | [Highest & Lowest Glyphs](<Scripts/Proof/Highest & Lowest Glyphs.py>) | Open the layers that reach highest and lowest in a new Glyph tab. |
| Proof | [Show All Layers](<Scripts/Proof/Show All Layers.py>) | Open all foreground layers of the selected glyphs in a new proof tab. |
| Reports | [Font Audit](<Scripts/Reports/Font Audit.py>) | Check glyph coverage, encoding, categories and case pairs. |
| Reports | [Font Revision Comparison](<Scripts/Reports/Font Revision Comparison.py>) | Compare glyph sets and composites in open fonts. |
| Reports | [Geometry Audit](<Scripts/Reports/Geometry Audit.py>) | Spot near misses and risky handles, count points and inspect SVG paths. |
| Reports | [Live Glyph Info](<Scripts/Reports/Live Glyph Info.py>) | Watch widths, sidebearings and bounds across masters as you draw. |
| Utilities | [Magic Remover](<Scripts/Utilities/Magic Remover.py>) | Remove matching nodes, contours or components from compatible layers. |

## Issue 280 T14b fix round 1 — 2026-12-23

Both background writers register new embedded masks' owners before the
first write. A timeout before layer six and a failed sixth update in a
ten-layer selection both retained owner and glyph notifications. Copy
Outline To Mask also retained the owners on update failure and counted
new embedded masks on success. Partial changes require Edit > Undo.

Selection To All Backgrounds uses App's skip summary. It keeps its own
writer because the selection must survive switching from the Glyph window
to the Font window and only shapes should be replaced. App recaptures
the current selection and also clears separate mask anchors and guides.

The auxiliary-only Preview now tracks mask identities. Restore Preview
warns about deleting masks. The fake follows the native view and owner
collection rules, including a separate mask behind an embedded one.

The four-part gate against App `a919c41` passed 4,769 tests with four
skips. The isolated copy matched all 166 scripts and 149 test files.
Menu validation, changed-file Ruff 0.14.10 and independent review passed.
Native Undo after a partial write remains unverified.

## Issue 280 T14b — 2026-12-23

Checked all 166 menu scripts for `getMaskLayer`, `removeLayer` and
`isMaskLayer`. The table covers all 21 matches in the original scripts.
A FontLab 9.2 embedded view compares equal to its owner and shares its ID
and name. Removing the view as a layer has no effect. Its automatic flag
is false even when the owner is automatic.

| Script | Result |
| --- | --- |
| Cleanup / Start From Scratch | Fixed. Clear embedded masks through App, keep owners in history, retain components on auxiliary deletion and invalidate Preview when mask identities change. |
| Masters / Use Layer As Master | Fixed. Rename only separate masks, including ones hidden by an embedded mask. Refuse read-only targets. |
| Masters / Layer Cleanup | Fixed. List embedded masks separately, distinguish ticks by kind and keep the owner when only its mask is ticked. |
| Masters / Transform Background | Fixed. Request editable selection, check owner and mask flags, transform the view and notify the owner. |
| Masters / Restore Backup Layer | Fixed. Count an embedded mask with the backup and retain its components for Undo. |
| Masters / Copy Outline To Mask | Fixed. Skip a locked separate mask as well as a locked foreground. |
| Masters / Selection To All Backgrounds | Fixed. Exclude locked separate masks during planning and recheck before replacement. |
| Cleanup / Empty Layers | Correct. A nonempty mask keeps the auxiliary layer out of the deletion plan. Added a regression test. |
| Anchors / Auto Cursive Attachment Get Sample | Correct. Refuses mask and service layers as samples. |
| Components / Decompose Named Components | Correct. Excludes mask and service targets. |
| Components / Set Component Locations | Correct. Excludes mask and service targets. |
| Masters / Deliver Glyphs | Correct. Rejects mask and service layers. |
| Masters / Display Next Layer | Correct. Cycles through foreground layers only. |
| Masters / Display Previous Layer | Correct. Cycles through foreground layers only. |
| Masters / Duplicate Current Layer | Correct. Clones the foreground with its embedded mask and excludes separate masks. |
| Masters / Master Twins | Correct. Rejects mask sources and targets. |
| Masters / Reorder Shapes | Correct. Filters mask and service layers from the foreground list. |
| Masters / Selection Layer Navigator | Correct. Navigates foreground layers only. |
| Masters / Set Intermediate Layer | Correct. Excludes masks from the layer scan. |
| Masters / Show All Layers | Correct. Opens foreground layers only. |
| Utilities / Magic Remover | Correct. Rejects mask sources and excludes masks from compatible masters. |

Outside the menu, `varia/HT-Letterspacer-FL/src/htls_fontlab/service.py`
uses `removeLayer` for rollback of real layers paired with clones. Correct
for this audit.

The four-part Scriptmix gate ran against App `84b21de` in a temporary
copy with that App as its sibling. The baseline had 4,562 passes, 170
failures from stale selection doubles and four skips. Updating those
doubles for `editing`, `names_only` and `glyph_names` restored the earlier
4,732 passes. The final run passed 4,759 tests with four skips.
`python3.11 menu_layout.py` and Ruff 0.14.10 on changed Python files passed.
The installer requires App 1.2.44. The test used its editable development
build. Native history, save and reopen remain unverified. T06 reported a
separate Redo naming problem even without a mask.

## Issue 280 T14a — 2026-12-23

The [path table](CHANGELOG.md) covers all 31 moves. Of 28 same-path
destinations, 21 matched after removing module documentation, six reordered
imports and Count Badges renamed a local. The finder and plain viewer use
the same Fly functions in Examples. Their launchers omit the returned
window. Both viewer forms share the same image controls. The standalone
example lacks the App wrapper’s About tab and extra Close button.

Both Guides actions stay. Dragging a guide does not batch-create missing
named glyph guides across selections and masters. Displaying metrics does
not create persistent offset guides at each master's own heights.

All 166 active menu rows and scripts are unchanged across 14 categories.
Of 118 earlier names, 114 still point to 26 active tools and four follow
Glyph Browser. There were no plain removals. The checker validates both
history formats locally. All 31 destinations were checked separately in
the sibling checkout. No script-specific generator code was needed.

### Tests removed

Counts refer to collected cases. File names omit `tests/test_` and `.py`.
Shared checks retain their remaining cases. Fifteen changed case names
cover retained component rows, TMetrics, character sets and mark sorting.

| File | Cases | Reason |
| --- | ---: | --- |
| `canvas_reporters` | 2 | Only Sidebearing Direction Marker used these launch and Close checks. |
| `category_xml_menu` | 1 | The separate XML launcher moved. Font Audit retains its tab. |
| `components` | 31 | Count Badges cards, painting, selection, stale data and Close belonged to this launcher. |
| `cov_a_names` | 46 | Glyph Browser and its four earlier routes moved together. |
| `detached_transform_menu` | 7 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `event_log` | 5 | The event monitor and its connection lifetime moved. |
| `font_ui_lab_menus` | 36 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `fontui_batch_recipes_menu` | 3 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `fontui_font_info_metrics_menu` | 2 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `fontui_inspector_compositions` | 4 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `fontui_inspector_menus` | 10 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `fontui_interpolation_preview_menu` | 9 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `fontui_master_browsers_menus` | 18 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `fontui_master_width_comparison_menu` | 4 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `issue208_app_reach_tools` | 12 | Character Map, Find Font Files and Reference Image Viewer no longer dispatch from Scriptmix. |
| `issue241_fontui_windows` | 7 | TGlyph moved. Spacing Studio still has all seven TMetrics cases. |
| `issue255_fly_consumers` | 31 | Automatic discovery dropped one import check for each moved file. |
| `master_switcher` | 12 | Only the moved palette used the shortcut, layout and master selection tests. |
| `names` | 19 | Glyph Browser and its four earlier routes moved together. |
| `report_pair_menus` | 1 | The standalone SVG launcher moved. Geometry Audit retains its tab. |
| `source_comparison_menu` | 2 | Only exercised Font UI Lab launchers or their compositions, now in Examples. |
| `text_holder_menu` | 1 | The proof notepad launcher moved. |
| `wp07_house_rules` | 4 | Glyph Browser and its four earlier routes moved together. |
| `wp07_launchers` | 1 | Glyph Browser and its four earlier routes moved together. |
| `wp08_credits` | 1 | The App viewer wrapper left this menu. |
| `wp08_reference_image_menu` | 4 | The App viewer wrapper and its shell dispatch left this menu. |
| `wp08_retirement_evidence` | 2 | The Event Log and Find Font Files proposal was superseded by both moves. |

The docs test `test_pipeline_batch_recipes.py::BatchRecipeDocumentationTests::test_batch_recipe_when_rendered_then_output_filename_template_is_visible`
only read the removed Batch UFO Recipe Workbench page.

### Verification

The prepared Python 3.11 suite went from 5,004 passed and four skipped
to 4,732 passed and four skipped. Removing 275 runtime cases and adding
three history cases accounts for the difference. The first run exposed
ten failures while the shared painter fixture was absent. Restoring it
fixed Anchors, Guides and the separate Masters interpolation preview.
The complete rerun passed. The Python 3.13 strict build in scratch and
61 documentation tests with 208 subtests passed. The checker passed
with Python 3.11, with 86% statement coverage in its 14 tests. Ruff
passed on changed Python files. No native, install or release checks ran.

### References retained

The historical pre-integration guide mentions Sidebearing Direction Marker
and Master Switcher. Selection Layer Navigator and Metric Reports still
mention them in their descriptions. Font Audit and Geometry Audit retain
their Simon Cozens credits. Generated pages, search data and the frozen
additional-tools, migration, menu-consolidations and menu-revisions records
still contain old paths. Those files were left untouched.

In fontlab-fontlabapp, `README.md:301` and `CHANGELOG.md:2373` mention
Contours > TGlyph Window. `examples/text_holder.md:7` gives the old Text
Holder command. The four older Names aliases remain in the glyph_browser
modules, `tests/_wp07_routes.py`, `tests/_smx_components.py` and
`tests/test_wp07_behaviour_names_cov.py`. The generated complete search
index in fontlab-python-docs repeats these aliases. No matching paths
were found in fontlab-glyport. Sibling repositories were read-only.

## Issue 280 T02 — 2026-12-23

The menu has 197 scripts across 15 categories. The 118 implemented replacements
map to 27 tools. Both path fields are relative to `Scripts/`. All scripts have
`this_file`. The 114 without an FLM line have `flm = false` so missing headers
are detectable on other tools. The checker uses Python 3.11's `tomllib`.

The seven files in `provenance/` matched their pre-move SHA-256 values.
The working index was read-only, so `git mv` ran with a temporary copy of it.
The moves are unstaged. Scripts, NOTICE and generated pages are unchanged.

### Test changes

The following 85 test functions checked historical records, including their
parameterised variants. Names below omit the `tests/test_` prefix and `.py`.

| Files | Functions removed | What they checked |
| --- | ---: | --- |
| menu_layout | 29 | Move and revision overlays, historical byte recovery, consolidation schema, dispositions, digest checks and the projected path set. |
| migration_history_sources (4), rescued_menus (3), removal_prep (2), reports (1), issue122_S7 and S8 (1 each) | 12 | Archive inventory, reverse header changes, missing ledger records and source hashes. Original-source behaviour comparisons remain opt-in. |
| anchor_menu_polish | 3 | Revision replay, hash rejection and an exact executable AST freeze. The formatting, lookup and type tests remain. |
| components and inspectors (3 each), anchor_copy, anchors, canvas_reporters, guide_rewrite, guides, live_nodes, master_switcher, masters and readonly_tail (1 each) | 15 | Frozen migration prefixes, released bytes and deliberate mutations of those pins. |
| contour_menu_integration (2), curated_delivery (3), font_ui_lab_menus (5) | 10 | Fixed inventory counts, historical overlays, recorded App floors, dispositions and candidate digests. Installer requirements now come from pyproject.toml. |
| wp05_consolidation (1), wp07_launchers (3), wp08_context_menu (1) | 5 | Historical source and destination counts, tab records, parity claims and transition hashes. |
| issue208_app_reach_tools and issue241_fontui_windows | 2 | Additional-tool records and hashes of prior launchers. |
| duplicate_unicodes_menu, kerning_cutoff_menu, kerning_symmetry_menu, layer_compatibility, layer_extrema, literal_node_actions, raise_ascender_menu, text_filter and text_holder_menu | 9 | Per-tool source and destination hashes, licence metadata and recorded acceptance status. |

Mixed tests retain dispatch, import, native-shaped behaviour, attribution and
documentation checks. The old `_migration_history.py` helper and
`--audit-rescued-sources` option served only byte comparisons. Retired-script
source checks use Git commit `8022be9c` only for paths in `covers`.

### Verification

| Check | Before | After |
| --- | --- | --- |
| Requested `sh test.sh -q` with sibling checkouts | Exit 1 before pytest | Same failure. Hatch could not write Pens’ `__version__.py`. |
| Same wrapper with writable copies of the four dependencies | 19 collection errors | Same 19 collection errors. PySide6 and paired App fixtures were missing. |
| Prepared Python 3.11.18 environment | 5,266 passed, 16 failed, 6 skipped | 5,004 passed, 4 skipped, no failures |
| Python 3.13 documentation tests | 61 passed, 1 failed on stale generated pages | Strict build in scratch, 62 passed and 242 subtests passed |
| Ruff 0.14.10 across scripts, tests and docs code | 39 findings | 18 inherited test findings. The requested two-file check passed. |

The full runs used separate source copies and the same environment with editable
App and its test extras, Fontport, Pens, Fly, glyphsLib, offscreen Qt and plugin
autoload disabled. All 16 baseline failures were historical pins. The remaining
skips cover three opt-in source comparisons and a selection check that does not
apply to Spacing Preview. An isolated subset also reproduced 41 G18 import
failures on both revisions. Those pass in the complete suite.

The system Python 3.9.6 lacks `tomllib`. With Python 3.11 on PATH,
`python3 menu_layout.py` exited 0 silently. A disposable copy accepted an edit,
returned 1 on a missing file and passed after the matching row was removed.
Focused statement coverage reached 85% for menu_layout.py, 95% for src_docs/build.py
and 94% for tools/migrate_app_paths.py. The path migration check found zero changes.

The runtime suite left the generated pages untouched. The checked-in catalogue
still lacks 64 current source digests. Rebuild before publication. Native FontLab,
installation and publication were outside T02.

## Previous state

Scriptmix distributes FontLab menu scripts and publishes documentation through GitHub Pages. It has no PyPI upload workflow.

The latest merged-source runtime run passed 5,282 tests with six skips. The strict documentation build stopped on `fly.css` and `fly-tokens.css`. The lock and installed theme are at 0.2.1, but the committed inventories still describe 0.1.1. The corresponding docs run had 49 passes and 13 failures. Reconcile the inventories and rebuild before qualifying the 0.2.1 output.

The planning audit verified the rendered source links and hashes for all 197 current menu scripts. The source-snapshot and batch-recipe checks passed all 13 tests. The installer matches the reviewed Instamix 1.0.18 template (`dd47ed44`). Consumer CI, released archives and native execution remain open.

PLAN and TODO retain the installed, history, save/reopen and delivery checks. D43 native admission and private Pages remain held. Issue 123 remains paused. The previous round log is available at `5d066804:WORK.md`.
