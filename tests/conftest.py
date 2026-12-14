# this_file: tests/conftest.py
"""Resolve helper sources without importing FontLab or Qt binaries."""

import os
from importlib.metadata import distribution
from pathlib import Path
from types import SimpleNamespace

import pytest
from fontlabapp._legacy import ALIASES


def app_module_name(handle: str) -> str:
    """Resolve a local fixture handle to the canonical App module, never an alias."""
    name = "fontlabapp." + handle
    return ALIASES.get(name, name)


def app_source_path(root: Path, handle: str) -> Path:
    """Locate the real implementation in either installed or explicit sources."""
    return root.joinpath(*app_module_name(handle).split(".")[1:]).with_suffix(".py")


def app_namespace(namespace=None, **modules):
    """Build the domain tree for owned App doubles using local fixture handles."""
    namespace = namespace if namespace is not None else SimpleNamespace()
    for handle, module in modules.items():
        parts = app_module_name(handle).split(".")[1:]
        parent = namespace
        for part in parts[:-1]:
            if part not in vars(parent):
                setattr(parent, part, SimpleNamespace())
            parent = vars(parent)[part]
        setattr(parent, parts[-1], module)
    return namespace


def register_app_module(patch, handle: str, module) -> None:
    """Mirror importlib's parent bindings when a test loads a real file itself."""
    import importlib.util
    import sys

    parts = app_module_name(handle).split(".")
    parent = sys.modules["fontlabapp"]
    root = resolve_app_sources()
    for index in range(1, len(parts)):
        fullname = ".".join(parts[: index + 1])
        if index == len(parts) - 1:
            child = module
        else:
            child = sys.modules.get(fullname)
            if child is None:
                spec = importlib.util.spec_from_loader(
                    fullname, loader=None, is_package=True
                )
                child = importlib.util.module_from_spec(spec)
                child.__path__ = [str(root.joinpath(*parts[1 : index + 1]))]
        patch.setitem(sys.modules, fullname, child)
        patch.setitem(vars(parent), parts[index], child)
        parent = child


def original_source(root: Path, relative: str) -> Path:
    """Resolve an opt-in byte audit; absent external sources skip only that audit."""
    import json

    archive = os.environ.get("FONTLAB_PRESERVED_ROOT")
    if archive:
        records = json.loads(
            (Path(__file__).parents[1] / "rescue-index.json").read_text()
        )
        record = records["preserved_sources"].get(relative)
        assert record is not None, f"No historical source record: {relative}"
        current = Path(archive) / record["path"]
    else:
        current = root / relative
        if not current.is_file():
            current = root / relative.replace("/_old/", "/rescued/", 1)
    source_folder = (
        Path(*current.parts[: current.parts.index("rescued") + 1])
        if "rescued" in current.parts
        else current.parent
    )
    if not source_folder.is_dir():
        pytest.skip(
            f"External historical sources absent: {source_folder}; restore the archive for this opt-in byte audit"
        )
    assert current.is_file(), f"Missing requested original: {current}"
    return current


def pytest_addoption(parser):
    parser.addoption(
        "--original-source-root",
        type=Path,
        default=None,
        help="Opt in to original-byte comparisons; absent external source folders skip those audits",
    )

    parser.addoption(
        "--audit-rescued-sources",
        action="store_true",
        help="Opt in to hashing the external rescued archive (FONTLAB_PRESERVED_ROOT)",
    )


@pytest.fixture(scope="session")
def rescued_source_root(request):
    """Only explicit source-byte audits need an externally restored archive."""
    if not request.config.getoption("--audit-rescued-sources"):
        pytest.skip("External source-byte audit requires --audit-rescued-sources")
    root = Path(
        os.environ.get("FONTLAB_PRESERVED_ROOT", str(Path(__file__).parents[1]))
    )
    if not (root / "rescued").is_dir():
        pytest.skip(
            "External rescued/ archive absent; restore it at FONTLAB_PRESERVED_ROOT for the opt-in byte audit"
        )
    return root


def installed_app_root() -> Path:
    """Find App's package folder for a regular or a path-based editable install."""
    root = Path(distribution("fontlab-fontlabapp").locate_file("fontlabapp"))
    if root.is_dir():
        return root
    # An editable install only adds its src folder to sys.path. PathFinder searches
    # sys.path and ignores the module doubles that tests put in sys.modules.
    from importlib.machinery import PathFinder

    spec = PathFinder.find_spec("fontlabapp")
    assert spec is not None and spec.submodule_search_locations, (
        f"fontlab-fontlabapp is installed but its package folder was not found: {root}"
    )
    return Path(next(iter(spec.submodule_search_locations)))


def resolve_app_sources(required_helpers=None):
    """Resolve before per-test module doubles replace fontlabapp."""
    override = os.environ.get("SCRIPTMIX_APP_SOURCE")
    root = Path(override) if override else installed_app_root()
    required_helpers = required_helpers or (
        "scripting",
        "_font_info_dialog",
        "_features_dialog",
        "feature_code",
        "_names_dialog",
        "_kerning_dialog",
        "kerning_edit",
        "kerning_batch",
        "_kerning_edit_dialog",
        "_kerning_value_dialog",
        "kerning_selection",
        "proof",
        "_proof_dialog",
        "_proof_views",
        "masters",
        "_masters_dialog",
        "_masters_views",
        "inspectors",
        "_inspectors_dialog",
        "_inspectors_views",
        "components",
        "_components_dialog",
        "_components_views",
        "anchors",
        "_anchors_dialog",
        "_anchors_views",
        "unreferenced",
        "interpolation",
        "_review_dialog",
        "_interpolation_view",
        "node_coordinates",
        "master_switcher",
        "_switcher_dialog",
        "guides",
        "_guides_sources",
        "_guides_dialog",
        "_guides_views",
        "guide_records",
        "guide_rewrite",
        "_guide_rewrite_dialog",
        "_guide_editor_dialog",
        "anchor_copy",
        "_anchor_copy_dialog",
        "script_completion",
    )
    for name in required_helpers:
        path = app_source_path(root, name)
        assert path.is_file(), f"Missing App helper: {name} ({path})"
    return root


@pytest.fixture(scope="session")
def app_sources():
    """Load the real host-free completion helper before replacing package namespaces."""
    import importlib
    import importlib.util
    import sys

    root = resolve_app_sources()
    importlib.import_module("fontlabapp")
    name = "fontlabapp.core.completion"
    spec = importlib.util.spec_from_file_location(
        name, app_source_path(root, "core.completion")
    )
    module = importlib.util.module_from_spec(spec)
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(sys.modules, name, module)
        spec.loader.exec_module(module)
        yield root


def app_names_used(paths) -> dict[str, set[str]]:
    """Return ``{"fly.ap.<module>": {names}}`` for every App name the scripts use.

    Count canonical App imports and both Fly import forms: ``from fly.ap.x import name`` and
    ``import fly.ap.x as alias`` followed by ``alias.name``.
    """
    import ast
    from menu_layout import _menu_bytes

    found: dict[str, set[str]] = {}
    root = Path(__file__).resolve().parents[1]
    for path in paths:
        path = Path(path).resolve()
        # Removed menus keep their historical import contract as verified data.
        text = (
            _menu_bytes(root, path.relative_to(root).as_posix()).decode()
            if path.is_relative_to(root / "Scripts")
            else path.read_text()
        )
        tree = ast.parse(text)
        aliases: dict[str, str] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(
                ("fly.ap.", "fontlabapp.")
            ):
                module = node.module.replace("fontlabapp.", "fly.ap.", 1)
                found.setdefault(module, set()).update(a.name for a in node.names)
            elif isinstance(node, ast.Import):
                for item in node.names:
                    if item.name.startswith(("fly.ap.", "fontlabapp.")) and item.asname:
                        module = item.name.replace("fontlabapp.", "fly.ap.", 1)
                        aliases[item.asname] = module
                        found.setdefault(module, set())
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id in aliases
            ):
                found[aliases[node.value.id]].add(node.attr)
    return found


def check_real_app_names(used: dict[str, set[str]]) -> None:
    """Import the real Fly and the installed App, with no fakes; check every name.

    Each ``fly.ap.<module>`` must be the very ``fontlabapp.<module>`` object
    from the installed App (or ``SCRIPTMIX_APP_SOURCE``), and must have every
    name in ``used``. Fly comes from the environment (``PYTHONPATH`` or an
    installed wheel). All ``fly`` and ``fontlabapp`` modules are restored after.
    """
    import importlib
    import importlib.util
    import sys

    app_root = resolve_app_sources()
    roots = {"fly", "fontlabapp"}
    saved = {k: v for k, v in sys.modules.items() if k.split(".")[0] in roots}
    for key in saved:
        del sys.modules[key]
    try:
        assert importlib.util.find_spec("fly") is not None, (
            "Put Fly on PYTHONPATH or install it to check the real App names"
        )
        fly = importlib.import_module("fly")
        assert fly.ALIASES["ap"] == "fontlabapp"
        for module_name, wanted in used.items():
            module = importlib.import_module(module_name)
            canonical = "fontlabapp." + module_name.removeprefix("fly.ap.")
            assert module is sys.modules[canonical], module_name
            assert Path(module.__file__).resolve().is_relative_to(app_root.resolve()), (
                module_name,
                module.__file__,
            )
            for attribute in wanted:
                assert hasattr(module, attribute), f"{module_name}.{attribute}"
    finally:
        for key in [k for k in sys.modules if k.split(".")[0] in roots]:
            del sys.modules[key]
        sys.modules.update(saved)


@pytest.fixture
def real_app(monkeypatch):
    """Load the real installed App helpers over owned FontLab and Qt fakes.

    Scripts reach shared code as ``fly.ap.<module>``. This fixture returns
    ``load(qt=..., fontlab=..., scripting={...}, completion=..., modules=[...])``.
    ``load`` imports fresh ``fontlabapp`` submodules after it registers the
    fakes as ``PythonQt`` and ``fontlab``, so App modules that bind Qt or
    scripting names at import see the fakes. ``scripting`` replaces named
    ``fontlabapp.core.scripting`` functions (font and selection access, panel
    lifecycle). Each loaded module is also registered as ``fly.ap.<module>``,
    the same object, as Fly does. It returns ``{name: module}``.

    After the test, every ``fontlabapp`` submodule and package attribute is
    restored exactly, so other tests see the App as before.
    """
    import importlib
    import sys

    package = importlib.import_module("fontlabapp")
    saved = {k: v for k, v in sys.modules.items() if k.startswith("fontlabapp.")}
    attributes = dict(vars(package))
    package_attributes = [
        (module, dict(vars(module)))
        for module in saved.values()
        if hasattr(module, "__path__")
    ]

    def load(*, qt, fontlab, scripting=None, completion=None, modules=()):
        for key in [k for k in sys.modules if k.startswith("fontlabapp.")]:
            del sys.modules[key]
        monkeypatch.setitem(sys.modules, "PythonQt", qt)
        monkeypatch.setitem(sys.modules, "fontlab", fontlab)
        shared = importlib.import_module("fontlabapp.core.scripting")
        for name, value in (scripting or {}).items():
            assert hasattr(shared, name), f"fontlabapp.core.scripting has no {name}"
            setattr(shared, name, value)
        helper = importlib.import_module("fontlabapp.core.completion")
        if completion is not None:
            helper.install = completion
        loaded = {"scripting": shared, "script_completion": helper}
        for name in modules:
            loaded[name] = importlib.import_module(app_module_name(name))
        for name, module in loaded.items():
            monkeypatch.setitem(
                sys.modules,
                app_module_name(name).replace("fontlabapp.", "fly.ap.", 1),
                module,
            )
        fly = sys.modules.get("fly")
        if fly is not None and "ap" in vars(fly):
            app_namespace(fly.ap, **loaded)
        return loaded

    yield load
    for key in [k for k in sys.modules if k.startswith("fontlabapp.")]:
        del sys.modules[key]
    sys.modules.update(saved)
    # Canonical imports bind children on parent packages as well as sys.modules.
    for parent, original in package_attributes:
        for key in list(vars(parent)):
            if key not in original:
                delattr(parent, key)
        for key, value in original.items():
            setattr(parent, key, value)
    for key in [k for k in vars(package) if k not in attributes]:
        delattr(package, key)
    for key, value in attributes.items():
        setattr(package, key, value)


@pytest.fixture(autouse=True)
def canonical_app_bindings():
    """Repair package child bindings left by isolated Fly/module test doubles."""
    import sys

    for name, module in sorted(sys.modules.copy().items()):
        if name.startswith("fontlabapp."):
            parent, _, child = name.rpartition(".")
            owner = sys.modules.get(parent)
            if owner is not None:
                vars(owner)[child] = module
