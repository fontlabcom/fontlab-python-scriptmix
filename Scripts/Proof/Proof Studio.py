# this_file: Scripts/Proof/Proof Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Proof · Proof Studio
"""Proof Studio: proof text tailored to the letters you are drawing.
What: Surround a glyph with control letters, make kerning strings,
find words or try passages in English and Spanish. Compare the same
text in different masters or see it at several sizes in a waterfall.
In Text, generate random words, nontext or numbers, or filter pasted
text. In By master, compare custom text or a preset across masters.
How: Each generator makes a sample from its own settings. The preview
shows the text in the current font. You can open the result in FontLab
for a closer look without changing outlines, spacing or kerning.
Use: Select the letters you want to check. For a spacing pass, try
each one between straight letters, then between round ones. Compare
the white space on either side. Switch to words to see the letters
in context and open the sample in a Glyph tab to keep it handy.
"""


def main() -> object:
    """Open Proof Studio when the menu command runs."""
    from fly.ap.studios.proof_studio import show

    return show()


if __name__ == "__main__":
    main()
