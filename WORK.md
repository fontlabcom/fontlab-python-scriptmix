---
this_file: WORK.md
---

## 1.2.18 release documentation — 2026-12-23

- Grouped the changes since v1.2.17, checked installation and build
  instructions, and reconciled the release checklist with the active menu.
- The recorded full run below passed 4,204 runtime tests with four skips,
  43 pipeline tests and 18 legacy docs tests on its stated App cohort.
  Later commits changed the layer swap and test fixtures.
- This documentation pass checked the menu and 160 retirement entries and
  compared all 47 catalogue links and hashes in Markdown and HTML with the
  linked Git blobs. The runtime suite and site build were not rerun.
- Remaining checks include final matched artifacts, installed FontLab
  behaviour, Windows, light-theme rendering, exact-release CI, GitHub release
  archives and the [published site](https://code.fontlab.com/fontlab-python-scriptmix/). See [TODO](TODO.md).

## Issue 280 T39 — 2026-12-23

Scriptmix `01f2a438` used the supplied read-only App checkout at
`806ef2dfff7f9efc9bcaac3534c3c3d3db13b156`. The first full run had
**183 failures, 4,015 passes and four skips**. The earlier 63 failures
were reported against another revision. No launcher logic changed.

| Failing group | Before | Cause |
| --- | ---: | --- |
| G15, G16, G4, G8 and literal node actions and scope | 106 | Outline selection mode and signature, captured layer identity, smooth nodes and stale preview handling |
| G1, G5, G7 and G9 | 42 | Embedded background identity, linked geometry argument, pin and component records, matrix getters and result counts |
| Guides and G2 | 11 | Layer IDs and the font family in the confirmation |
| S4 and S5 | 7 | Target IDs, component action verbs and counts of affected glyphs |
| S6 | 17 | Lock flags and selected nodes used by Round Coordinates |

The checks cover a named locked target alongside an editable glyph,
disabled Apply after rounding, a specific reason for keeping a fractional
offset, and one write per quick-angle click. A stale Align preview must
refuse before history and work again after reload. Added six cases for
Back up, Rotate and both reflections on embedded backgrounds and for
rounding with a locked layer or shape.

**Final full run — zero failures, 4,204 passes and four skips.** Three
optional original-source audits and one inapplicable Spacing Preview
selection check stayed skipped. The menu check, repository docs build,
43 pipeline tests and 18 legacy docs tests passed. Verified all 47 page
hashes. Only the help text changed in the two edited launchers. No new
Ruff findings in changed Python files. No FontLab session or native Undo
verification. The fault probes below ran separately from the suite.

### App faults reproduced offline

Both are fixed in App `4c0d9cc` (2026-12-23).

**Align and Nudge can write to the foreground after switching to an
embedded background.** Both probes ran the App routes with the G15/G16
native doubles. Preview the foreground of A/Light, then return a
`LayerOccurrence` with the same package, glyph, layer name and ID but
`isGeometryView=True` on its layer. Press Apply. Both routes match by
name and record one foreground notification. They should refuse without
writing, as Rotate and Reflect do. Keep the foreground active until fixed.

1. **Align** — Use G15 `seed(world)` and the default left alignment.
   The first three selected x coordinates change from 0, 20, 100 to
   0, 0, 0. See App `fontui/outline_routes/align_and_distribute.py`,
   `capture_layers` and `apply`.
2. **Overlap** — Run the G16 background-switch test with the additional
   title `Overlap Nodes`. At −12° the selected tip is (20, 30). The
   foreground corner moves from (40, 10) to (20, 30) and its control
   from (50, 50) to (24, 50). See `overlap_nodes.py`, `chosen_masters`.

**Unicase confirmation** — With one encoded a/A pair and two masters,
preview and apply Derived Glyphs → Unicase. The confirmation says
“1 glyphs, 2 layers.” The count is right, the singular is wrong.
See G2 `test_unicase_preview_confirmation_and_race[0]` and App
`studios/derived_glyphs/unicase.py` line 240.

## Issue 280 T14rm5 — 2026-12-23

**47 commands in 14 categories, down from 48.** The only removal is
Duplicate Current Layer. Select glyphs and choose **Masters → Layer Manager
→ Backups → Back up**. Choose Displayed layers, Current master or All
masters, check the suffix and preview, then click Back up. The table
shows existing backups and protected rows. Eligible copies share one Undo
step and the displayed layers stay active.

| Category | Before | After |
| --- | ---: | ---: |
| Anchors | 3 | 3 |
| Cleanup | 1 | 1 |
| Components | 2 | 2 |
| Contours | 10 | 10 |
| Features | 2 | 2 |
| Font Info | 2 | 2 |
| Guides | 1 | 1 |
| Kerning | 3 | 3 |
| Masters | 9 | 8 |
| Metrics | 3 | 3 |
| Names | 3 | 3 |
| Proof | 4 | 4 |
| Reports | 4 | 4 |
| Utilities | 1 | 1 |

### Backup and test migration

Compared Scriptmix `6bfcbe5b`, T28c and the starting App `issue280`
revision `098bdfb05f56de67b7d72cc26ccde424e3e1a47d`. Tests imported
the package and fixtures exported from that revision. Ten targeted App
checks passed, including `test_studio_layer_manager.py::test_suffix_burst_reuses_facts_and_checks_again_before_backup`.
Six keystrokes caused no whole-font scan. One preview followed the pause.
Changing the layer to automatic before Back up triggered a fresh scan
and stopped the write before history opened.

- G1, C5 and S8 now exercise the App tab, naming rules and writer. They
  retain displayed-slot deduplication, master scopes, collisions, inventory,
  clone repair, protected layers, active-layer restoration, notifications,
  partial failures and readback. The panel warns about pending date
  changes. The test checks the queued IDs on the writer result and exercises
  console formatting separately. The former standalone Python entry point
  printed the IDs itself.
- The backup case in `test_panel_fact_reuse.py` moved to the S8 typing
  regression. Removed checks tied to the retired file, standalone dialog
  close and startup error printing. Layer Manager owns the window.
- Updated action and count assertions while retaining Undo labels and
  warnings. Anchor Transfer now has a positive copy test with three changes
  across two layers and one unchanged anchor. Guide, anchor and kerning
  tests finish the text edit before reading the preview. Painter fixtures
  support the shared master view's geometry and text measurements.
- The [lookup](src_docs/md/moved.md) has 129 sorted entries. The old
  path belongs to Layer Manager in `covers`. NOTICE retains Pedro Arilla's
  credit, the author's `masters_backup_layer.py` reference and Apache-2.0
  terms. The source and both documentation copies match byte for byte.
  Path Problem Report is the JSON checklist in FontLab Python Examples
  under Tools. The Scriptmix report for open contours, near misses and
  handles remains Geometry Audit.

### Review of the 47 remaining commands

No two complete launchers are interchangeable. These are the strongest
overlaps from a type designer's perspective. No further commands were removed.

| Commands | Recommendation |
| --- | --- |
| Outline Compatibility and Interpolation Doctor | Both count nodes and convert conflicting lines to curves. Fold Outline Compatibility into the Doctor once it offers the numbered contour order, starts, directions and sortable statistics. This is the strongest candidate for one fewer menu entry. |
| Geometry Audit and Interpolation Doctor | Both report point counts for master and foreground layers. Keep one set of count reports in the Doctor with a link from Geometry Audit. Keep the gap, handle and SVG checks. |
| Use Layer As Master and Layer Manager | Both promote a layer. Keep the shortcut until the tab can promote a different displayed layer in each selected slot and move the matching masks. |
| Display Next Layer, Display Previous Layer and Selection Layer Navigator | Keep both shortcut directions. They cycle each slot independently. The navigator coordinates by name or axis. |
| Font Audit, Character Consistency and Encoding and Order | Distinguish whole-font Unicode blocks and missing case partners, pasted text and selected case pairs, and codepage coverage. Each answers a different question. |
| Show All Layers and Glyph Grid | Keep both. The proof preserves repeated occurrences and extra drawings. The grid aligns masters at one scale. |

Most users outside Qalmi-based Nastaliq work could do without **Nastaliq
Connections** in the main menu. Consider offering it with specialist tools.
It writes real contextual rules. **Highest & Lowest Glyphs** could move
into Proof Studio if one action still opens the exact extreme layers.
No remaining launcher is just a demonstration.

### Offline verification

- The final single-process suite passed 4,198 tests with four skips.
  Three audits need original source files and Spacing Preview has no
  selection read to check. The single-process run caught stale selection
  bindings after module reloads. The anchor fixture now supplies the
  selection to both windows' actual Tool classes. The separate coverage
  run measured 96% across launchers, 100% for Layer Manager and at least
  85% for every launcher.
- The menu check, repository docs build, 43 pipeline tests, 18 legacy
  docs tests and whitespace check passed. Verified 47 source snapshots,
  page hashes, index links and the retired page's absence. The changed
  Layer Manager page correctly omits an immutable source link until
  committed. No new Ruff findings in the changed Python files.
- The checkout refused the Git index lock. Used a temporary index for
  `git rm`, leaving all changes unstaged. No FontLab session, native
  Undo or installation check. The documented minimum is FontLab App
  1.2.44 or later. Testing used the frozen branch revision above.

## Issue 280 T14rm4 — 2026-12-23

**48 commands in 14 categories, down from 66.** Checked Scriptmix
`98521eb8` against the T28a and T28b maps and App
`b7c590c58d8e6a3826ca38287b00b029e0de8745`, the starting tip of
`issue280`. The tests imported the exported package and test helpers
from that commit. All 17 studio replacements have menu launchers.
Integrating sticker removal resolved the remaining cleanup gap. None
of the 18 requested commands needed to stay separate.

| Category | Before | After |
| --- | ---: | ---: |
| Anchors | 7 | 3 |
| Cleanup | 2 | 1 |
| Components | 11 | 2 |
| Contours | 10 | 10 |
| Features | 2 | 2 |
| Font Info | 2 | 2 |
| Guides | 4 | 1 |
| Kerning | 3 | 3 |
| Masters | 10 | 9 |
| Metrics | 3 | 3 |
| Names | 3 | 3 |
| Proof | 4 | 4 |
| Reports | 4 | 4 |
| Utilities | 1 | 1 |

### Workflows and regression checks

The [A–Z lookup](src_docs/md/moved.md) gives the tab and action for
each of 128 former commands. All 18 new aliases point to the corresponding
launcher. The App tests below identify matching checks at the pin. The
test totals cover Scriptmix and its documentation.

- **Anchors.** Cloud View and Rename Bulk moved to Anchor Studio →
  Overlays and Rename & delete. Copy Anchors From Glyph moved to Anchor
  Transfer → From glyph and Mark Attachment Preview to Mark Attachment →
  Mark preview. The anchor, copy, menu polish and S5 tests exercise redraw,
  stale geometry, source changes, delayed typing and blocked dependencies.
  App counterparts include `test_cloud_when_anchor_changes_then_redraw_every_master`,
  `test_rename_whole_font_waits_then_lists_blocked_dependencies_first`,
  `test_from_glyph_when_source_changes_then_clear_preview_and_completion`
  and `test_preview_when_display_drifted_then_refuse_cached_paint`.
- **Components.** Component Studio covers recipes, offset copying, all
  three decomposition scopes, reference replacement, locations and locks.
  Component Audit → Nested handles Nested Finder. S4, G5 and writer tests
  exercise the panels and writes, including stale data on retry and 501
  writes from a 500-row preview. See App `test_large_plan_writes_every_layer_once_beyond_preview`,
  `test_decompose_when_named_then_subtree_flattened_on_all_masters_and_kept_rows`,
  `test_decompose_when_serif_scope_then_only_serif_bases` and
  `test_nested_when_over_500_then_recheck_tail_and_unnest_all_in_one_step`.
- **Guides and backgrounds.** Guide Studio → Create supports grids,
  named font guides and metric lines. The guide tests cover the outline
  and frame, changed selection, negative offsets, paint failure and
  duplicate prevention. Background Tools → Transform handles scale and
  shift. G1 checks both mask forms, protected layers, readback and rounded
  shifts that leave the outline unchanged. See App
  `test_grid_live_outline_frame_and_failed_paint_disarms_apply`,
  `test_named_guide_lists_font_guides_and_adds_once_per_target`,
  `test_metric_presets_use_each_master_and_guard_against_changed_levels`
  and `test_transform_counts_only_changes_persisting_after_notification`.
- **Delete Stickers.** In Start From Scratch select All masters and
  Stickers alone. Choose Master layers or All layers including backgrounds,
  then Preview and Clear stickers. App preview and removal include
  per-layer counts, masks, unassociated layers, protected skips and actual
  deletions. Whole font requires confirmation and rechecks the preview.
  Current-master and combined cleanups retain their single Undo transaction.
  G2 covers the new flow. See App `test_masks_and_protected_layers_show_their_own_counts`
  and `test_confirmation_rechecks_preview_before_deleting`.
- **Show All Layers** opens immediately. The menu test covers selected
  and active Glyph slots, repeats, Font selection, exact layer names, row
  breaks, hidden masks and empty input. It rejects a modal prompt. The
  single strip, its G18 time budget and its layout chooser checks retired
  together. The row proof retains the App deadline. See App
  `test_actual_full_original_proof_preserves_order_mixed_layers_repeats_newlines`.

Removed checks specific to deleted launcher text, standalone windows
and their widget doubles. Replaced the 700-character minimum with a
check for usage guidance and Undo or unchanged state. All 48 descriptions
and both indexes now describe the current actions. The original NOTICE
text is intact. Added the Apache-2.0 notices, sample references and
credits for Fernando Díaz, Reset Type Studio and Pedro Arilla.

### Offline verification

- Menu check passed. The full suite passed 4,205 tests with four skips
  (three optional original-source audits and one inapplicable Spacing
  Preview selection case). Branch coverage was 96% overall across launchers,
  at least 85% per file. All 43 dialogs passed the offscreen F1 check.
- The repository build and 43 pipeline plus 18 legacy docs tests passed.
  Checked 48 source snapshots and hashes, retired routes, links, ordered
  lookup rows and credits. The generator leaves trailing whitespace in
  `docs/index.html` and `docs/moved.html`. Authored changes pass the
  whitespace check. No new Ruff findings in changed Python files.
- The checkout refused the Git index lock. Removal used a temporary
  index and left the checkout changes unstaged. No FontLab session,
  installed-menu check, native Undo/Redo or publication.

## Issue 280 T14rm3 — 2026-12-23

**66 commands in 14 categories, down from 74.** Compared Scriptmix
`623a5f643f88ac37ea651fdc5434be285d6388b9` with the T27d and T27f maps
and App `32f7b3b4409fbafc835fba551280b1775697739c`. Tests imported a
frozen export of that commit's package and required App test helpers.
Seven studio replacements and the duplicate Masters proof command moved.
The [A–Z lookup](src_docs/md/moved.md) has 110 entries. All eight old
paths have one destination in `covers`, with all earlier mappings retained.

| Category | Before | After |
| --- | ---: | ---: |
| Anchors | 7 | 7 |
| Cleanup | 2 | 2 |
| Components | 11 | 11 |
| Contours | 10 | 10 |
| Features | 2 | 2 |
| Font Info | 2 | 2 |
| Guides | 5 | 4 |
| Kerning | 3 | 3 |
| Masters | 14 | 10 |
| Metrics | 3 | 3 |
| Names | 3 | 3 |
| Proof | 4 | 4 |
| Reports | 7 | 4 |
| Utilities | 1 | 1 |
| **Total** | **74** | **66** |

### One exception to T27d

**Keep Duplicate Current Layer.** Layer Manager → Backups → Back up
now handles displayed layers, inventory, collisions and active-layer
preservation. It loses the ability to finish typing a suffix before a
whole-font check. On a synthetic 5,001-glyph font with 5,003 layers,
four keystrokes in Current master read 20,012 layer records. Six in All
masters read 30,018. The standalone panel uses editingFinished and
reuses captured facts. The App connects textChanged to redraw, and
`DuplicatePanel.plan` scans on each redraw. Reuse the snapshot while
typing and recheck before writing. Retain the G1, S8 and fact-reuse checks.

### Replacements and regression checks

The App tests named below are counterparts at the pin. The gate ran the
Scriptmix tests against that package.

- **Suggest Zones From Overshoots** moved to Vertical Metrics → Zones.
  Z1 exercises H/O and x/o, scope, zone identity, refusals, one write and
  reporting both success and reload failure. See App `test_studio_vertical_metrics.py`,
  `test_zones_when_reload_fails_after_write_then_show_both_results`.
  Calculate reads names only, so the former note warning was retired.
  See `test_calculate_when_measuring_and_applying_then_preserve_glyph_note`.
- **Master Twins** and **Set Intermediate Layer** moved to Layer Manager →
  Copy → Twins and Intermediate. G9 exercises four content switches, kept
  rows, scope and history. G7 exercises axis precision, interpolation,
  partial additions and readback. Its panel test replaces the separate
  Intermediate planning-hook check. App `test_studio_layer_manager.py`
  includes `test_layer_controls_reuse_scans_until_refresh_and_recheck_before_apply`.
- **Interpolation Preview** moved to Interpolation Doctor → Preview.
  `test_readonly_tail.py` exercises both master choices, slider, overlay,
  stale geometry, cache corruption and paint failures. App
  `test_studio_interpolation_doctor.py` includes
  `test_preview_when_options_or_cache_change_then_refuse_before_paint`.
- **Empty Glyphs**, **Label Statistics** and **Unicode Coverage** moved
  to Font Audit → Empty, Overview and Coverage. The two report suites'
  cases now run together in `test_cov_b_reports.py` against the App model
  and tabs. Checks include spaces, missing masters, colour and suffix
  selection, duplicate encodings, outliers, failed display and recovery.
  All 338 Unicode block definitions matched. See App
  `test_studio_font_audit.py::test_report_when_display_fails_after_one_row_then_clear_and_refuse`.
- **Show All Layers** now offers One row per glyph (default) or Single
  strip in Proof. G18 and `test_show_all_layers_menu.py` check both buttons,
  cancellation, selected and active Glyph slots, Font selection, repeated
  occurrences, exact names and per-glyph strip deadlines. App
  `test_show_all_layers_native.py::test_actual_full_original_proof_preserves_order_mixed_layers_repeats_newlines`
  covers row breaks.
- Removed obsolete file, header, standalone startup, warning and separate
  window ownership assertions. The shared windows own tab teardown.
  Updated the 22 failing baseline cases for names-only bounds scans,
  coordinate-bearing anchors and delivery's linked-metrics result.

### F1 help and credits

The menu-driven offscreen test opens all 62 dialogs, checks that controls
exist and calls `missing_help`, including hidden controls. Four direct
actions have no dialog. In addition to Font Guides Panel, Metric Reference
Lines and Delete Stickers, the sweep found gaps in four anchor dialogs,
seven component dialogs, Grid Generator, Duplicate Current Layer and
Transform Background. The last also needed an explicit scripting import
to open first in a fresh session. The shared dialog launcher calls
`polish` after construction. The new Proof chooser calls it directly.

NOTICE retains all prior text, including Giuseppe Salerno / Resistenza
Type, Reza Bohloul (no upstream licence declared) and Alex Slobzheninov.
Added a cross-reference for all eight Apache-2.0 Scriptmix files, including
the author's zones_from_glyphs.py sample. Both docs copies match NOTICE.

### What still blocks consolidation

These are the remaining small tools and overlapping workflows. Earlier
reproductions are recorded under T14rm2. The pin's linked-metrics changes
do not replace those controls or remove the preview limits.

| Tool | What a replacement must preserve |
| --- | --- |
| Cloud View | Clear the previous drawing when switching anchors. |
| Mark Attachment Preview | Reject stale geometry before painting. |
| Copy Anchors From Glyph | Clear stale rows, completions and Copy after a source change. |
| Rename Bulk | Wait for typing to pause and identify blocked dependencies before applying. |
| Delete Stickers | Show counts per layer, including masks and unassociated layers, protected skips and actual removals. |
| Start From Scratch | Combine several cleanup operations in one confirmed Undo step. |
| Build From Recipes, Copy Offsets Between Masters, Decompose, Decompose Named Components, Decompose Serif Components, Replace Reference, Set Component Locations, Unlock Lock | Component Studio still caps previews at 500 rows. Even one glyph can exceed that. |
| Nested Finder | Component Audit's Unnest shares the batch limit. |
| Outline Compatibility | Keep numbered contour order, start and direction indicators and sortable node counts. |
| Font Guides Panel | List font-guide names and add a single named glyph guide. |
| Metric Reference Lines | Use each master's own metric levels with a signed offset. |
| Grid Generator | Draw the grid over the outline and ascender/descender frame. |
| Display Next Layer, Display Previous Layer | Keep independent per-slot cycling and keyboard shortcuts. |
| Selection Layer Navigator | Keep coordinated stepping by layer name or axis. |
| Duplicate Current Layer | Avoid whole-font scans while editing the suffix, as measured above. |
| Use Layer As Master | Promote the layer actually shown in each slot, with masks and conflict checks. Layer Manager uses one layer choice. |
| Reorder Shapes | Apply one reference permutation across matching layers while preserving shape groups. |
| Transform Background | Count actual changes after rounding. A 0.25-unit move can leave all points unchanged. |
| Glyph Grid | Compare outlines across glyphs and masters at one scale. |
| Highest & Lowest Glyphs | Open the exact extreme layers together, including ties. |
| Show All Layers | Preserve both proof layouts and repeated occurrences. |
| Live Glyph Info | Follow the edited glyph with a pause option. |
| Magic Remover | Keep a selected detail everywhere if any compatible layer needs it. |

### Verification

- Full Python 3.11 suite in four parts against the frozen App passed
  4,319 tests (712 + 2,718 + 613 + 276). Three optional original-source
  audits and one inapplicable Spacing Preview selection check skipped.
  Coverage including branches ranged from 87% to 100% across all 20
  changed scripts, 94% combined.
- `python menu_layout.py`, `sh src_docs/build.sh`, 43 pipeline tests
  and 18 legacy docs tests passed. Verified 66 Markdown and HTML hashes,
  matching source snapshots, eight retired page pairs absent and the
  sorted lookup. Ruff found 57 existing findings in touched files and
  no increases by file, rule or message. Independent source review passed.
- The checkout denied `.git/index.lock`. Ran `git rm` with a temporary
  index, leaving deletions unstaged. No commit, push, tag, installation
  or publication. No FontLab session. Native F1 balloons, proof rendering,
  Undo/Redo and save/reopen still need installed verification.

## Issue 280 T14rm2 — 2026-12-23

Reviewed Scriptmix `25c95eadea8ef63dfb89028087e6098acd900736` against App
`46c71bfbaf694837dfd7569575e6bb5d7dbf462e`, HEAD at the start of the round.
Used the T15 map from `bb6b8e8` and checked the current labels at the pin.
The broadcast tab is now **Selection to all glyphs**.

Of the 43 T16-a rows, 27 REMOVE and two KEEP entries moved, 13 REMOVE
entries stayed, and Delete Stickers stayed as requested by the TSV.
Six of the eight additional T15 commands moved. The [A–Z table](src_docs/md/moved.md)
now contains 102 old names including both Bracket Layers and Components routes.
All 35 newly removed paths lead to one of ten existing launchers in
`Scripts/`. All earlier `covers` mappings remain intact.

| Category | Before | After |
| --- | ---: | ---: |
| Anchors | 23 | 7 |
| Cleanup | 4 | 2 |
| Components | 19 | 11 |
| Contours | 10 | 10 |
| Features | 2 | 2 |
| Font Info | 2 | 2 |
| Guides | 9 | 5 |
| Kerning | 3 | 3 |
| Masters | 17 | 14 |
| Metrics | 3 | 3 |
| Names | 3 | 3 |
| Proof | 5 | 4 |
| Reports | 8 | 7 |
| Utilities | 1 | 1 |
| **Total** | **109** | **74** |

### KEEP decisions

| Standalone command | Reason to retain it |
| --- | --- |
| Anchors → Cloud View | Changing from top to bottom left the old top drawing visible in Anchor Studio. The drawing guard accepted the old coordinates. |
| Anchors → Mark Attachment Preview | The studio lacked a pre-paint check. The preview still used width 500 after the source changed to 501. |
| Anchors → Copy Anchors From Glyph | When the source width changed from 500 to 700, Anchor Transfer refused the write but left Copy enabled, two stale rows and the old completion list. The original clears them. |
| Anchors → Rename Bulk | The original waits 250 ms after typing before a whole-font scan and names blocked automatic dependencies in preview. The studio rescanned 5,003 layers on each keystroke and omitted the blocked-base warning in preview. |
| Components → Build From Recipes, Copy Offsets Between Masters, Decompose, Decompose Named Components, Decompose Serif Components, Replace Reference, Set Component Locations, Unlock Lock | Component Studio refuses more than 500 preview rows. The old writers can process the full batch. A single glyph with 501 components decomposed in one history notification. The studio refused it, and selecting fewer glyphs was impossible. |
| Components → Nested Finder | Component Audit's Unnest action has the same 500-row limit. |
| Cleanup → Delete Stickers | Preserving the per-layer preview, masks, unassociated layers, protected skips and actual removal counts requires a separate scan and writer beyond the small checklist change. |
| Guides → Grid Generator | Guide Studio lists coordinates but lacks the live grid over the outline and ascender/descender frame. |
| Masters → Transform Background | With a rounded 0.25-unit shift the studio claimed one change even though the three x coordinates stayed at 0, 100 and 50. The original counts persisted changes after notification. |

### Background cleanup

Start From Scratch now uses the App background table and one shared
`Backend.apply` for **Whole font → All masters → Backgrounds only**. Master
layers and All foreground layers replace Clear Master Backgrounds and
Clear All Layer Backgrounds. Other selections still use the existing combined
cleanup. The change adds 79 lines and removes 16. The confirmation defaults
to No. Changing scope or source during confirmation produced zero history
operations in independent checks. Each successful scope produced one final
notification containing the foreground layer and glyph on App's font double.

### Tests and credits

Removed four launcher-only files, `test_anchor_duplicates_menu.py`,
`test_background_clear_menu.py`, `test_component_recipe_menu.py` and
`test_perpendicular_guides.py`. Removed import, dispatch and old-menu presence
checks from mixed suites where the standalone window no longer exists.
Kept the original Copy Anchors From Glyph and Rename Bulk regression checks.
The following App test names refer to the pinned source.

- S5, G11 and `test_cov_a_writers` exercise the anchor studios, actual
  planners, file handling, stale sources, pending dates and single batches.
  Cross-font and reach-tool checks retain attribution and surviving launches.
  App counterparts include `test_studio_anchor_studio.py` tests
  `test_align_tab_when_each_tool_applied_then_labelled_steps`,
  `test_cleanup_tab_opens_complete_duplicate_finder_and_keeps_mark_cleanup`
  and `test_overlays_tab_when_shown_then_reads_only`.
  `test_studio_anchor_transfer.py` covers
  `test_fonts_when_options_changed_then_passed_unchanged`,
  `test_mirror_when_only_missing_or_no_targets_or_one_master_then_original_rules`
  and `test_apply_when_opening_font_or_master_changed_then_refused`.
  `test_studio_mark_attachment.py` has
  `test_cursive_when_get_sample_then_new_file_only_output_and_no_history`
  and `test_align_when_applied_all_masters_then_one_labelled_step_and_offsets`.
- `test_components`, S4, G1, G2, the default-figure and bracket suites now
  check Component Audit, Mark Attachment, Glyph Labels and Derived Glyphs.
  Preserved CSV, grouped selection, refusal, family settings, legacy geometry
  keys and Close checks. Added the 501-component case to S4. App has
  `test_studio_component_audit.py` tests
  `test_graph_when_opened_then_shared_panel_without_history`,
  `test_brackets_when_opened_then_original_report_text_and_refresh` and
  `test_brackets_open_proof_when_displayed_context_changed_then_refused`,
  `test_studio_component_studio.py::test_dump_when_pressed_then_read_only_recipes_and_summary`,
  `test_wp07_labels_browser_routes.py::test_different_colours_preview_apply_and_stale_refusals`
  and `test_studio_derived_glyphs.py::test_unicase_when_declined_or_changed_then_no_write`.
- `test_guide_rewrite` checks the real Copy, Edit and Clear tabs. See
  `test_guide_studio.py::test_perpendicular_selected_nodes_and_component`.
  G1 and S8 check the selection and copy tabs, stale plans, mask ownership,
  partial writes and notifications. App has
  `test_background_outline.py::test_copy_when_masks_exist_then_replace_or_append_without_touching_body`
  and `test_background_broadcast.py::test_whole_contours_replace_backgrounds_in_current_master_in_one_step`.
  G2 checks both checklist scopes, cancellation, a confirmation race and
  a single writer call. All 15 pinned `test_background_clear_native.py`
  tests passed offline, including `test_success_removes_entire_original_object_only_and_one_final_batch`.
- Adjusted fixture signals and maximum length for Spacing Studio, activated
  the lazy Unreferenced tab, passed the Calculate deadline and checked
  Regular then Bold in font order. The queued-update checks now assert
  the user-facing date warning and affected count in place of the issue number.

Checked the 35 removed headers and descriptions against NOTICE. Preserved
Simon Cozens (MIT), Fernando Díaz and Reset Type Studio, Pedro Arilla,
Georg Seifert, Rainer Erich Scheichelbauer and the FontLab sample credits
(Apache-2.0), plus Vassil Kateliev's upstream MPL-2.0 attribution and the
independent implementation note. Added explicit Apache-2.0 entries for
Duplicate Anchor Rings and Component Graph. Both NOTICE downloads match
the repository bytes. Frozen provenance and full licence texts are unchanged.

### Verification

- Four-part Python 3.11 run against the pinned App source in the existing
  runtime environment passed 4,308 tests (724 + 2,555 + 733 + 296).
  Three optional original-source audits and one inapplicable Spacing Preview
  selection check skipped. Coverage including branches reached 93% for
  Start From Scratch and 100% for each of the four other changed scripts.
- `python menu_layout.py` and `sh src_docs/build.sh` passed. The strict
  build produced 74 matching Markdown and HTML source hashes, no pages
  for the 35 retired entries and all 102 lookup routes in alphabetical order.
  All 43 pipeline and 18 legacy docs tests passed. Ruff 0.17.5 found
  existing issues in changed files. Comparing diagnostics with the starting
  commit found no increases per file, rule and message.
- The checkout blocked `.git/index.lock`. Used `git rm` with a temporary
  index and left the checkout index unchanged. No commits, tags, pushes,
  installation, FontLab session or publication. Native Undo/Redo, reopened
  fonts and installed menu behaviour remain unverified.

### Type designer's menu review

Reviewed all 74 remaining entries. These are recommendations only. No
standalone demo or purely trivial command stood out.

| Overlap | Recommendation |
| --- | --- |
| Masters and Proof → Show All Layers | Highest priority. Keep one Proof command with a single strip or a row per glyph. Preserve repeated occurrences, active Glyph-window slots, Font-window selection and exact layer names. |
| Display Next Layer and Display Previous Layer vs Selection Layer Navigator | Keep both keyboard shortcuts. The navigator should offer the same independent per-slot cycling before replacing them. |
| Font Guides Panel and Metric Reference Lines vs Guide Studio | Add named single guides and per-master metric presets to Create. Preserve the font-guide name list and offsets. Keep Grid Generator until the overlay is available. |
| Outline Compatibility and Interpolation Preview vs Interpolation Doctor | Consolidate after preserving the numbered order view, sortable node counts and stale blend checks. |
| Duplicate Current Layer, Master Twins, Set Intermediate Layer and Use Layer As Master vs Layer Manager | Preserve displayed non-master copies, fast control changes and per-slot mask and duplicate choices before merging. |
| Empty Glyphs, Label Statistics and Unicode Coverage vs Font Audit | Consolidate once a failed redraw reliably clears partial results. |
| Suggest Zones From Overshoots vs Vertical Metrics | Merge when a failed refresh after a successful write reports both outcomes. |
| Delete Stickers, the retained anchor and component commands, Grid Generator and Transform Background | Fold into their respective checklist or studios after the specific gaps above close. |

Glyph Grid compares outlines at a common scale. Live Glyph Info follows
edits. Highest & Lowest Glyphs opens exact extreme layers. Keep these
distinct from static tables. Magic Remover's cross-master safety also
justifies its standalone command.

## Issue 280 T14b — 2026-12-23

Reviewed the scripts at `0eb48efb` and their destination code at App
`03cce5e871681ad0c9b7ec79e8c4ca022f6c7840`. Group b contributed 24 removals
and 10 retained tools (five marked KEEP and five exceptions). Group c
contributed 43 removals and three exceptions. Each of the 67 removals has
a launcher, a `covers` entry and a [tool, tab and action](src_docs/md/moved.md).
Feature Authoring, Kerning Studio and Vertical Metrics inherited eight
earlier aliases from Feature Explorer, Kerning Proof and Font Metrics.

| Category | Before | After |
| --- | ---: | ---: |
| Anchors | 24 | 23 |
| Cleanup | 6 | 4 |
| Components | 20 | 19 |
| Contours | 10 | 10 |
| Features | 3 | 2 |
| Font Info | 3 | 2 |
| Guides | 9 | 9 |
| Kerning | 4 | 3 |
| Masters | 29 | 17 |
| Metrics | 4 | 3 |
| Names | 3 | 3 |
| Proof | 32 | 5 |
| Reports | 28 | 8 |
| Utilities | 1 | 1 |
| **Total** | **176** | **109** |

### KEEP despite REMOVE

| Script | What the replacement still needs |
| --- | --- |
| Guides → Suggest Zones From Overshoots | Preserve both the successful write and the failed reload warning. Vertical Metrics overwrites the reload error with success in `zones.py`. See `test_issue122_Z1.py`. |
| Masters → Duplicate Current Layer | Duplicate the displayed non-master layer, including backup slots such as `Regular@ old`. Layer Manager's duplicate plan only handles masters. See `test_issue122_G1.py`. |
| Masters → Master Twins | Reuse the glyph catalogue and automatic-layer facts on master changes. The studio scans again on redraw, which matters on large fonts. See `test_issue122_G9.py`. |
| Masters → Set Intermediate Layer | Reuse automatic-layer facts on control changes. The same redraw path rescans the font. See `test_panel_fact_reuse.py`. |
| Masters → Interpolation Preview | Reject a stale blend after a blocked slider signal or a corrupted cache before repainting. The studio rechecks geometry only. See `test_readonly_tail.py`. |
| Reports → Empty Glyphs | Clear partial results on display failure. Font Audit left “period” visible in the offscreen check. |
| Reports → Label Statistics | Clear partial results on display failure. Font Audit left “Unmarked” visible. |
| Reports → Unicode Coverage | Clear partial results on display failure. Font Audit left “Basic Latin” visible. |

The three report checks forced a failure after drawing one row and allowed an
empty redraw. Selection was disabled but the row remained. The original checks
remain in `test_reports.py`, `test_report_batch2.py` and `test_cov_b_reports.py`.

The five TSV KEEP decisions stand. Outline Compatibility has Contour Order
View and sortable counts. Display Next Layer and Display Previous Layer cycle
independent slots. Reorder Shapes supports a permutation. Use Layer As Master
keeps per-slot choices for duplicates and masks.

### Test migration

Removed 12 files that checked retired menu entries or thin launcher dispatch.
Under `tests/` these were `test_crossfont_reports.py` and the
`test_*_menu.py` files for `dangerous_offcurves`, `kerning_symmetry`,
`master_point_counts`, `near_miss`, `point_counts`, `vertical_metrics`,
`wp08_master_structure_audit`, `wp08_metric_reports`, `wp08_nodes_near_zones`
and `wp08_open_contours`, plus `test_report_pair_menus.py`. Mixed suites
dropped obsolete presence, launcher syntax and dispatch expectations.

The following checks now use App providers or panels. Named App tests are
existing counterparts at the pin, identified by source inspection. The run
below covers Scriptmix's suites.

- `test_masters`, `test_anchors`, `test_components`, `test_master_angles`,
  `test_layer_compatibility`, `test_issue122_S1/S2` and `test_readonly_tail`
  exercise Interpolation Doctor, Vertical Metrics, Advance Widths and Font
  Audit. They cover stale selection, heights, marks, angles, both chart modes,
  repeated paint failure, recovery and close. App's `test_studio_interpolation_doctor.py`
  includes `test_select_when_filtered_then_only_visible_results_and_double_click`,
  `test_reports_when_repeated_then_preserved_and_independently_refreshable`,
  `test_report_node_when_b_and_e_then_literal_text`,
  `test_report_why_when_foreground_layers_then_adjacent_pairs_literal`,
  `test_report_points_when_extra_layers_then_stored_foreground_literal` and
  `test_report_master_points_when_extra_layers_then_master_layers_only`.
  See also `test_studio_vertical_metrics.py::test_reporter_when_compared_then_reads_every_open_font_and_writes_nothing`
  and `test_studio_vertical_overview.py::test_overview_when_source_changes_then_double_click_clears_and_refuses`.
- `test_issue122_S8/C5/G9` exercise Layer Manager's CopyMastersPanel,
  RestorePanel, TickPanel and EmptyPanel, backup discovery, shell history,
  Spacing Studio reference sync and DeliverGlyphsPanel. App checks include
  `test_fontui_appshell.py::test_shell_when_tabs_built_then_titled_and_closed_with_shell`,
  `test_shell_when_disconnect_refused_then_close_button_can_retry`,
  `test_studio_layer_manager.py::test_show_when_opened_then_five_task_tabs_about_preview_and_masters`
  and `test_studio_spacing_studio.py::test_reference_tab_when_copy_and_sync_then_reference_excluded_and_labels`.
- `test_proof`, the context, kerning and random proof suites,
  `test_issue122_G3/G10`, `test_master_text_menu`, `test_text_filter` and
  `test_layer_extrema` check mode, order, text, settings, refusals, paint
  recovery and scope through the surviving tools. App also has
  `test_extrema_dialog.py::test_scope_before_first_scan_and_on_repeat_keeps_exact_coordinates`
  and `test_studio_proof_studio_part2.py::test_tab_when_closed_then_context_cancelled`.
- The report suites, case coverage, smallcap consistency, common glyphs,
  additional audits and WP08 now target Font Audit, Geometry Audit,
  Diagram, Character Consistency and the revision tab factory. See App's
  `test_studio_font_audit.py::test_glyph_table_tab_when_selection_then_default_scope_copy_and_export`,
  `test_wp08_open_contours.py::test_display_failure_clears_rows_and_disables_selection`,
  `test_wp08_snapshot_audit.py::test_geometry_tabs_help_selection_and_opening_one_handle_layer`
  and `test_wp08_revision_metrics.py::test_revision_routes_when_built_then_each_tab_binds_its_own_owner_pair_and_status`.
- WP03, WP07, `test_font_info` and `test_cov_a_fontinfo` use the current
  launchers and dialogs. The proof fixture opens Kerning Studio's Pair
  Editor for all three tasks. App has `test_studio_kerning_proof.py::test_studio_pair_editor_routes_proof_tasks_with_six_tabs`.
  Updated fixtures for lock fields, package identity, bounds, visible rows
  and diagram connections. The optional master provenance check reads the
  four original blobs via `menu_bytes` at `8022be9c`, identical to `0eb48efb`.

### Credits and verification

Checked the removed headers and docstrings against NOTICE. Added Rainer Erich
Scheichelbauer's two mekkablue workflow credits, clarified Luke Prowse's
MasterBlaster fallback values and retained both licence notices. Recorded
the combined reports' Fernando Díaz and Reset Type Studio, Simon Cozens and
Pedro Arilla credits. Retained Alex Slobzheninov, Jens Kutilek, Reza Bohloul
(independent implementation, no declared source licence), rsztype, sample
and proof-text credits. Full licence texts and frozen provenance remain intact.
The source and generated NOTICE downloads match NOTICE byte for byte.

- Four-part Python 3.11 offline suite with pinned App source and existing
  environments passed 4,531 tests. Four skips cover three optional original
  source audits and one inapplicable Spacing Preview selection check.
  The coverage repeat passed with all 118 statements and 34 branches covered
  across the 13 changed launchers.
- `python menu_layout.py` passed. `sh src_docs/build.sh` regenerated the site.
  All 43 pipeline and 18 legacy docs tests passed. Checked every moved route,
  the old aliases, removed pages and all 109 script hashes in Markdown and HTML.
- The checkout disallowed creating `.git/index.lock`. Used `git rm` with a
  temporary index. The final deletions are unstaged. No commit, push or tag.
- No FontLab session, installation or publication. Vertical Metrics reads
  `flGlyph.fgGlyph.unicodes` when opening Calculate, which may clear the
  note mirror. Check note preservation on a copy before native acceptance.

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

PLAN and TODO retain the installed, history, save/reopen and delivery checks. D43 native admission remains held. Issue 123 remains paused. The previous round log is available at `5d066804:WORK.md`.
