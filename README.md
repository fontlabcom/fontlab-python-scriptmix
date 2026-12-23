---
this_file: README.md
---

# FontLab practical scripts

Inspect, proof and edit fonts with 66 tools in 14 categories in FontLab 9.
Browse [the menu](menu.toml) for a one-sentence description of each tool.
[Find a former script](src_docs/md/moved.md) by name to see its tool, tab and button.

These tools require a matching App build. The [lookup table](src_docs/md/moved.md) describes the actions available in App `32f7b3b`.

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

Looking for Font UI Lab or another demo? Find all 31 moved scripts in
[FontLab Python Examples](https://github.com/fontlabcom/fontlab-python-examples/tree/main/Scripts). The [path table](CHANGELOG.md)
lists the new names. Both image viewers now point to **Tools > Font Reference
Image Viewer**. Search `covers` in the menu for earlier names.

Current source includes Metrics, Names and Anchors editors; component writers;
master navigation, backups and layer copying; contour editing, generators and
hint tools; feature tools; kerning editors; proof texts; reports and drawing panels.
The [porting backlog](PORTING-BACKLOG.md) records source dispositions and gaps.
Contours now contains Outline Doctor, Curve Editor, Transform Studio, Align and
Nudge, Node Editor, Contour Selection, Outline Compatibility, Derived Glyphs,
Shape Generators and Hint Tools. These require the matching App build containing
the WP05 compositions and WP02 read-only preview/shell APIs; no released numeric
minimum is asserted. Preview and accept the captured targets before Apply.
Historical records are archived in [provenance](provenance/).
New ports require native acceptance. Source tests do not establish correct
FontLab Undo/Redo, saved font state or panel lifetime. Historical sample
acceptance remains 68 of 130; the Italic Angle candidate and later ports retain
their separate checks. Menu counts describe available source files.
Writers warn about queued glyph updates and possible modification-date changes
(FontLab issue 8537). They never clear the queue or normalise unrelated dates.

## Requirements and installation

To install into FontLab 9, open `install.vfpy` from a checkout in FontLab
(double-click it or drop it onto FontLab), then restart FontLab. The file is a
short stub that hands the work to
[fontlab-instamix](https://github.com/fontlabcom/fontlab-python-instamix); if
instamix is not installed yet, the stub installs it from PyPI first. Instamix
installs the tools into FontLab's Scripts menu and records the install under the
extension id `com.fontlab.python-scriptmix`.

Use FontLab 9 with embedded Python 3.11 arm64 on Apple Silicon. Keep matching
versions of `fontlab-fly`, `fontlab-fontlabapp` and `fontlab-fontport` available
to FontLab. Some tools use the App `fontui` extra. Trial Font Maker needs the
public `fontTools` package; FontLab's private namespace does not supply it.
Glyport supplies Glyphs-specific compatibility and category metadata where used.

The menu requires `fontlab-fontlabapp>=1.2.44` for embedded masks and
editable layer selection. TMetrics Window additionally requires a build providing
`fontlabapp.fontui.tmetrics`, App's `fontport` extra and matching Fly and Fontport
packages. Its minimum version and native workflow still need verification.
The three original Node Duplicator actions call App's guarded
`duplicate_selected_nodes` entry point, so they never fall back to the older
rescued adapter.

Editable installation into FontLab is owner-managed. Do not install packages
into FontLab, replace its Qt bindings or change its Python site-packages from
a test command. This repository is a menu collection, not an installable
runtime Python package. Its `pyproject.toml` configures documentation tools.

After the owner provisions dependencies:

1. Open FontLab's Scripts folder from the application.
1. Copy the category folders inside this repository's `Scripts/` into it.
1. Keep the layout `Scripts/<Category>/<Tool>.py`; FontLab accepts only one
   category level. Do not add a second nested folder.
1. Open a copy of a font. Select the required glyphs and master, then choose
   the tool in FontLab's Scripts menu. Read its source docstring for controls,
   supported scopes and refusals.

Use a dedicated FontLab session and owned fonts for acceptance tests. Keep
normal work and original fonts outside that session.

## TMetrics Window

Open **Metrics > Spacing Studio > Strings** and choose the editable TMetrics window.

TMetrics has a **Master / layer** selector for the outlines and spacing being
shown and edited. Kerning preview and writes require the selected layer to be
the FontLab current master; other choices disable kerning and explain why.
Press Return in Text to send literal Unicode to an accessible matching FontLab Glyph window. If text
is unavailable or uses a named-glyph slash stream, it stays local and the
status explains why. Polling follows accessible external literal text without
replacing an unsubmitted draft including before the first synchronization.

Native bidirectional updates, actual
PythonQt painting, Undo/Redo, save/reopen and window cleanup still require
FontLab qualification; no installed-version floor is inferred.

## Examples

- **Proof > Show All Layers** opens a single strip or one row per glyph.
  Select glyphs in a Font window or use selected or active slots in a Glyph
  window. Repeated glyphs and exact layer names are preserved.
- **Metrics > Advance Widths > Scale**: select glyphs in the Font window, choose current
  or all masters, enter a percentage, inspect the preview and press Apply.
  The outline stays centred. Automatic layers and unsafe dependencies are kept
  or refused. A failure after a write asks for Edit > Undo.
- **Masters > Duplicate Current Layer**: back up the current master or all
  masters of selected glyphs with a custom suffix. Existing backups appear in
  an inventory. Names use `<master> backup <suffix>` with collision numbering.
- **Masters > Layer Manager > Copy > Between masters**: select the source and tick target
  masters. Changing the source selects all other masters again.
- **Contours > Outline Doctor > Round Coordinates**: round nodes, component offsets and, by
  default, anchors. Untick Anchors to keep their coordinates. Duplicate-anchor
  layers and an anchor move to the origin are kept with a diagnosis.
- **Names > Glyph Identity > Duplicate Unicodes**: scan the whole font, choose assignments to
  keep or remove, close Glyph editors and activate the Font window before Apply.
- **Proof > Proof Studio > Text > Text filter**: simplify text with persistent input/output and regex
  fields. Reset keeps input. Open in a new tab uses the opening font.

Read-only tools can change selection, open tabs or show panels. Source getters
also need native preservation checks. Writer history descriptions state the
intended operation; new ports still need actual Undo/Redo and save/reopen proof.

## Files and modules

Open **Anchors > Anchor Studio > Overlays > Open live rings** for Duplicate Anchor Rings. The separate Plugmix reporter is `duplicate_anchors`.

| Path                                       | Purpose                                                                             |
| ------------------------------------------ | ----------------------------------------------------------------------------------- |
| `Scripts/`                                 | Practical menu entry points; typed Python 3.11, lazy Fly imports.                   |
| `menu_layout.py`                           | Check menu rows, script paths, docstrings and headers.                              |
| `tools/migrate_app_paths.py`               | Rewrite App paths from the sibling alias oracle; `--check` audits pending rewrites. |
| `menu.toml`                                | Active scripts and previous names and locations.                                                 |
| `provenance/`                              | Historical records of original sources, moves, edits and consolidations.           |
| `PORTING-BACKLOG.md`                       | Ported, duplicate and unavailable behaviour dispositions.                           |
| `tests/`, `test.sh`                        | Offline menu, helper, behaviour and portability checks.                            |
| `tests_docs/`                              | Documentation source-inclusion and licence distribution tests.                      |
| `src_docs/build.py`, `src_docs/mkdocs.yml` | Catalogue generation and strict site build.                                         |
| `src_docs/md/`                             | Authored site pages and generated menu pages.                                       |
| `.build/menu-sources/`, `.build/site/`     | Generated source snapshots and site output.                                         |
| `docs/`                                    | Retained guides; some early examples use historical layouts.                        |
| `NOTICE`, `LICENSE`                        | Attribution and licence terms.                                                      |

Shared code is supplied by sibling packages. General panels, native guards,
planners and history helpers belong in `fontlabapp`, reached as `fly.ap`.
Use domain imports such as `fly.ap.core.scripting` and
`fly.ap.masters.inspect.model`. These scripts require an App build with the
domain layout.
Feature source uses `fly.fp.feature_blocks`. Fontport holds fontParts/UFO
integration; Glyport holds Glyphs.app compatibility. Scripts do not load other
menu scripts as libraries. No `lessons` package is shipped here.

## Change the menu

Add `Scripts/<Category>/<Tool>.py` and one `[[tool]]` row in [menu.toml](menu.toml).
Use a module docstring and start the script with `# this_file: Scripts/<Category>/<Tool>.py`
and `# FLM: <Category> · <Tool>`. Existing scripts that predate the FLM header
have `flm = false` in their rows.

Use paths relative to `Scripts/` for both `path` and `covers`. Use the menu title,
a one-sentence summary for a type designer, and the dotted Fly module in `opens`
(or `""` for a script with its own implementation). Start with `covers = []`.
When merging tools, transfer each retired path and all its earlier aliases
to the verified replacement’s `covers`. Update [the lookup table](src_docs/md/moved.md).

When a tool leaves Scriptmix, replace its row with `[[moved]]` or `[[removed]]`.
Keep `path` and `covers`, add a short `reason` and set `destination` to
`fontlab-python-examples/Scripts/<Category>/<Tool>.py` for moves or the
alternative workflow for removals. Check the actual destination before
deleting the source. Keep credits for shared code in NOTICE.
Run `python3.11 menu_layout.py` to validate the manifest and local files.
A clean menu produces no output. Regenerate catalogue pages with `./build.sh`.

## Runtime tests

Prerequisites: a prepared Python 3.11 arm64 test `.venv` with pytest and the
matching App and Fontport packages installed, plus App test dependencies.
Use the sibling Fly checkout on PYTHONPATH. Set
`SCRIPTMIX_TEST_VENV` to that prepared environment's absolute path. It must be
separate from the documentation `.venv`, which uses Python 3.12 or later.
The full source suite also reads matching App test fixtures and sibling source
paths. Install that reviewed App source as editable in the test environment and
make the same source available at `../fontlab-fontlabapp`; its distribution
locator and imported module paths must agree. A wheel alone lacks these paired
fixtures. Check ordinary wheel imports separately from this source-cohort gate.
Run from this repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export UV_CACHE_DIR="$TMPDIR/fontlab-scriptmix-uv-cache"
export PYTHONPATH="$(cd ../fontlab-fly/src && pwd)"
unset SCRIPTMIX_APP_SOURCE SCRIPTMIX_FONTPORT_SOURCE
VIRTUAL_ENV="$SCRIPTMIX_TEST_VENV" uv run --active --no-project \
  --python cpython-3.11-macos-aarch64-none \
  python -B -m pytest -q -p no:cacheprovider tests
```

The catalogue test generates pages in a temporary directory. To provision an isolated dependency set,
`test.sh` accepts explicit App and Fontport wheels or checkouts:

```sh
export SCRIPTMIX_APP_REQUIREMENT="/absolute/path/to/fontlab_fontlabapp-1.2.44-py3-none-any.whl"
export SCRIPTMIX_EXTRA_REQUIREMENTS="/absolute/path/to/fontlab_fontport-1.2.0-py3-none-any.whl"
export SCRIPTMIX_PYTHON="cpython-3.11-macos-aarch64-none"
sh test.sh -p no:cacheprovider
```

Supply existing reviewed artifacts with genuine build metadata; do not override
package versions. Use a freshly built matching wheel or an approved prepared environment when
validating changed dependencies. Cached builds with the same development
version can be stale. These tests do not modify the live FontLab installation.

Ruff 0.14.10 reports 18 existing findings in tests (2026-12-23).
Lint checks existing source without rewriting it. Seven scripts have explicit
E402/E741 exceptions in `pyproject.toml`. Update the matching entry if you
move, fix or remove one of those scripts.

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

The site uses fly-january 0.4.0 or later (remote theme assets) with FontLab chrome. Both the local build and CI use `src_docs/mkdocs.yml` and the Python 3.13 hash lock in `src_docs/requirements.txt`.

```sh
uv venv --python 3.13 .docs-venv
uv pip install --python .docs-venv/bin/python --require-hashes -r src_docs/requirements.txt
PATH="$PWD/.docs-venv/bin:/opt/homebrew/bin:$PATH" sh src_docs/build.sh
.docs-venv/bin/python -m unittest discover -s tests_docs -p 'test_pipeline_*.py' -v
```

Legacy pytest documentation checks additionally require pytest in a separate test environment. The older root `uv.lock` is retained for historical tooling; it is not the site's publication lock. Every push to `main` builds the site and verifies immutable generated output, source identity, parentage and source epoch before requesting public Pages. Configure `main:/docs` only after independent privacy, licence, build and settings qualification. A local build does not establish publication.

`./build.sh`, `./build.sh --offline` and `./build.sh --serve` use the same lock. Historical authored guides remain byte-exact under `source_guides/`; only generated output belongs in `docs/`.

## Licence

First-party code uses [Apache-2.0](LICENSE). [NOTICE](NOTICE) retains upstream
credits, full notices and tool-specific terms. Third-party and Glyphs-corpus
original bodies are not copied into public code or the site.
The author's own Apache-2.0 FontLab samples may be adapted.
Browser assets have separate terms in the documentation notices. Preserve all
source identities and licence texts when distributing the collection.
