---
this_file: src_docs/md/scripts/guides/guide-studio.md
tags: ["Guides"]
categories: ["Guides"]
---

# Guide Studio

Guide Studio: keep glyph guides consistent across masters.
What: Copy guides between masters, edit their positions, angles and
names, create a grid or remove guides by direction and name.
How: Copy can scale the horizontal positions and angles to suit each
master’s advance width. Add keeps existing guides. Replace removes
guides missing from the source. Edit lists the first selected glyph’s
guides. Create can also draw perpendiculars from selected nodes.
Use: To carry stem guides from Light to Bold, select the glyphs in
the Font window. In Copy, choose Light as the source, tick Bold and
untick the other masters. Check the preview and click Copy guides.
To remove temporary guides, open Clear, choose the masters and enter
part of the guide name. Check the list before clicking Remove guides.

Run **Guides > Guide Studio** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `e2dd4efe82fd51e241d0436f7cf2f222ec476c98ac2350e03dffbe4f04abeda5`

[Python source at `0eb48efba029`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/0eb48efba029e3e296de8757ef9b9c50e577a738/Scripts/Guides/Guide%20Studio.py)
