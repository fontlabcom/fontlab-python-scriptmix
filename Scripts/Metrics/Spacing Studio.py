# this_file: Scripts/Metrics/Spacing Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Metrics · Spacing Studio
"""Balance sidebearings and judge spacing in unkerned text.

Select related letters. In Reference, copy spacing from a model glyph or
scale it to the ink width. Check the result in Strings. Undo reverses the
last spacing edit. The TMetrics window needs fontlabapp.fontui.tmetrics.
"""

INSTALL_HINT = (
    "Spacing Studio needs a FontLabApp build providing fontlabapp.studios.spacing_studio "
    "and fontlabapp.fontui.tmetrics, with Fontport and fontlab-fly: "
    "install 'fontlab-fontlabapp[fontport]' and fontlab-fly into FontLab's Python."
)


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    try:
        from fly.ap.studios.spacing_studio import show
    except ImportError as error:
        print(f"{INSTALL_HINT} ({error})")
        return None

    return show()


if __name__ == "__main__":
    main()
