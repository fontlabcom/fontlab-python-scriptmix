---
this_file: WORK.md
---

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
