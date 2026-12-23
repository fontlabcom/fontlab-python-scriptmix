---
this_file: src_docs/md/scripts/reports/font-audit.md
tags: ["Reports"]
categories: ["Reports"]
---

# Font Audit

Font Audit: a check on glyph coverage, names and character codes.
What: Look for empty glyphs, gaps in case pairs and unexpected Unicode
assignments. Review categories and compare letters in the preview.
In Coverage, check small caps. Use Unreferenced to find glyphs that
other glyphs and features do not use.
How: Refresh after editing or switching fonts to read the active font.
Use: Start with the overview, then inspect the glyph list. Check the
uppercase and lowercase pairs in a proof before adding missing letters.
You can export results as CSV or copy category XML for a UFO file.
Credits: FontLab App contributors (Apache-2.0); mekkablue Casefolding Report
workflow (Apache-2.0); Simon Cozens Categories to XML lib key workflow (MIT).
See NOTICE for full source credits.

Run **Reports > Font Audit** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `c8b0065646dfa5c9f82352053402380acf9697668754e213fbd18c2bb5f9cbc5`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Reports/Font%20Audit.py)
