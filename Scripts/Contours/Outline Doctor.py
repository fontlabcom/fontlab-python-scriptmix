# this_file: Scripts/Contours/Outline Doctor.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Outline Doctor
"""Find and fix outline problems across glyphs and masters.

Start with one repair, such as adding extremes or correcting direction. In
Clean up, check small shapes before removing them. A dot may be intentional.
Review Preview Changes before Apply Changes. Undo reverses the last batch.

Sources: FontLab App contributors, Apache-2.0; independent adaptations after
Simon Cozens (MIT) and Pedro Arilla (Apache-2.0). See Scriptmix NOTICE and the
preserved provenance manifests for the complete original source identities.
"""


def main():
    """Open the owned studio through Fly."""
    from fly.ap.fontui.outline_editing import show

    return show("Outline Doctor")


if __name__ == "__main__":
    main()
