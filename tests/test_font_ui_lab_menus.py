# this_file: tests/test_font_ui_lab_menus.py
"""Check lazy dispatch, font capture and paired App exports."""

import ast
import runpy
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("Glyph Browser and Metrics", "glyph_metrics"),
    ("Anchor and Component Inspector", "anchor_components"),
    ("Unicode and Glyph Order Explorer", "unicode_order"),
]


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("font", [None, object()])
@pytest.mark.parametrize("route", ["import", "main"])
def test_real_menu_when_dispatched_then_one_world_and_exact_show(
    monkeypatch, case, font, route
):
    title, module = case
    path = ROOT / "Scripts/Font UI Lab" / f"{title}.py"
    calls = []
    sentinel = object()
    app = ModuleType("fly.ap.fontui." + module)
    app.show = lambda value: calls.append(("show", value)) or sentinel
    world_module = ModuleType("fly.fp.world")

    class FontWorld:
        def __init__(self):
            calls.append(("world",))

        def CurrentFont(self):
            calls.append(("current",))
            return font

    world_module.FontWorld = FontWorld
    monkeypatch.setitem(sys.modules, app.__name__, app)
    monkeypatch.setitem(sys.modules, world_module.__name__, world_module)
    if route == "import":
        namespace = runpy.run_path(str(path), run_name="inspection")
        assert calls == []
        assert namespace["main"]() is sentinel
    else:
        runpy.run_path(str(path), run_name="__main__")
    assert calls == [("world",), ("current",), ("show", font)]
    tree = ast.parse(path.read_text(), feature_version=(3, 11))
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in tree.body)


@pytest.mark.parametrize("case", CASES)
def test_actual_paired_app_when_resolved_through_fly_then_show_exists(case):
    import importlib

    _title, module = case
    loaded = importlib.import_module("fly.ap.fontui." + module)
    assert callable(loaded.show)
    assert set(loaded.__all__) == {
        {
            "glyph_metrics": "GlyphMetrics",
            "anchor_components": "GlyphDetails",
            "unicode_order": "GlyphRecord",
        }[module],
        {
            "glyph_metrics": "metrics",
            "anchor_components": "details",
            "unicode_order": "records",
        }[module],
        "show",
    }


@pytest.mark.parametrize("route", ["import", "main"])
def test_tabular_audit_menu_when_dispatched_then_one_world_and_retained_owner(
    monkeypatch, route
):
    calls = []
    sentinel = object()
    app = ModuleType("fly.ap.fontui.tabular_audit")
    app.show = lambda world: calls.append(("show", world)) or sentinel
    world_module = ModuleType("fly.fp.world")

    class FontWorld:
        def __init__(self):
            calls.append(("world", self))

    world_module.FontWorld = FontWorld
    monkeypatch.setitem(sys.modules, app.__name__, app)
    monkeypatch.setitem(sys.modules, world_module.__name__, world_module)
    path = ROOT / "Scripts/Font UI Lab/Tabular Width Audit.py"
    namespace = runpy.run_path(
        str(path), run_name="__main__" if route == "main" else "inspection"
    )
    if route == "import":
        assert not calls
        assert namespace["main"]() is sentinel
    assert len(calls) == 2 and calls[0][0] == "world"
    assert calls[1] == ("show", calls[0][1])
    tree = ast.parse(path.read_text(), feature_version=(3, 11))
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in tree.body)


def test_tabular_audit_when_actual_fly_resolves_then_direct_submodule_show():
    import importlib

    loaded = importlib.import_module("fly.ap.fontui.tabular_audit")
    canonical = importlib.import_module("fontlabapp.fontui.tabular_audit")
    assert loaded.show is canonical.show
    assert loaded.__all__ == ("show",)
    assert Path(loaded.__file__).name == "tabular_audit.py"


@pytest.mark.parametrize("active", [None, 1, 2])
@pytest.mark.parametrize("route", ["inspection", "__main__"])
def test_kerning_menu_when_real_world_then_capture_once(monkeypatch, active, route):
    import importlib

    from fontlab_fontport import application
    from fontlab_fontport.live import RFont
    from fontlab_fontport.memory import UFOBackend
    from ufoLib2 import Font

    app = importlib.import_module("fly.ap.fontui.kerning_proof")
    canonical = importlib.import_module("fontlabapp.fontui.kerning_proof")
    assert app.show is canonical.show and app.__all__ == ("show",)
    assert Path(app.__file__).name == "kerning_proof.py"
    backends = {identifier: UFOBackend(Font()) for identifier in (1, 2)}
    calls = []

    class Host:
        def __init__(self):
            calls.append("world")

        def font_ids(self):
            return [1, 2]

        def current_font_id(self):
            calls.append("current")
            return active

        def backend(self, identifier, *, owned):
            assert owned is False
            return backends[identifier]

    sentinel = object()

    def show(font):
        calls.append("show")
        assert (
            font is None
            if active is None
            else isinstance(font, RFont) and font._backend is backends[active]
        )
        return sentinel

    monkeypatch.setattr(application, "NativeApplication", Host)
    monkeypatch.setattr(app, "show", show)
    path = ROOT / "Scripts/Font UI Lab/Kerning Proof Workbench.py"
    namespace = runpy.run_path(str(path), run_name=route)
    if route == "inspection":
        assert not calls
        assert namespace["main"]() is sentinel
    assert calls == ["world", "current", "show"]
    assert not any(
        isinstance(node, (ast.Import, ast.ImportFrom))
        for node in ast.parse(path.read_text()).body
    )


@pytest.mark.parametrize("active", [None, 1, 2])
@pytest.mark.parametrize("route", ["inspection", "__main__"])
def test_groups_menu_when_real_world_then_capture_once(monkeypatch, active, route):
    import importlib

    from fontlab_fontport import application
    from fontlab_fontport.live import RFont
    from fontlab_fontport.memory import UFOBackend
    from ufoLib2 import Font

    app = importlib.import_module("fly.ap.fontui.kerning_groups")
    canonical = importlib.import_module("fontlabapp.fontui.kerning_groups")
    assert app.show is canonical.show and app.__all__ == ("show",)
    assert Path(app.__file__).name == "kerning_groups.py"
    backends = {identifier: UFOBackend(Font()) for identifier in (1, 2)}
    calls = []

    class Host:
        def __init__(self):
            calls.append("world")

        def font_ids(self):
            return [1, 2]

        def current_font_id(self):
            calls.append("current")
            return active

        def backend(self, identifier, *, owned):
            assert owned is False
            return backends[identifier]

    sentinel = object()

    def show(font):
        calls.append("show")
        assert (
            font is None
            if active is None
            else isinstance(font, RFont) and font._backend is backends[active]
        )
        return sentinel

    monkeypatch.setattr(application, "NativeApplication", Host)
    monkeypatch.setattr(app, "show", show)
    path = ROOT / "Scripts/Font UI Lab/Kerning Group Explorer.py"
    namespace = runpy.run_path(str(path), run_name=route)
    if route == "inspection":
        assert not calls
        assert namespace["main"]() is sentinel
    assert calls == ["world", "current", "show"]
    assert not any(
        isinstance(node, (ast.Import, ast.ImportFrom))
        for node in ast.parse(path.read_text()).body
    )


@pytest.mark.parametrize("active", [None, 1, 2])
@pytest.mark.parametrize("route", ["inspection", "__main__"])
def test_feature_menu_when_real_world_then_capture_once(monkeypatch, active, route):
    import importlib

    from fontlab_fontport import application
    from fontlab_fontport.live import RFont
    from fontlab_fontport.memory import UFOBackend
    from ufoLib2 import Font

    app = importlib.import_module("fly.ap.fontui.feature_proof")
    canonical = importlib.import_module("fontlabapp.fontui.feature_proof")
    assert app.show is canonical.show and app.__all__ == ["show"]
    assert Path(app.__file__).name == "feature_proof.py"
    backends = {identifier: UFOBackend(Font()) for identifier in (1, 2)}
    calls = []

    class Host:
        def __init__(self):
            calls.append("world")

        def font_ids(self):
            return [1, 2]

        def current_font_id(self):
            calls.append("current")
            return active

        def backend(self, identifier, *, owned):
            assert owned is False
            return backends[identifier]

    sentinel = object()

    def show(font):
        calls.append("show")
        assert (
            font is None
            if active is None
            else isinstance(font, RFont) and font._backend is backends[active]
        )
        return sentinel

    monkeypatch.setattr(application, "NativeApplication", Host)
    monkeypatch.setattr(app, "show", show)
    path = ROOT / "Scripts/Font UI Lab/Feature Source and Proof.py"
    namespace = runpy.run_path(str(path), run_name=route)
    if route == "inspection":
        assert not calls
        assert namespace["main"]() is sentinel
    assert calls == ["world", "current", "show"]
    assert not any(
        isinstance(node, (ast.Import, ast.ImportFrom))
        for node in ast.parse(path.read_text()).body
    )
