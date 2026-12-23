---
this_file: src_docs/md/scripts/proof/show-all-layers.md
tags: ["Proof"]
categories: ["Proof"]
---

# Show All Layers

Show All Layers: every drawing of the selected glyphs in a new tab.
What: See master and extra foreground layers together, including
alternate drawings you keep in the same glyph. Backgrounds stay out
of the proof. Your existing tabs and the font data stay as they are.
How: Each selected glyph starts a new line. Its layers appear in the
order stored in the glyph. The proof uses the layer names directly,
so two drawings of the same character can appear next to each other.
Use: Select glyphs in the Font window, then run Show All Layers.
Compare the same detail from light to bold or check a spare drawing
against your current one. Repeated glyphs appear again in the proof.
If you select nothing, the command opens no tab.

Run **Proof > Show All Layers** from FontLab's Scripts menu.

Read [installation](../../install.md) and [working with scripts](../../use.md) before use.

## Source identity

SHA256: `4863320ee77f904ea45a91d05a26da6b52305a4187c3173be365b735863ede4d`

[Python source at `25c95eadea8e`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/25c95eadea8ef63dfb89028087e6098acd900736/Scripts/Proof/Show%20All%20Layers.py)
