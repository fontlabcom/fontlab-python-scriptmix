# this_file: Scripts/Components/Component Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Components · Component Studio
"""Build composites, replace bases and edit or decompose components.

Check recipes in Build. Use Offsets for positions, Locations for source locations, Locks
for component locks, or Decompose to turn components into outlines. Check
the full count before applying large batches. Undo reverses a replacement
batch. Building missing layers can take additional Undo steps.
"""


def main() -> object:
    """Open Component Studio when the menu command runs."""
    from fly.ap.studios.component_studio import show

    return show()


if __name__ == "__main__":
    main()
