---
this_file: src_docs/md/scripts/reports/font-audit.md
tags: ["Reports"]
categories: ["Reports"]
---

# Font Audit

Font Audit: a check on glyph coverage, names and character codes.
What: Look for empty glyphs, gaps in case pairs and unexpected Unicode
assignments. Review categories and compare letters in the preview.
How: Each report reads the font you had open when you started the audit.
Refresh after editing that font. Open another audit to check a different one.
Use: Start with the overview, then inspect the glyph list. Check the
uppercase and lowercase pairs in a proof before adding missing letters.
You can export results as CSV or copy category XML for a UFO file.
Credits: FontLab App contributors (Apache-2.0); mekkablue Casefolding Report
workflow (Apache-2.0); Simon Cozens Categories to XML lib key workflow (MIT).
See NOTICE for full source credits.

Run **Reports > Font Audit** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `0648711c1236c2835421e5cbc675c7dbce49df6c147fa4cdfa76bc943228816c`

[Python source at `569714940b58`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/569714940b58673fb94c76b7cf6bd96bf6ebb133/Scripts/Reports/Font%20Audit.py)
