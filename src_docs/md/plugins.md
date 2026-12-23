---
this_file: src_docs/md/plugins.md
---

# Documentation build

The Python 3.13 build pins fly-january 0.4.0 for the FontLab menu and footer, and MaterialX 10.1.8 for English search. It also pins ProperDocs 1.6.7, MkDocs 1.6.1 and PyMdown Extensions 11.0.1 in `src_docs/requirements.txt`.

Every main commit builds the complete catalogue. A second job checks the immutable generated commit, source parent, source epoch and every output file before an eligible public Pages request. Menu source snapshots and frozen provenance remain separate from the published pages.
