# this_file: tests/test_master_text_menu.py
"""Master text comparison reports refusals in Proof Studio without retrying."""

from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest


@pytest.mark.parametrize(
    "error",
    [
        ValueError("Open a font"),
        RuntimeError("native binding held"),
        TimeoutError("deadline"),
    ],
)
def test_open_comparison_reports_a_single_failed_attempt(monkeypatch, error):
    from fontlabapp.studios.proof_studio.generators import Context, Proof, master_text
    from fontlabapp.studios.proof_studio.session import Studio

    statuses = []
    studio = Studio(NS(set_status=statuses.append))
    open_proof = Mock(side_effect=error)
    monkeypatch.setattr(master_text, "_open", open_proof)
    context = Context("characters", {}, proof=Proof(("ABC",)))
    assert not studio.open(master_text.GENERATOR, context.choice, context)
    assert str(error) in statuses[-1]
    open_proof.assert_called_once_with(context.choice, context, immediate=False)
