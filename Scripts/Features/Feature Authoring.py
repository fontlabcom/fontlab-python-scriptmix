# this_file: Scripts/Features/Feature Authoring.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Features · Feature Authoring
"""Feature Authoring: write OpenType rules for alternate glyphs.
What: Pair glyphs by suffix or generate contextual substitutions.
Browse the font’s classes and read the code for an existing feature.
In Explorer, preview alternates, filter ligatures or copy a list of suffixes.
How: A suffix such as .ss01 pairs a with a.ss01 if both glyphs exist.
In Random alternates, the seed controls how the rules are generated.
The rules give the same result each time you type the same text.
Use: In Substitutions, enter the suffix and tag. Click Preview, check
the pairs and click Append to feature. For Random alternates, enter
one base and its alternates per line. Preview both versions of the code.
Write feature can replace the existing rules for the chosen tag.
Undo once to reverse the last change to the font’s feature code.
Compile the code and test your alternates in the Features panel.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.feature_authoring.app import show

    return show()


if __name__ == "__main__":
    main()
