# this_file: tests/test_kerning_proof_menus.py
"""Check the signed-off kerning proof modes and single-attempt opening."""

from unittest.mock import Mock

import pytest

MENUS = (
    ("Hoefler Lowercase", "hoefler-lowercase"),
    ("Hoefler Uppercase", "hoefler-uppercase"),
    ("KernKing", "kernking"),
    ("KernSym", "kernsym"),
)


@pytest.mark.parametrize("title,mode", MENUS)
@pytest.mark.parametrize("failure", [False, True])
def test_pattern_opens_original_mode_once(monkeypatch, title, mode, failure):
    from fontlabapp.studios.proof_studio.generators import for_tab, kerning_texts

    (generator,) = (g for g in for_tab("Patterns") if g.scripts.get(mode) == title)
    assert mode in dict(generator.choices).values()
    run = Mock(side_effect=ValueError("owned source failure") if failure else None)
    monkeypatch.setattr(kerning_texts.kerning_proof_api(), "run", run)
    if failure:
        with pytest.raises(ValueError, match="owned source"):
            generator.open(mode)
    else:
        generator.open(mode)
    run.assert_called_once_with(mode)
