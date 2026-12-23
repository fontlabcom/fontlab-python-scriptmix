# this_file: Scripts/Contours/Transform Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Transform Studio
"""Slant, rotate or reflect drawings and adjust ascenders.

Use Smart slant to control width and sidebearings without changing the
italic angle in Font Info. In Rotate & reflect, the 1°, 10° and 45° buttons
apply immediately. Use the Angle field to preview first. Undo reverses a
rotation or slant in one step. On Ascenders, undo each layer selection separately.

Credits: FontLab App and Scriptmix contributors, Apache-2.0; independent
adaptations after Simon Cozens' GlyphsScripts, MIT.
"""
# Original attribution and immutable source identities remain in Scriptmix NOTICE and provenance records.


def main() -> object:
    """Open the complete captured-font composition lazily through Fly/App."""
    from fly.ap.fontui import outline_studio

    return outline_studio("Transform Studio")


if __name__ == "__main__":
    main()
