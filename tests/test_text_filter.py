# this_file: tests/test_text_filter.py
"""Proof Studio uses the original regex character class and preserves order."""

from fontlabapp.studios.proof_studio.generators import Options, text_filter


def test_text_filter_calls_actual_reviewed_host_free_filter():
    def filtered(text, keep):
        options = Options(values={"input": text, "characters": keep})
        return text_filter.GENERATOR.make("text-filter", options).parts[0]

    assert filtered("A1é🙂 Z", "A-Zé🙂 ") == "Aé🙂 Z"
    assert filtered("a1b2", "a-z") == "ab"
