# this_file: tests/test_context_proof_menus.py
"""Check the signed-off context proof modes and single-attempt opening."""

from unittest.mock import Mock

import pytest

MENUS = (
    ("Glyphs Between Lowercase", "lowercase"),
    ("Glyphs Between Uppercase", "uppercase"),
    ("Glyphs Between Lining Figures", "lining"),
    ("Glyphs Between Oldstyle Figures", "oldstyle"),
    ("Glyphs Surrounded by H", "H"),
    ("Glyphs Surrounded by I", "I"),
    ("Glyphs Surrounded by HHOHH", "HHOHH"),
    ("Glyphs Surrounded by Nnonn", "nnonn"),
)


@pytest.mark.parametrize("title,mode", MENUS)
@pytest.mark.parametrize("failure", [False, True])
def test_pattern_opens_original_mode_once(monkeypatch, title, mode, failure):
    from fontlabapp.studios.proof_studio.generators import _context, for_tab

    (generator,) = (g for g in for_tab("Patterns") if g.scripts.get(mode) == title)
    assert mode in dict(generator.choices).values()
    run = Mock(side_effect=ValueError("owned source failure") if failure else None)
    monkeypatch.setattr(_context.context_proof_api(), "run", run)
    if failure:
        with pytest.raises(ValueError, match="owned source"):
            generator.open(mode)
    else:
        generator.open(mode)
    run.assert_called_once_with(mode)
