# this_file: tests/test_curated_delivery.py
"""Check live script conventions, distribution requirements and credits."""

import ast
import tomllib
from pathlib import Path

from menu_layout import load_menu

ROOT = Path(__file__).resolve().parents[1]


def test_active_menu_uses_title_case_categories_and_no_archive_dispatchers():
    for path in (ROOT / "Scripts").rglob("*.py"):
        relative = path.relative_to(ROOT).as_posix()
        assert len(Path(relative).parts) == 3, relative
        assert path.parent.name == path.parent.name.title(), relative
        source = path.read_text()
        ast.parse(source, filename=relative, feature_version=(3, 11))
        assert "rescued_examples" not in source, relative
        assert "# this_file: " + relative in source.splitlines()[:5], relative
        assert "native compatibility is pending" not in source, relative


def test_active_menu_has_no_stale_sourceless_compiled_launchers():
    stale = [
        str(path.relative_to(ROOT))
        for path in (ROOT / "Scripts").rglob("*.pyc")
        if "__pycache__" not in path.parts
    ]
    assert not stale, f"Preserve and remove old compiled menu entries: {stale}"


def test_readme_distinguishes_third_party_code_from_authors_samples():
    readme = " ".join((ROOT / "README.md").read_text().split())
    assert "Third-party and Glyphs-corpus original bodies are not copied" in readme
    assert "The author's own Apache-2.0 FontLab samples may be adapted" in readme


def test_backlog_when_a_port_exists_then_its_row_is_not_unported():
    ported = {path for row in load_menu() for path in [row["path"], *row["covers"]]}
    for line in (ROOT / "PORTING-BACKLOG.md").read_text().splitlines():
        if line.startswith("| ") and line.count("|") == 4:
            menu, status = line.split("|")[1].strip(), line.split("|")[3].strip()
            if menu in ported:
                assert not status.startswith("Unported"), menu


def test_app_floor_matches_mask_scripts_and_installed_app():
    import json
    from importlib.metadata import distribution

    from packaging.requirements import Requirement
    from packaging.version import Version

    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    dependencies = project["tool"]["fontlab-install"]["dependencies"]
    (app,) = [
        Requirement(dep) for dep in dependencies if dep.startswith("fontlab-fontlabapp")
    ]
    assert str(app.specifier) == ">=1.2.45"
    dist = distribution(app.name)
    installed = Version(dist.version)
    # Test the matching editable source before its first release.
    if installed.is_devrelease and installed.release == (1, 2, 44):
        origin = json.loads(dist.read_text("direct_url.json") or "{}")
        assert origin.get("dir_info", {}).get("editable")
    else:
        assert installed in app.specifier
    for path in (ROOT / "Scripts").rglob("*.py"):
        source = path.read_text()
        if "fly.ap.masters.background.mask" in source:
            doc = ast.get_docstring(ast.parse(source)) or ""
            assert f"Setup: App{app.specifier}" in doc, path


PROCESS_WORDS = (
    "reviewed App",
    "reviewed unpublished",
    "App helper",
    "issue 12",
    "Issue 12",
    "batch S",
    "batch G",
)


def test_script_docstrings_when_public_then_no_process_jargon():
    found = []
    for path in sorted((ROOT / "Scripts").rglob("*.py")):
        doc = ast.get_docstring(ast.parse(path.read_text())) or ""
        found += [
            f"{path.relative_to(ROOT)}: {word}" for word in PROCESS_WORDS if word in doc
        ]
    assert not found, found
