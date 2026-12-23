# this_file: tests/test_bracket_layers.py
"""First-party bracket-layer menu contracts; never execute source originals."""

import ast
import runpy
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("folder,method", [("Reports", "show"), ("Proof", "open_tab")])
def test_menu_when_imported_and_run_then_lazy_exact_fly_dispatch(
    monkeypatch, folder, method
):
    path = ROOT / "Scripts" / folder / "Bracket Layers and Components.py"
    calls = []
    for name in ("fly", "fly.ap", "fly.ap.masters.layers.brackets.model"):
        monkeypatch.setitem(sys.modules, name, ModuleType(name))
    setattr(
        sys.modules["fly.ap.masters.layers.brackets.model"],
        method,
        lambda: calls.append(method),
    )
    values = runpy.run_path(str(path), run_name="inspection")
    assert calls == [], "Importing a menu must not access the host"
    values["main"]()
    runpy.run_path(str(path), run_name="__main__")
    assert calls == [method, method]
    tree = ast.parse(path.read_text(), feature_version=(3, 11))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef))
    assert main.returns.value is None
    assert "App>=1.2.0" in ast.get_docstring(tree)


def test_notice_preserves_attribution():
    assert "Fernando Díaz" in (ROOT / "NOTICE").read_text()
