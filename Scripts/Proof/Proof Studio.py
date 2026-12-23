# this_file: Scripts/Proof/Proof Studio.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Proof · Proof Studio
"""Make spacing strings, find words and compare text across masters.

Try a new letter between straight and round neighbours in Patterns, then see
it in context in Word finder. By master compares the same text across the
family. Close the proof tab when done. The font stays unchanged.
"""


def main() -> object:
    """Open Proof Studio when the menu command runs."""
    from fly.ap.studios.proof_studio import show

    return show()


if __name__ == "__main__":
    main()
