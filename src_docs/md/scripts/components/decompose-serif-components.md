---
this_file: src_docs/md/scripts/components/decompose-serif-components.md
tags: ["Components"]
categories: ["Components"]
---

# Decompose Serif Components

Decompose only components whose base name starts with Serif.

What: Replace matching components in selected glyphs on chosen masters.
How: Preview each replacement, then use the shared component writer. Nested
components remain components. Other components and own contours stay.
Why: A prefix filter keeps reusable letter parts while releasing serif parts.
Use: Select glyphs, run this tool, choose masters and press Decompose.
Benefit: One filtered batch is recorded as one Undo step. Other reusable parts
stay linked. Automatic layers and their bases are refused.

Independent behaviour rewrite after Pedro Arilla, glyphs-scripts,
Components/Decompose all serif components.py, Apache-2.0.
Repository: https://github.com/pedroarilla/glyphs-scripts . No source code copied.

Run **Components > Decompose Serif Components** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `c9bf502ba89dd511e7184af212b974a3b019dc6242fe4073602a067030379ec5`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Components/Decompose%20Serif%20Components.py)
