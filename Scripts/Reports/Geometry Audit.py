# this_file: Scripts/Reports/Geometry Audit.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Reports · Geometry Audit
"""Find open contours, near misses and risky handles.

Inspect endpoint gaps in Open Contours or compare Master points before
interpolating. Use SVG paths to read the drawing as path commands. Selecting
flagged glyphs leaves the outlines unchanged.

Source: Adapted from Simon Cozens (MIT: Close But No Cigar, Dump to SVG), Alex Slobzheninov (Apache-2.0: Dangerous Offcurves, Point Counter) and an independent implementation inspired by Reza Bohloul (no licence declared, no code copied: Point Counter (Master Layers)) on shared App report providers; FontLab additions Apache-2.0.
"""

from typing import Any


def main() -> Any:
    """Open the Geometry Audit app."""
    from fly.ap.fontui.geometry_audit import show

    return show()


if __name__ == "__main__":
    main()
