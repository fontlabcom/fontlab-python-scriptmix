# this_file: Scripts/Features/Feature Authoring.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Features · Feature Authoring
"""Write OpenType substitutions and inspect classes, alternates and ligatures.

In Substitutions, pair a suffix such as .ss01 with its feature tag. Preview
before appending. Random alternates can replace existing rules for the tag.
Compile and test the result. Undo reverses the last feature edit.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.feature_authoring.app import show

    return show()


if __name__ == "__main__":
    main()
