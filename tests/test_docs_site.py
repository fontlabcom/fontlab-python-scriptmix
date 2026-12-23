# this_file: tests/test_docs_site.py
"""Check generated documentation against the actual shipped menu sources."""

import hashlib
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests_docs.menu_fixture import add_report

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("command", [["src_docs/build.py"], ["-m", "src_docs.build"]])
def test_build_cli_shows_help(command):
    help_text = subprocess.check_output(
        [sys.executable, *command, "--help"], cwd=ROOT, text=True
    )
    assert "--serve" in help_text


def test_catalogue_when_built_then_every_menu_has_exact_source_inclusion(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "docs_build", ROOT / "src_docs/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    shutil.copytree(ROOT / "Scripts", tmp_path / "Scripts")
    shutil.copy(ROOT / "menu.toml", tmp_path)
    module.catalogue(tmp_path, revision="a" * 40)
    menus = sorted((ROOT / "Scripts").glob("*/*.py"))
    pages = list((tmp_path / "src_docs/md/scripts").glob("*/*.md"))
    pages = [p for p in pages if p.name != "index.md"]
    assert len(menus) == len(pages), "Every menu needs its own source page"
    for source in menus:
        text = "\n".join(p.read_text() for p in pages if source.stem in p.read_text())
        assert hashlib.sha256(source.read_bytes()).hexdigest() in text
        assert "<!--codeinclude-->" not in text


def test_catalogue_when_menu_is_removed_then_stale_page_is_removed(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "docs_build", ROOT / "src_docs/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    source = add_report(tmp_path, "A report.py", '"""Read a font."""\n')
    module.catalogue(tmp_path, revision="a" * 40)
    source.unlink()
    with pytest.raises(ValueError, match="A report.py"):
        module.catalogue(tmp_path, revision="a" * 40)
    assert (tmp_path / "src_docs/md/scripts/reports/a-report.md").exists()
    (tmp_path / "menu.toml").write_text("tool = []\n")
    module.catalogue(tmp_path, revision="a" * 40)
    assert not [
        p
        for p in (tmp_path / "src_docs/md/scripts").glob("*/*.md")
        if p.name != "index.md"
    ], "Removed menus must not remain documented"


def test_catalogue_when_filenames_collapse_to_one_slug_then_refuses(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "docs_build", ROOT / "src_docs/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    add_report(tmp_path, "A B.py", '"""Read a font."""\n')
    add_report(tmp_path, "A-B.py", '"""Read a font."""\n')
    (tmp_path / "Scripts/ignored.txt").write_text("not a menu")
    (tmp_path / "Scripts/Empty").mkdir()
    with pytest.raises(ValueError, match="Duplicate documentation slug"):
        module.catalogue(tmp_path, revision="a" * 40)


@pytest.mark.parametrize(
    "arguments,command", [([], "build"), (["--serve", "--offline"], "serve")]
)
def test_main_when_mode_is_selected_then_runs_strict_properdocs(
    monkeypatch, arguments, command
):
    spec = importlib.util.spec_from_file_location(
        "docs_build", ROOT / "src_docs/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    called = []
    monkeypatch.setattr(module, "catalogue", lambda root: called.append(root))
    monkeypatch.setattr(
        module.subprocess, "run", lambda args, **kwargs: called.append(args)
    )
    monkeypatch.setattr(sys, "argv", ["build.py", *arguments])
    module.main()
    assert called == [
        ROOT,
        ["properdocs", command, "--strict", "-f", "src_docs/mkdocs.yml"],
    ]
