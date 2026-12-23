# this_file: Scripts/Font Info/Font Identity.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Font Info · Font Identity
"""Update names, credits and versions or make trial fonts from exported files.

Preview changes in Names & credits or Version. The style name belongs to the
current master. You may need Undo twice to recover the original fields.
Trial copies writes separate files from static OTF or TTF exports. Undo
cannot remove those files.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.font_identity.app import show

    return show()


if __name__ == "__main__":
    main()
