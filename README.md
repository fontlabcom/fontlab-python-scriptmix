---
this_file: README.md
---

# FontLab practical scripts

Use these 47 tools in FontLab 9 to draw and space letters, check interpolation and proof a family. Choose a tool below for its controls and Undo behaviour. Hold F1 over a control in FontLab for help.

[Find a former script](src_docs/md/moved.md) · [Browse the catalogue](src_docs/md/scripts/index.md) · [Install](#requirements-and-installation)

The tools span 14 categories. The 31 demonstration scripts are now in [FontLab Python Examples](https://github.com/fontlabcom/fontlab-python-examples/tree/main/Scripts). To find an old script, see [Where did my script go?](src_docs/md/moved.md).

## Metrics

- **[Spacing Studio](<Scripts/Metrics/Spacing Studio.py>)** — Balance sidebearings and judge spacing in unkerned text.
- **[Advance Widths](<Scripts/Metrics/Advance Widths.py>)** — Compare widths, make figures tabular or give marks zero advance.
- **[Vertical Metrics](<Scripts/Metrics/Vertical Metrics.py>)** — Compare heights across masters and set alignment zones.

## Proof

- **[Proof Studio](<Scripts/Proof/Proof Studio.py>)** — Make spacing strings, find words and compare text across masters.
- **[Glyph Grid](<Scripts/Proof/Glyph Grid.py>)** — Compare selected glyphs across masters at one scale.
- **[Show All Layers](<Scripts/Proof/Show All Layers.py>)** — Open a proof of all foreground layers, one row per glyph.
- **[Highest & Lowest Glyphs](<Scripts/Proof/Highest & Lowest Glyphs.py>)** — Find the drawings that extend furthest above and below the baseline.

## Masters

- **[Interpolation Doctor](<Scripts/Masters/Interpolation Doctor.py>)** — Find incompatible masters and preview the blend before making repairs.
- **[Layer Manager](<Scripts/Masters/Layer Manager.py>)** — Back up, restore, copy and clean up glyph layers.
- **[Background Tools](<Scripts/Masters/Background Tools.py>)** — Copy outlines to backgrounds or scale and shift existing backgrounds.
- **[Selection Layer Navigator](<Scripts/Masters/Selection Layer Navigator.py>)** — Compare matching layers by name or step along a design axis.
- **[Display Next Layer](<Scripts/Masters/Display Next Layer.py>)** — Step forward through each selected glyph’s layers within its master.
- **[Display Previous Layer](<Scripts/Masters/Display Previous Layer.py>)** — Step back through each selected glyph’s layers within its master.
- **[Use Layer As Master](<Scripts/Masters/Use Layer As Master.py>)** — Promote a displayed backup or alternate to replace its master drawing.
- **[Reorder Shapes](<Scripts/Masters/Reorder Shapes.py>)** — Match shape order across layers without rearranging individual contours.

## Contours

- **[Outline Doctor](<Scripts/Contours/Outline Doctor.py>)** — Find and fix outline problems across glyphs and masters.
- **[Outline Compatibility](<Scripts/Contours/Outline Compatibility.py>)** — Compare contour order and node counts before interpolation.
- **[Align and Nudge](<Scripts/Contours/Align and Nudge.py>)** — Line up, distribute or move nodes with their handles.
- **[Curve Editor](<Scripts/Contours/Curve Editor.py>)** — Convert lines and curves, retract handles or simplify outlines.
- **[Transform Studio](<Scripts/Contours/Transform Studio.py>)** — Slant, rotate or reflect drawings and adjust ascenders.
- **[Node Editor](<Scripts/Contours/Node Editor.py>)** — Duplicate nodes or inspect their coordinates while drawing.
- **[Contour Selection](<Scripts/Contours/Contour Selection.py>)** — Select whole contours, runs of nodes or tiny shapes.
- **[Derived Glyphs](<Scripts/Contours/Derived Glyphs.py>)** — Build small caps, figures and variants from existing glyphs.
- **[Hint Tools](<Scripts/Contours/Hint Tools.py>)** — Add or remove PostScript hints on selected layers.
- **[Shape Generators](<Scripts/Contours/Shape Generators.py>)** — Cut ribbons into strips, punch holes or turn curves into angular outlines.

## Anchors

- **[Anchor Studio](<Scripts/Anchors/Anchor Studio.py>)** — Place, align and rename anchors across masters.
- **[Anchor Transfer](<Scripts/Anchors/Anchor Transfer.py>)** — Reuse anchors from glyphs, masters, other fonts or a CSV file.
- **[Mark Attachment](<Scripts/Anchors/Mark Attachment.py>)** — Check mark placement, align components and add cursive anchors.

## Components

- **[Component Studio](<Scripts/Components/Component Studio.py>)** — Build composites, replace bases and edit or decompose components.
- **[Component Audit](<Scripts/Components/Component Audit.py>)** — Trace component use and find missing bases or nested composites.

## Kerning

- **[Kerning Studio](<Scripts/Kerning/Kerning Studio.py>)** — Edit kerning pairs across masters and judge the result in context.
- **[Kerning Browser](<Scripts/Kerning/Kerning Browser.py>)** — Compare pairs, classes and exceptions across masters.
- **[Kerning Batch](<Scripts/Kerning/Kerning Batch.py>)** — Round, scale, limit or copy kerning across masters.

## Reports

- **[Font Audit](<Scripts/Reports/Font Audit.py>)** — Find empty glyphs, missing case partners and gaps in Unicode coverage.
- **[Geometry Audit](<Scripts/Reports/Geometry Audit.py>)** — Find open contours, near misses and risky handles.
- **[Live Glyph Info](<Scripts/Reports/Live Glyph Info.py>)** — Watch widths, sidebearings and bounds across masters as you draw.
- **[Font Revision Comparison](<Scripts/Reports/Font Revision Comparison.py>)** — Compare glyph sets and composite construction in open fonts.

For a JSON checklist of contour problems, see FontLab Python Examples → Tools → [Path Problem Report](https://github.com/fontlabcom/fontlab-python-examples/blob/main/Scripts/Tools/Path%20Problem%20Report.py).

## Names

- **[Glyph Identity](<Scripts/Names/Glyph Identity.py>)** — Rename glyphs, change suffixes and resolve duplicate Unicode values.
- **[Glyph Labels](<Scripts/Names/Glyph Labels.py>)** — Add notes, tags and colour marks to groups of glyphs.
- **[Character Consistency](<Scripts/Names/Character Consistency.py>)** — Check character coverage, case pairs and style links.

## Guides

- **[Guide Studio](<Scripts/Guides/Guide Studio.py>)** — Create grids and named or metric guides, then copy them between masters.

## Font Info

- **[Font Identity](<Scripts/Font Info/Font Identity.py>)** — Update names, credits and versions or make trial fonts from exported files.
- **[Encoding and Order](<Scripts/Font Info/Encoding and Order.py>)** — Check coverage and export a custom glyph order for the Font window.

## Features

- **[Feature Authoring](<Scripts/Features/Feature Authoring.py>)** — Write OpenType substitutions and inspect classes, alternates and ligatures.
- **[Nastaliq Connections](<Scripts/Features/Nastaliq Connections.py>)** — Compare joins between Qalmi alternates and save contextual substitutions.

## Cleanup

- **[Start From Scratch](<Scripts/Cleanup/Start From Scratch.py>)** — Clear selected glyph data, stickers or backgrounds without deleting glyphs.

## Utilities

- **[Magic Remover](<Scripts/Utilities/Magic Remover.py>)** — Remove matching details from compatible masters and intermediate layers.

## Requirements and installation

Open [install.vfpy](install.vfpy) in FontLab 9 and restart FontLab. The installer requires [Instamix](https://github.com/fontlabcom/fontlab-python-instamix) 1.0.21 or later and registers `com.fontlab.python-scriptmix`. If you also use FontLab Python Examples, update Scriptmix first and Examples second. See [installation](src_docs/md/install.md) for updates and manual copying.

The installer declares App 1.2.44 or later, Fly 1.2.0 or later, `fontTools` for trial copies and `glyphsLib` for Font Audit. Use FontLab's embedded Python 3.11. For manual setup, Font Audit also needs Glyport. Feature editors need App's `fontedit` extra and FontLab's `fontpr` module. Editable installation into FontLab is owner-managed.

**Metrics > Spacing Studio > Strings** needs `fontlabapp.fontui.tmetrics` and App’s Fontport extra. Kerning requires the current master. Press Return to send literal text to a matching Glyph window. Named-glyph slash text stays local. Native two-way updates still need verification.

Start From Scratch needs a newer App build with the sticker tools to preview and clear stickers.

Work on a copy first. Check the preview for skipped layers and the reason if Apply is disabled. Transform Studio’s angle buttons rotate immediately. See [editing and Undo](src_docs/md/use.md). Writers can report queued updates and possible date changes (FontLab issue 8537). Offline checks do not establish native Undo, save/reopen or window lifetime. The historical 350-script offline classification and 68 of 130 native checks are separate from this menu. See [porting history](PORTING-BACKLOG.md) and [provenance](provenance/).

## Change the menu

Add a `Scripts/<Category>/<Tool>.py` file and one `[[tool]]` row in [menu.toml](menu.toml). Use a short module docstring, `# this_file: Scripts/<Category>/<Tool>.py` and `# FLM: <Category> · <Tool>`. Only legacy files without an FLM header use `flm = false`.

Use paths relative to `Scripts/`. Give the menu title, a one-sentence summary and the dotted Fly module in `opens` (or `""` for a local implementation). Start with `covers = []`. When merging tools, transfer each retired path and its aliases to the replacement’s `covers`. Update [the lookup table](src_docs/md/moved.md), tests and NOTICE.

Use `[[moved]]` for moves to Examples and `[[removed]]` for retirements. Keep `path` and `covers`, add a short `reason` and record the `destination`. Examples paths start with `fontlab-python-examples/Scripts/`. Run `python3.11 menu_layout.py` to validate the menu and `python3.11 menu_layout.py retired` to update the manual install list. Build the catalogue with the locked environment below.

## Runtime tests

On macOS, use a prepared Python 3.11 arm64 test `.venv` with pytest and the
matching App and Fontport packages installed, plus App test dependencies.
Use the sibling Fly checkout on PYTHONPATH. Set
`SCRIPTMIX_TEST_VENV` to that prepared environment's absolute path. It must be
separate from the documentation `.docs-venv`, which uses Python 3.13.
The full source suite also reads matching App test fixtures and sibling source
paths. Install that reviewed App source as editable in the test environment and
make the same source available at `../fontlab-fontlabapp`; its distribution
locator and imported module paths must agree. A wheel alone lacks these paired
fixtures. Check ordinary wheel imports separately from this source-cohort gate.
Run from this repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export UV_CACHE_DIR="${TMPDIR:?Set TMPDIR to a writable temporary directory}/scriptmix-uv"
export PYTHONPATH="$(cd ../fontlab-fly/src && pwd)"
unset SCRIPTMIX_APP_SOURCE SCRIPTMIX_FONTPORT_SOURCE
VIRTUAL_ENV="$SCRIPTMIX_TEST_VENV" uv run --active --no-project \
  --python cpython-3.11-macos-aarch64-none \
  python -B -m pytest -q -p no:cacheprovider tests
```

The catalogue test generates pages in a temporary directory. For isolated checks,
`test.sh` provisions pytest and glyphsLib and accepts explicit App and Fontport
wheels or checkouts. Set `APP_REQUIREMENT` and `FONTPORT_REQUIREMENT` to the
matching paths. Use a Fontport path without spaces because `test.sh` splits
extra requirements on whitespace. Use the prepared cohort above for the full suite.

```sh
export SCRIPTMIX_APP_REQUIREMENT="$APP_REQUIREMENT"
export SCRIPTMIX_EXTRA_REQUIREMENTS="$FONTPORT_REQUIREMENT"
export SCRIPTMIX_PYTHON="cpython-3.11-macos-aarch64-none"
sh test.sh -p no:cacheprovider
```

Use matching artifacts with genuine build metadata. Cached builds with the same development version can be stale. Tests leave the live FontLab installation alone.

Ruff 0.14.10 reports 10 existing findings in tests (2026-12-23).

```sh
uv run --no-project --python cpython-3.11-macos-aarch64-none \
  --with ruff==0.14.10 ruff check --no-cache --target-version py311 \
  Scripts tests tests_docs menu_layout.py src_docs/build.py
```

## External original-source audits

The optional behaviour comparisons read sample source files without executing
them. Append `--original-source-root /path/to/workspace` to pytest. For an
external restore of `fontlab-python-scriptmix-rescued.tar.gz` (SHA-256
`ffa611cfec3f2550400989abff51cea1a391d714a91ea4863ca0610711dd4b32`),
set `FONTLAB_PRESERVED_ROOT` to the directory containing `rescued/samples/`.
Some tests inspect retired menu scripts from Git history and require the
pre-consolidation commit `8022be9c`.

## Documentation tests and build

The site uses fly-january 0.4.0 (remote theme assets) with FontLab chrome. Both the local build and CI use `src_docs/mkdocs.yml` and the Python 3.13 hash lock in `src_docs/requirements.txt`.

```sh
uv venv --python 3.13 .docs-venv
uv pip install --python .docs-venv/bin/python --require-hashes -r src_docs/requirements.txt
PATH="$PWD/.docs-venv/bin:$PATH" sh src_docs/build.sh
.docs-venv/bin/python -m unittest discover -s tests_docs -p 'test_pipeline_*.py' -v
```

Legacy pytest documentation checks also require pytest in a separate test environment. The older root `uv.lock` is retained for historical tooling. Every push to `main` builds the site and verifies generated output, source identity, parentage and source epoch. The workflow requests a Pages build when generated output changes or from a manual run. Check the Pages settings and verify the [published Scriptmix site](https://code.fontlab.com/fontlab-python-scriptmix/) after the build.

`./build.sh`, `./build.sh --offline` and `./build.sh --serve` use the same lock. The build regenerates the catalogue under `src_docs/md/scripts/` and writes the static site to `docs/`. Historical guides remain byte-exact under `source_guides/`.

## Licence

First-party code uses [Apache-2.0](LICENSE). [NOTICE](NOTICE) retains upstream
credits, full notices and tool-specific terms. Third-party and Glyphs-corpus
original bodies are not copied into public code or the site.
The author's own Apache-2.0 FontLab samples may be adapted.
Browser assets have separate terms in the documentation notices. Preserve all
source identities and licence texts when distributing the collection.
