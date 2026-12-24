# this_file: Scripts/Masters/Interpolation Doctor.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Masters · Interpolation Doctor
"""Find incompatible masters and preview the blend before making repairs.

Select glyphs and run Check. Compare Node counts and try Show Blend in
Preview. In Fix, review which outlines will change and whether to remove
hints before choosing Make Compatible. Undo reverses the last repair.
"""


def main() -> object:
    """Open Interpolation Doctor when the menu command runs."""
    from fly.ap.studios.interpolation_doctor import show

    return show()


if __name__ == "__main__":
    main()
