# this_file: tests/test_issue241_fontui_windows.py
"""Spacing Studio provides the former TMetrics Window menu."""

import builtins
import hashlib
import html
import runpy
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = ROOT / "Scripts/Metrics/Spacing Studio.py"
ENTRY = ("studios.spacing_studio", "show")


def test_requirements_when_published_then_name_the_required_app_module():
    module = "fontlabapp.fontui.tmetrics"
    path = SCRIPT
    page = path.relative_to(ROOT / "Scripts").with_suffix("").as_posix()
    page = page.lower().replace(" ", "-")
    for source in (
        path,
        ROOT / f"src_docs/md/scripts/{page}.md",
        ROOT / f"docs/scripts/{page}.html",
    ):
        text = html.unescape(source.read_text())
        assert "App>=1.2.0" not in text, f"{source}: no unproved numeric floor"
        assert module in text, f"{source}: name the App module this tool requires"
        if source != path:
            assert hashlib.sha256(path.read_bytes()).hexdigest() in text
    assert module in runpy.run_path(str(path), run_name="inspection")["INSTALL_HINT"]
    for relative in ("README.md", "src_docs/md/install.md", "docs/install.html"):
        assert module in (ROOT / relative).read_text(), (
            f"{relative}: retain the window exception"
        )


def stub_entry(monkeypatch, module: str, entry: str) -> tuple[list, object]:
    """Install a fake App module; return its call log and the window it returns."""
    calls, window = [], object()
    fake = ModuleType("fly.ap." + module)
    setattr(fake, entry, lambda *args, **kwargs: calls.append((args, kwargs)) or window)
    monkeypatch.setitem(sys.modules, "fly.ap." + module, fake)
    return calls, window


def block_import(monkeypatch, prefix: str) -> None:
    """Make every import of ``prefix`` fail as it does when the package is missing."""
    real = builtins.__import__

    def fake(name, *args, **kwargs):
        if name.startswith(prefix):
            raise ModuleNotFoundError(f"No module named {name!r}", name=name)
        return real(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake)


def test_main_when_called_then_opens_the_window_with_defaults(monkeypatch):
    calls, window = stub_entry(monkeypatch, *ENTRY)
    namespace = runpy.run_path(str(SCRIPT), run_name="inspection")
    assert calls == [], "importing the script must not open a window"
    assert namespace["main"]() is window, "main returns the window the App opened"
    assert calls == [((), {})], "the current font and glyph come from the App defaults"


def test_script_when_run_as_main_then_opens_once(monkeypatch):
    calls, _ = stub_entry(monkeypatch, *ENTRY)
    runpy.run_path(str(SCRIPT), run_name="__main__")
    assert calls == [((), {})]


def test_main_when_app_missing_then_prints_install_hint_without_traceback(
    monkeypatch, capsys
):
    namespace = runpy.run_path(str(SCRIPT), run_name="inspection")
    monkeypatch.delitem(sys.modules, "fly.ap." + ENTRY[0], raising=False)
    block_import(monkeypatch, "fly.ap")
    assert namespace["main"]() is None
    out = capsys.readouterr().out
    assert "fontlab-fontlabapp[fontport]" in out and "fontlab-fly" in out, out


def test_main_when_fontport_missing_then_prints_install_hint(
    monkeypatch, capsys
):
    """An ImportError from the App module (as require_fontport raises) is reported."""
    module, _ = ENTRY
    namespace = runpy.run_path(str(SCRIPT), run_name="inspection")
    monkeypatch.delitem(sys.modules, "fly.ap." + module, raising=False)
    real = builtins.__import__

    def fake(name, *args, **kwargs):
        if name == "fly.ap." + module:
            raise ImportError(
                "needs fontlab-fontport; install it with: pip install 'fontlab-fontlabapp[fontport]'"
            )
        return real(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake)
    assert namespace["main"]() is None
    assert "needs fontlab-fontport" in capsys.readouterr().out


def test_module_level_when_parsed_then_imports_only_the_standard_library():
    import ast

    for node in ast.parse(
        SCRIPT.read_text(), feature_version=(3, 11)
    ).body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = (
                [a.name for a in node.names]
                if isinstance(node, ast.Import)
                else [node.module or ""]
            )
            assert {n.split(".")[0] for n in names} <= sys.stdlib_module_names, (
                f"{SCRIPT}: lazy imports only"
            )


def test_entry_point_when_app_scanned_then_it_is_defined():
    import ast

    from conftest import app_names_used, app_source_path, resolve_app_sources

    module, entry = ENTRY
    assert app_names_used([SCRIPT]) == {"fly.ap." + module: {entry}}
    path = app_source_path(resolve_app_sources(), module)
    if not path.is_file():
        path = path.with_suffix("") / "__init__.py"
    assert path.is_file(), f"App has no module fly.ap.{module} ({path})"
    defined = {
        n.name
        for n in ast.parse(path.read_text()).body
        if isinstance(n, ast.FunctionDef)
    }
    assert entry in defined, f"{path} does not define {entry}"
