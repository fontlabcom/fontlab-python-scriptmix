# this_file: Scripts/Metrics/Vertical Metrics.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Metrics · Vertical Metrics
"""Compare heights across masters and set alignment zones.

Use Calculate to measure outlines. In Zones, choose Merge overshoots to
compare H with O and x with o. Check which zones would be replaced in each
master before Apply Changes. Undo reverses the zone edits together.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.vertical_metrics.app import show_vertical_metrics

    return show_vertical_metrics()


if __name__ == "__main__":
    main()
