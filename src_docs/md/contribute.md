---
this_file: src_docs/md/contribute.md
tags:
  - Python
categories:
  - Guides
---

# Build and edit the documentation

The source configuration is `src_docs/mkdocs.yml`. Authored pages are in
`src_docs/md`. The build writes the static site to `docs`.

```sh
./build.sh
./build.sh --offline
./build.sh --serve
```

The first build needs network access to install the packages pinned in `src_docs/requirements.txt`.
Use `--offline` after those packages are cached. The build uses Python 3.13
and `uv`. It does not start FontLab or execute the scripts shown on a page.

Use `--serve` for a local preview. Edit authored pages in `src_docs/md`. To
update the description of a menu tool, edit its script docstring. The build
regenerates the pages under `src_docs/md/scripts`.

## Include source and shared text

Keep usage and setup in the script docstring. The generator publishes descriptions, exact hashes and immutable source links; it keeps implementation snapshots outside the public site.

## Writing rules

Name the action and its scope. Give one instruction per step where possible.
Put prerequisites before the action. Keep exact API identifiers and interface
labels. State a host limitation beside the operation that it affects. This is
ASD-STE100-inspired writing; it is not a claim of controlled-language certification.

Use page tags and categories to connect related tasks.

## Test status

The broader classified offline smoke covers 350 scripts; that classification is separate from native acceptance. The original native denominator remains 130, with only the historically qualified 68 smokes retained. New documentation renews none of those native results. Read the full [porting backlog](backlog.md) and [historical integration guide](guides/pre-integration.md).

The Near misses report has source, package and standalone Qt checks. It still
needs a check in FontLab. It is an additional tool and does not count towards
the 130 native checks.

After you change `covers`, `[[moved]]` or `[[removed]]` in `menu.toml`, run
`python3.11 menu_layout.py retired`. Put its output in `install.md` and update
the tables in `moved.md`. The tests compare both pages with the menu.

## Build function reference

This section documents the source-only build helper for contributors.

Add or remove a script and its `[[tool]]` row in `menu.toml` together.
Run `python3.11 menu_layout.py`. The generator checks
the menu and computes hashes from source files without importing the scripts.
