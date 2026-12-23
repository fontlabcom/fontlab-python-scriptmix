---
this_file: src_docs/md/scripts/features/nastaliq-connections.md
tags: ["Features"]
categories: ["Features"]
---

# Nastaliq Connections

Nastaliq Connections: choose how pairs of Qalmi glyphs join.
What: Compare numbered alternates where one letter joins the next.
Check the join in each master before saving a rule for the whole font.
How: The preview aligns the entry and exit anchors in the chosen master.
Save connection writes a contextual substitution in the rlig feature.
The rule applies to all masters. The outlines and anchors stay put.
Use: Open a font with Qalmi names such as BEm1, BEi1 and BEf1.
Choose a medial or final form on the left and a medial or initial
family on the right. Step through its alternates and check the join.
Click Preview to check the code, then Save connection. Compile and test
rlig in the Features panel. Refresh can discard unsaved pair changes.
One Undo reverses the last change to the saved connections in rlig.

Run **Features > Nastaliq Connections** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `4c51a2a4047b6b82194fb36a910699db950b18f434e2f97713d75902cd4c1aa9`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Features/Nastaliq%20Connections.py)
