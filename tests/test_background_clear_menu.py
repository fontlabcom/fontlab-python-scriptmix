# this_file: tests/test_background_clear_menu.py
"""Both full-font scopes dispatch to shared App without importing native APIs."""

import runpy
import sys
from pathlib import Path
from types import SimpleNamespace as S
import pytest

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize(
    "title,method",
    [
        ("Clear All Layer Backgrounds", "show_all"),
        ("Clear Master Backgrounds", "show_masters"),
    ],
)
def test_complete_scope_dispatch(monkeypatch, title, method):
    calls = []
    monkeypatch.setitem(
        sys.modules,
        "fly.ap.masters.background.clear.model",
        S(**{method: lambda: calls.append(method) or "owned"}),
    )
    destination = f"Scripts/Cleanup/{title}.py"
    module = runpy.run_path(str(ROOT / destination))
    assert not calls
    assert module["main"]() == "owned"
    runpy.run_path(str(ROOT / destination), run_name="__main__")
    assert calls == [method, method]
