---
this_file: src_docs/md/scripts/contours/contour-selection.md
tags: ["Contours"]
categories: ["Contours"]
---

# Contour Selection

Contour Selection: pick whole contours, stretches of nodes or tiny shapes.
What: Change only the selection on the first layer you picked. No Undo.
How: Pick a node or handle and use Whole contours to select its path.
Use Between nodes to select from one selected node to the next.
An unpaired node can extend that run into the following contour.
On Small contours, paths below an area limit replace your selection.
The tool measures open paths as if closed and clears other selections.
Use: To find specks, choose Small contours and set Area below in square
font units. Click Preview Changes. Compare Now and After for each path,
then click Apply Selection.
Independent adaptations after Pedro Arilla, glyphs-scripts (2018–2022),
Apache-2.0. See NOTICE and additional-tools.json for original source identities.

Run **Contours > Contour Selection** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `d59cd017283f6617e41a26fc3d3397b22f0148ab8a1e39b5defc1aa75621345c`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Contours/Contour%20Selection.py)
