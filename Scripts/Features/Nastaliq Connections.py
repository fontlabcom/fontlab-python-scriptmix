# this_file: Scripts/Features/Nastaliq Connections.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Features · Nastaliq Connections
"""Compare joins between Qalmi alternates and save contextual substitutions.

Choose a pair in Connection and check the join in each master. Save
connection writes a rule to rlig for the whole font. Outlines and anchors
stay put. Compile and test the rule. Undo reverses the last saved change.
"""


def main() -> object:
    """Open the shared tabbed tool without importing Qt before invocation."""
    from fly.ap.studios.nastaliq_connections.app import show

    return show()


if __name__ == "__main__":
    main()
