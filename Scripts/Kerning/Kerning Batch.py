# this_file: Scripts/Kerning/Kerning Batch.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Kerning · Kerning Batch
"""Round, scale, limit or copy kerning across masters.

Use Copy masters to reuse spacing from another master. In Remove small,
check zero pairs carefully because they can cancel class kerning. Review the
list before applying. Undo reverses the last batch.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.kerning_batch import show

    return show(consolidated=True)


if __name__ == "__main__":
    main()
