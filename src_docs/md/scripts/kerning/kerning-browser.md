---
this_file: src_docs/md/scripts/kerning/kerning-browser.md
tags: ["Kerning"]
categories: ["Kerning"]
---

# Kerning Browser

Kerning Browser: kerning pairs, classes and exceptions side by side.
What: Look up a stored pair or find pairs with no kerning. See which
glyphs share a class and compare the values for a pair across masters.
How: Pick a pair to preview its spacing. The Masters tab also flags
values that may change when you save and reopen the font as a VFJ.
Browsing these reports leaves your kerning intact.
Use: When two letters look too close, check their pair first, then
look up the classes on both sides. Check Exceptions for a value that
overrides the class pair. To remove an exception, tick its row and
review the other ticks before removing them. Edit > Undo brings back
the exceptions you removed together in the last step.

Run **Kerning > Kerning Browser** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `4aec96cbe7b110bb4235392586e4f90ccdf8682b43d18a427983f8fa7c74024f`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Kerning/Kerning%20Browser.py)
