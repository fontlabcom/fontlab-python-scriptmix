# this_file: Scripts/Kerning/Kerning Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Kerning · Kerning Studio
"""Edit kerning pairs across masters and judge the result in context.

In Pair Editor, enter a short string and compare values by master. Check the
preview before applying. Removing a pair can reveal class kerning
underneath. Undo reverses the last edit. Refresh to see the restored values.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.kerning_studio import show

    return show(consolidated=True)


if __name__ == "__main__":
    main()
