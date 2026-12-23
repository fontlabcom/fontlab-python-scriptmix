---
this_file: src_docs/md/scripts/features/feature-authoring.md
tags: ["Features"]
categories: ["Features"]
---

# Feature Authoring

Feature Authoring: write OpenType rules for alternate glyphs.
What: Pair glyphs by suffix or generate contextual substitutions.
Browse the font’s classes and read the code for an existing feature.
How: A suffix such as .ss01 pairs a with a.ss01 if both glyphs exist.
In Random alternates, the seed controls how the rules are generated.
The rules give the same result each time you type the same text.
Use: In Substitutions, enter the suffix and tag. Click Preview, check
the pairs and click Append to feature. For Random alternates, enter
one base and its alternates per line. Preview both versions of the code.
Write feature can replace the existing rules for the chosen tag.
Undo once to reverse the last change to the font’s feature code.
Compile the code and test your alternates in the Features panel.

Run **Features > Feature Authoring** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `28d5c514e091e40188ca6f909cb71eebbded67d71cf9afdf8b4d00c5edb02e6d`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Features/Feature%20Authoring.py)
