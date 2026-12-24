---
this_file: AGENTS.md
---

# Scriptmix: guide for changes

Scriptmix is the menu of practical FontLab 9 tools: 47 scripts in 14 categories. Most scripts only open a tool of FontLab App through Fly.

## Owner priority: functional progress first (2026-11-15)

Future agents must make large, swift advances in working functionality. Prioritize visible user problems and useful, coherent feature increments. This instruction sets the work order and supersedes older requirements to complete exhaustive testing or build test infrastructure before ordinary implementation.

Keep packages coherent and compatible. Check shared APIs, imports and lazy aliases, data formats, dependency direction, object ownership and lifetime, installers, launchers and examples. Update affected providers and consumers together; preserve existing supported behavior and avoid dependency cycles.

During implementation, use the smallest meaningful smoke checks and focused regression tests for the changed behavior and affected package boundaries. Detailed testing, exhaustive coverage, broad performance studies and full acceptance matrices can follow in a later testing pass. Do not let test harnesses, sandbox/supervisor design, repeated unchanged suites, evidence machinery or review paperwork become the main project. Build such infrastructure only when a concrete functional defect or necessary safety constraint requires it.

Record deferred checks and known limits plainly. Do not call untested native, installed or published behavior verified. Keep existing mandatory delivery hooks, preservation rules, licence/privacy obligations, repository exclusions and explicit native/publication holds intact. When one action is held, continue other authorized functional work instead of expanding unrelated infrastructure.

Choose the next substantial useful feature or shared fix and carry its affected providers and consumers together. Timebox supporting investigation; once focused checks establish a usable increment, continue functionality work. Queue detailed testing for a later pass with its concrete remaining checks instead of letting test infrastructure displace product delivery.

## Layout

| Path | Content |
| --- | --- |
| `Scripts/<Category>/<Tool>.py` | Menu scripts. FontLab accepts only this depth. |
| `menu.toml`, `menu_layout.py` | The list of tools, moved and removed scripts, and its check. |
| `tests/` | Runtime tests. They run without FontLab. |
| `src_docs/`, `tests_docs/` | Source of the site, its build and its tests. |
| `src_docs/md/scripts/`, `docs/` | Generated. Do not edit by hand. |
| `provenance/`, `source_guides/`, `varia/` | Historical records. Keep them unchanged and out of runtime and builds. |

`provenance/menu-v1.2.17.txt` is the baseline of the list of retired scripts.

## Rules for scripts

- Target Python 3.11. Keep imports lazy.
- User actions belong here. General UI and native helpers belong in `fontlabapp`, fontParts and UFO code in Fontport, Glyphs.app code in Glyport, demonstrations in FontLab Python Examples. Use `fly.ap` for App and `fly.fp.feature_blocks` for feature source. Never load another script as a library.
- Use the current App paths, such as `fly.ap.core.scripting`. `_legacy.ALIASES` in App maps old paths to new ones.
- A window is a `FlyWidget` from `fly.ap.ui`: preview at the top, tabs and controls below, all buttons in one bar, one blue main button. Give every control help with `set_help`.
- Add or remove a script together with its `[[tool]]` row in `menu.toml`, then run `python3.11 menu_layout.py`. The [README](README.md#change-the-menu) explains the fields. Paths, also in `covers`, are relative to `Scripts/`. Keep the module docstring and the `this_file` and `FLM` headers. Only old files without an FLM header use `flm = false`.
- The docstring of a script is the text of its page on the site. Tab and button names in it, in `src_docs/md/moved.md` and in `src_docs/md/use.md` must match the App tool.
- When you merge tools, keep the behaviour tests and the credits in NOTICE, and add the old names to `covers` and `moved.md`.
- After a change here, check the pins and links in FontLab Python Examples that point to Scriptmix.

## Checks

The [README](README.md#runtime-tests) describes the environment (arm64 Python 3.11, App installed as editable, Fly on `PYTHONPATH`). Use `--python cpython-3.11-macos-aarch64-none`: plain `3.11` can select an Intel Python.

```sh
VIRTUAL_ENV="$SCRIPTMIX_TEST_VENV" uv run --active --no-project \
  --python cpython-3.11-macos-aarch64-none \
  python -B -m pytest -q -p no:cacheprovider tests
uv run --no-project --python cpython-3.11-macos-aarch64-none \
  --with ruff==0.14.10 ruff check --no-cache --target-version py311 \
  Scripts tests tests_docs menu_layout.py src_docs/build.py
```

Ruff 0.14.10 reports 10 existing findings in tests (2026-12-23).

Set `UV_CACHE_DIR` to a folder outside the repository, as in the README. For the site use a separate Python 3.13 environment with the hash lock:

```sh
PATH="$PWD/.docs-venv/bin:$PATH" sh src_docs/build.sh
.docs-venv/bin/python -m unittest discover -s tests_docs -p 'test_pipeline_*.py' -v
```

The other tests in `tests_docs` also need pytest. Every push to `main` builds the site. Source links and hashes on the site must stay exact. Keep the historical counts (350 classified scripts, 68 of 130 original workflows) apart from the number of current tools. The licence review of the browser files is still open.

## FontLab traps

- PythonQt widgets are in `QtGui`, not `QtWidgets`. Do not create a QApplication, start an event loop or load a second Qt binding in FontLab.
- Disconnect signals and stop timers before you destroy a widget. Wrap native slots in plain functions: disconnecting a mix of native and bound methods can crash. End every painter in `finally` and let no exception leave a paint event.
- Native wrappers can lose the state of a Python subclass. Keep table state elsewhere and add no attributes to native widgets. Call protected event handlers through the native class.
- Never notify automatic layers. Never call `UpdateAll` or clear the glyph update queue. Use the shared App guards for automatic dependants, and tell the user about pending updates and possible date changes (issue 8537). An Undo notification needs the layers and the glyph together.
- For fontpr use the shared font id helper: its `font_id` is the FontGate `fgId`, not the id of the package object. Writing a selection needs an active Font window.
- Avoid `flGlyph.fgGlyph` when you only read metadata: it can erase the note. Clones can lose node flags, shape notes and corner smoothing: use the repaired copy helpers of App. Keep the refusal to move a changing anchor to the origin.

## Live tests in FontLab (owner instruction, 2026-11-10)

- Test, verify and edit in the font that is open in FontLab 9, also when the owner might be working on it. If no font is open, open a VFJ from `~/Desktop` first (File > Open, or `fontlab.flPackage(path)` and `flWorkspace.instance().addPackage`). Those files are for agents. Add what the test needs and save when that helps.
- One native run at a time. The workspace has a shared lock for this.
- Do not quit or restart FontLab. Do not close fonts from Python: that has crashed the host.
- Never touch FontLab preferences, Output folders or global update queues.
- Do not open modal dialogs from remote scripts. A client timeout does not stop code in FontLab: give long work its own deadline.
- FontLab 9.2.9835 never frees the strings and `fl*` objects that its getters return to Python (fontlab/fl#8772). In a loop over a whole font read names, Unicode values and layers from `package.fgPackage` and `fgGlyph.layers`. Exception: FontGate cuts the location off a layer name (`Brace:wt=400` becomes `Brace`), so never use its layer names to find such layers: read those names from `flGlyph.layers`. Watch the memory of FontLab during live runs.
- Never call a native constructor (`fgSymbol`, `fgGlyph`, `fgLayer`, `fgShape`, `fgContour`, `fl*`) with arguments that are not proven in the C++ source. A wrong call can crash FontLab and lose unsaved work.
- Report FontLab, FontGate, pyfontgate and Proteus defects only as issues in github.com/fontlab/fl, with a small example and without private data. Do not open pull requests there and never commit to the local C++ sources.

Check the App and menu files that FontLab really loaded. Check the complete font, Undo and Redo, saved and reopened files, refusals for a changed font, painting and Close. Never run or redistribute the third-party reference sources.

## Changes and delivery

- Read [PLAN.md](PLAN.md) and [TODO.md](TODO.md) first. Make the smallest complete change. Find all callers, tests, fixtures, exports and documentation that it affects. Use graph impact before you edit a symbol, and check stale, empty or unknown graph results against the source.
- Work in an isolated clone or worktree of a fresh `origin/main`. Never pull, switch, reset or clean the owner's checkout. Preserve the owner's branches, index, edits, tags, archives, sealed records and private data. Do not edit sibling repositories, private source collections or `fontlab-user-folder`.
- One writer per worktree. A different person or agent reviews, read-only. Delegation is allowed (`superpowers:subagent-driven-development`, `codex-delegate`, `claude-delegate`, `cursor-delegate`). Delegates never commit, push or tag.
- Do not change branches, the index, commits or tags, and do not publish, without a current request. For reads use `GIT_OPTIONAL_LOCKS=0 git --no-optional-locks`.
- Before you commit: run the checks above, get an independent review, and run graph change analysis. Stage only the reviewed files. Keep 80 % coverage for each production module that you change. Never weaken a test, a skip or a coverage limit to get a pass.
- Before you push: fetch and merge `origin/main`, keep the valid work of both sides, and run the checks again on the result. Never discard upstream commits, never force-push and never rewrite history.
- Keep the installed pre-push hook active. Never use `--no-verify` or an API ref update to get around it. It needs a clean tree and does not run `tests_docs`. After the push verify the remote SHA and the CI runs of that commit.
- Release with `./publish.sh`. It tags the next version and waits for the documentation build. The repository has no PyPI package. Release App first when Scriptmix needs a newer App.
- The published site is a separate check: Pages settings, routes, light theme and licences.
- Install only released packages into the FontLab user folder, and record the installed version first so that it can be restored. The owner manages editable installs.
- Remove a branch or file only after you prove that its work is in `main`, that it can be restored, and that no worktree uses it. Deleting an archive needs the owner's confirmation.
- CHANGELOG has verified, finished work. TODO is a flat list of open items. PLAN has the larger remaining work. After a change is in `main`, move the finished items to CHANGELOG and go on with the next TODO item. Record only what you checked: offline tests, stubs, standalone Qt and wheel builds do not prove behaviour in FontLab, an installation or a release.
- `install.vfpy` comes from Instamix and is the same file in every repository that has it. Keep it byte-identical.
- Do not run a formatter over the repository. Some files are generated or pinned by their hash.
- Put temporary files outside the repository. Never publish credentials, private configuration or machine paths. Keep all licence texts and credits.
- Issue 123 stays paused. The FontLab scripts and the zone and master work reserved by decision D31 stay reserved.
