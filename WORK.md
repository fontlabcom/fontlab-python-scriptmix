---
this_file: WORK.md
---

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
