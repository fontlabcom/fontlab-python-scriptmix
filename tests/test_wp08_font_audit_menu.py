# this_file: tests/test_wp08_font_audit_menu.py
"""The S59 launcher preserves the original complete Case Coverage callbacks."""

import runpy
from unittest.mock import Mock

import pytest
import test_case_coverage as original


def test_main_when_invoked_then_shared_owner_receives_all_policies(monkeypatch):
    from fontlabapp.studios.font_audit import practical

    module, categories = original.menu.__wrapped__(monkeypatch)
    show = Mock(return_value="owned")
    monkeypatch.setattr(practical, "show", show)
    assert module["main"]() == "owned"
    assert show.call_args.kwargs == {
        "classify": categories,
        "case_metadata": module["metadata"],
        "case_preferred": module["preferred"],
    }
    runpy.run_path(str(original.SCRIPT), run_name="__main__")
    assert show.call_count == 2
    show.side_effect = ValueError("native source unavailable")
    with pytest.raises(ValueError, match="native source"):
        module["main"]()
