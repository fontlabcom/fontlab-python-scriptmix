# this_file: tests/test_random_proof_menus.py
"""Check all seven Proof Studio random modes and fail-before-tab behavior."""

from types import SimpleNamespace as NS

import pytest
from fontlabapp.studios.proof_studio.generators import random_proofs

MENUS = (
    ("Random Numbers", "numbers"),
    ("Random Lowercase Nontext", "lowercase-nontext"),
    ("Random Title Nontext", "title-nontext"),
    ("Random Uppercase Nontext", "uppercase-nontext"),
    ("Random Lowercase Words", "lowercase-words"),
    ("Random Title Words", "title-words"),
    ("Random Uppercase Words", "uppercase-words"),
)


@pytest.fixture
def host(monkeypatch):
    state = NS(font=NS(id=7), calls=[], failure=None)

    def generate(mode):
        state.calls.append(("generate", mode))
        if state.failure == "generate":
            raise OSError("owned resource failure")
        return "Aa 🙂 "

    def open_tab(text, *, expected_id):
        state.calls.append(("tab", text, expected_id))
        if state.failure == "tab":
            raise RuntimeError("owned native failure")

    backends = random_proofs.proof_studio_backends()
    monkeypatch.setattr(random_proofs, "current_package", lambda: state.font)
    monkeypatch.setattr(backends.random, "generate", generate)
    monkeypatch.setattr(backends.text_tab, "open_text_tab", open_tab)
    return state


@pytest.mark.parametrize("title,mode", MENUS)
def test_open_generates_once_then_opens_exact_text(host, title, mode):
    generator = random_proofs.GENERATOR
    assert generator.scripts[mode] == title and mode in dict(generator.choices).values()
    generator.open(mode)
    assert host.calls == [("generate", mode), ("tab", "Aa 🙂 ", 7)]


@pytest.mark.parametrize("title,mode", MENUS)
@pytest.mark.parametrize("failure", ["no_font", "generate", "tab"])
def test_failure_refuses_generation_or_tab_before_incomplete_text_can_open(
    host, title, mode, failure
):
    host.failure = failure
    if failure == "no_font":
        host.font = None
    with pytest.raises((ValueError, OSError, RuntimeError)):
        random_proofs.GENERATOR.open(mode)
    assert host.calls == (
        []
        if failure == "no_font"
        else [("generate", mode)]
        if failure == "generate"
        else [("generate", mode), ("tab", "Aa 🙂 ", 7)]
    )
