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
base in the other direction, to the glyphs that depend on it. Reading
the reports and inspecting a glyph in the preview leave the font alone.
Use: Before replacing an accent, look it up in Where used and review
the affected letters. Check Missing bases for broken references.
To simplify a chain of components, open Nested, review the list and
choose Unnest only if you want to change those glyphs. Edit > Undo
reverses the unnesting in one step.

Run **Components > Component Audit** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `23e4e99749088ac95c9e7e92a27708ae2b8cfd032944a6d42c2b87850f8c3926`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Components/Component%20Audit.py)
