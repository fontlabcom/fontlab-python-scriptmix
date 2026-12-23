# this_file: tests/test_issue122_G3.py
# SPDX-License-Identifier: Apache-2.0
"""Check prose sampling and Proof Studio dispatch without a native host."""

import importlib
import inspect
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from conftest import app_names_used, check_real_app_names, installed_app_root
from fontlabapp.studios.proof_studio.generators import real_text
from fontlabapp.studios.proof_studio.session import Studio

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ("english", "spanish")


@pytest.fixture
def host(monkeypatch: Any) -> Any:
    """Replace only the native package and tab boundaries."""
    state = SimpleNamespace(
        package=SimpleNamespace(id=37), calls=[], failure=None, statuses=[]
    )
    state.studio = Studio(
        SimpleNamespace(set_status=state.statuses.append), package=lambda: state.package
    )

    def open_tab(text: str, *, expected_id: int) -> None:
        state.calls.append((text, expected_id))
        if state.failure is not None:
            raise state.failure
        if state.package is None or expected_id != state.package.id:
            raise ValueError("The source font changed or closed")

    monkeypatch.setattr(real_text, "current_package", lambda: state.package)
    monkeypatch.setattr(
        real_text.proof_studio_backends().text_tab, "open_text_tab", open_tab
    )
    return state


@pytest.mark.parametrize("language", LANGUAGES)
def test_five_draws_when_sampled_then_no_replacement_and_exact_trailing_space(
    language: str, monkeypatch: Any
) -> None:
    calls = []

    def sample(pool: tuple[str, ...], count: int) -> list[str]:
        calls.append((pool, count))
        return list(pool[:count])

    monkeypatch.setattr(real_text.random, "sample", sample)
    assert (
        real_text.proof_text(language)
        == " ".join(real_text.passages(language)[:5]) + " "
    )
    assert calls == [(real_text.passages(language), 5)], (
        "Sample five passages without replacement"
    )


@pytest.mark.parametrize("language", LANGUAGES)
def test_draw_order_when_sampled_then_no_case_or_punctuation_loss(
    language: str, monkeypatch: Any
) -> None:
    selected = [real_text.passages(language)[i] for i in (7, 3, 19, 0, 11)]
    monkeypatch.setattr(real_text.random, "sample", lambda pool, count: selected)
    assert real_text.proof_text(language) == " ".join(selected) + " "


@pytest.mark.parametrize("language", LANGUAGES)
def test_real_sample_when_generated_then_five_distinct_passages(
    language: str, monkeypatch: Any
) -> None:
    monkeypatch.setattr(
        real_text, "passages", lambda language: tuple(f"passage{i}" for i in range(24))
    )
    # Fix the seed on a private generator; do not change global random state.
    monkeypatch.setattr(real_text.random, "sample", real_text.random.Random(83).sample)
    words = real_text.proof_text(language).split()
    assert len(words) == len(set(words)) == 5, "One proof must never repeat a passage"


@pytest.mark.parametrize("language", LANGUAGES)
def test_open_when_run_twice_then_two_new_tabs_bound_to_source(
    language: str, host: Any
) -> None:
    assert host.calls == [], "Import must perform no native work"
    real_text.GENERATOR.open(language)
    real_text.GENERATOR.open(language)
    assert len(host.calls) == 2, "Each action opens one tab"
    for text, package_id in host.calls:
        assert package_id == 37 and text.endswith(" "), "Keep source and final space"


@pytest.mark.parametrize("language", LANGUAGES)
def test_run_when_no_font_then_no_draw_or_tab(
    language: str, host: Any, monkeypatch: Any
) -> None:
    host.package = None

    def unexpected(pool: tuple[str, ...], count: int) -> list[str]:
        pytest.fail("No font must refuse before random draws")

    monkeypatch.setattr(real_text.random, "sample", unexpected)
    with pytest.raises(ValueError, match="Open a font"):
        real_text.GENERATOR.open(language)
    assert host.calls == [], "Refusal must open no tab"


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("error_type", [ValueError, RuntimeError, TimeoutError])
def test_open_when_tab_fails_then_one_attempt_and_visible_error(
    language: str, error_type: type[Exception], host: Any
) -> None:
    host.failure = error_type("Proof could not open")
    assert not host.studio.open(real_text.GENERATOR, language)
    assert "Proof could not open" in host.statuses[-1]
    assert len(host.calls) == 1, "Never retry native tab creation"


@pytest.mark.parametrize("language", LANGUAGES)
def test_run_when_font_changes_during_generation_then_captured_id_is_used(
    language: str, host: Any, monkeypatch: Any
) -> None:

    def generate(language) -> str:
        host.package = SimpleNamespace(id=99)
        return "Bound proof. "

    monkeypatch.setattr(real_text, "proof_text", generate)
    with pytest.raises(ValueError, match="source font changed"):
        real_text.GENERATOR.open(language)
    assert host.calls == [("Bound proof. ", 37)], "Do not bind to the replacement font"


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("bad", ["\0", "\u00a0", "\u2028", "\u2029"])
def test_proof_when_corpus_has_lossy_character_then_refused_before_tab(
    language: str, bad: str, host: Any, monkeypatch: Any
) -> None:
    monkeypatch.setattr(
        real_text, "passages", lambda language: ("Safe text.", "Bad" + bad + "text.")
    )
    with pytest.raises(ValueError, match="Unsupported proof character"):
        real_text.GENERATOR.open(language)
    assert host.calls == [], "Check the whole corpus before sampling"


@pytest.mark.parametrize("language", LANGUAGES)
def test_proof_when_empty_corpus_then_clear_refusal(
    language: str, monkeypatch: Any
) -> None:
    monkeypatch.setattr(real_text, "passages", lambda language: ())
    with pytest.raises(ValueError, match="No proof passages"):
        real_text.proof_text(language)


@pytest.mark.parametrize("language", LANGUAGES)
def test_corpus_when_loaded_then_varied_original_prose(
    language: str,
) -> None:
    assert (
        len(real_text.passages(language))
        == len(set(real_text.passages(language)))
        == 24
    )
    assert all(len(text) >= 60 for text in real_text.passages(language)), (
        "Use connected prose"
    )
    joined = " ".join(real_text.passages(language))
    assert any(c.isdigit() for c in joined), "Include figures"
    if language == "spanish":
        assert set("áéíóúüñ¿¡«»") <= set(joined), "Include Spanish proof characters"
        assert "sólo" not in joined and "solo habían cambiado" in joined


def test_real_app_names_when_imported_from_installed_app_then_all_exist() -> None:
    app_src = installed_app_root()
    used = app_names_used([ROOT / "Scripts/Proof/Proof Studio.py"])
    assert used == {"fly.ap.studios.proof_studio": {"show"}}
    check_real_app_names(used)
    saved = {
        k: v for k, v in sys.modules.items() if k.split(".")[0] in {"fly", "fontlabapp"}
    }
    for name in saved:
        del sys.modules[name]
    try:
        real_tabs = importlib.import_module("fly.ap.proof.tabs.text")
        assert Path(real_tabs.__file__).resolve().is_relative_to(app_src.resolve())
        signature = inspect.signature(real_tabs.open_text_tab)
        assert "expected_id" in signature.parameters, "Real App needs expected_id"
        bound = signature.bind("Proof text.", expected_id=37)
        assert bound.arguments["expected_id"] == 37, "App must accept the keyword"
    finally:
        for name in list(sys.modules):
            if name.split(".")[0] in {"fly", "fontlabapp"}:
                del sys.modules[name]
        sys.modules.update(saved)
