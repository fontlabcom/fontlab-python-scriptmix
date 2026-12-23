---
this_file: src_docs/md/install.md
tags:
  - Python
categories:
  - Guides
---

# Install the scripts

These scripts use FontLab 9's Python 3.11 and its PythonQt binding. Install
FontLab App 1.2.44 or later and a matching `fontlab-fly` package in FontLab's Python
environment. Feature editors also need App's `fontedit` extra and native `fontpr`.
The TMetrics window in **Metrics > Spacing Studio > Strings** requires a FontLabApp build providing `fontlabapp.fontui.tmetrics`
and App's `fontport` extra. Its numeric release floor remains unverified.
The documentation build uses a separate Python environment.

See [Where did my script go?](moved.md) for the new locations of merged tools.
When upgrading, move your old Scriptmix files out of the Scripts folder
before copying the new ones. Keep any personal scripts and local edits.
Copying over the old files leaves retired commands in the menu.

1. Open FontLab's Scripts folder.
1. Copy the contents of this repository's `Scripts` folder into that folder.
1. Keep the category folders. FontLab supports one folder level in the Scripts menu.
1. Open a font. Choose a script from the corresponding category in the Scripts menu.

Start with **Reports > Font Audit > Overview** to inspect the font. Read the script's
description before you run an editor. Test edits on a copy of the font.

Close a script's panel with its **Close** control. The shared lifecycle code
disconnects the script's signals and destroys its owned window.
