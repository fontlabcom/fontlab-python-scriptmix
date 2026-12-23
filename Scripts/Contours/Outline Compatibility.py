# this_file: Scripts/Contours/Outline Compatibility.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Contours · Outline Compatibility
"""Compare contour order and node counts before interpolation.

In Contour Order View, check starts and directions across masters. Use Node
Statistics to find mismatches. Only Make Compatible edits outlines. It
converts matching straight segments to curves. Preview first and use Undo to
reverse the edit.

Credits:
    FontLab sample inspectors, Apache-2.0. Make Compatible is an independent
    behaviour adaptation after Simon Cozens, GlyphsScripts (2017), MIT:
    https://github.com/simoncozens/GlyphsScripts . No original code was copied.
    Full source identities and licence notices are retained in Scriptmix NOTICE.
"""


def main():
    """Open the shared App composition without importing another menu script."""
    from fly.ap.fontui import show_outline_compatibility

    return show_outline_compatibility()


if __name__ == "__main__":
    main()
