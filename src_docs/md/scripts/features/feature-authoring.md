---
this_file: src_docs/md/scripts/features/feature-authoring.md
tags: ["Features"]
categories: ["Features"]
---

# Feature Authoring

Feature Authoring: write OpenType rules for alternate glyphs.
What: Pair glyphs by suffix or generate contextual substitutions.
Browse the font’s classes and read the code for an existing feature.
In Explorer, preview alternates, filter ligatures or copy a list of suffixes.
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

SHA256: `d7942e045c32b822db7604a40ed9c8038141cb6c24a402e2c927aae6def4b0ef`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Features/Feature%20Authoring.py)
