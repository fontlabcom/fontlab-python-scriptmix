---
this_file: src_docs/md/scripts/components/component-audit.md
tags: ["Components"]
categories: ["Components"]
---

# Component Audit

Component Audit: a map of the parts your composites depend on.
What: Find every use of a base glyph, look for missing bases and spot
components that contain other components. Check bracket layers too.
How: Composites shows how glyphs are assembled. Where used follows a
base in the other direction, to the glyphs that depend on it. In Composites,
copy the filtered rows as CSV or open the component graph. In Brackets,
read the report or open a proof of the affected glyphs. Reading
the reports and inspecting a glyph in the preview leave the font alone.
Use: Before replacing an accent, look it up in Where used and review
the affected letters. Check Missing bases for broken references.
To simplify a chain of components, open Nested, review the list and
choose Unnest only if you want to change those glyphs. Edit > Undo
reverses the unnesting in one step.

Run **Components > Component Audit** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `c05b10d0327fbc5b3b81f0342f37cc8021f31458e9da47448dd75c4133fdf8c6`

[Python source at `623a5f643f88`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/623a5f643f88ac37ea651fdc5434be285d6388b9/Scripts/Components/Component%20Audit.py)
