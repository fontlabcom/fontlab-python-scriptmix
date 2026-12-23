# this_file: Scripts/Masters/Layer Manager.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Masters · Layer Manager
"""Back up, restore, copy and clean up glyph layers.

Before redrawing, choose Backups > Back up. Pick displayed layers, the current
master or all masters. Check the suffix and skipped layers. Existing backups
stay intact and Undo removes the new copies together.

In Copy, choose Twins to transfer just contours, components, anchors or
metrics. Intermediate adds layers at chosen axis coordinates. Check the
target before applying. Undo reverses a layer edit. In Deliver, each new
glyph also has its own Undo step.
"""


def main() -> object:
    """Open Layer Manager when the menu command runs."""
    from fly.ap.studios.layer_manager import show

    return show()


if __name__ == "__main__":
    main()
