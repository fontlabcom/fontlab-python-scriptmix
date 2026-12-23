# this_file: Scripts/Kerning/Kerning Batch.py
# SPDX-License-Identifier: Apache-2.0
# FLM: Kerning · Kerning Batch
"""Kerning Batch: a whole set of kerning edits in one pass.
What: Round or scale kerning values, limit the largest adjustments,
remove small pairs or copy kerning from one master to others.
How: A preview lists the pairs that would change. Remove small looks
at the size of each adjustment in font units, in either direction.
With a limit of 5 it includes −4, 0 and 4, but leaves −5 and 5 alone.
Use: Choose a task and the masters to edit. For a copy, check which
master supplies the values and which masters will receive them.
Review the pairs before applying, especially zero pairs that may
cancel class kerning. If the kerning changes, preview again. Use
Edit > Undo to reverse the last batch of kerning edits together.
"""


def main() -> object:
    """Return the shared studio owner; menu discovery performs no host work."""
    from fly.ap.studios.kerning_batch import show

    return show(consolidated=True)


if __name__ == "__main__":
    main()
