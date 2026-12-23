# this_file: Scripts/Contours/Curve Editor.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Curve Editor
"""Convert lines and curves, retract handles or simplify outlines.

Choose To curves or To lines. Selecting nodes targets their whole contours.
With no nodes selected, all paths are in scope. Preview the segment counts
before applying. Undo reverses the edit across the affected masters.

Sources: FontLab App contributors, Apache-2.0; independent adaptations after
Simon Cozens (MIT) and Pedro Arilla (Apache-2.0). See Scriptmix NOTICE and the
preserved provenance manifests for the complete original source identities.
"""


def main():
    """Open the owned studio through Fly."""
    from fly.ap.fontui.outline_editing import show

    return show("Curve Editor")


if __name__ == "__main__":
    main()
