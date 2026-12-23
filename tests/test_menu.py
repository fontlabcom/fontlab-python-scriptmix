# this_file: tests/test_menu.py
"""Exercise the menu checker on real scripts and a disposable one-tool menu."""

import shutil
from pathlib import Path

import pytest

from menu_layout import check, load_menu

ROOT = Path(__file__).resolve().parents[1]


def test_repository_menu_matches_scripts():
    assert check(ROOT) == []


@pytest.fixture
def menu(tmp_path):
    tool = next(t for t in load_menu() if t.get("flm", True))
    script = tmp_path / "Scripts" / tool["path"]
    script.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / "Scripts" / tool["path"], script)
    manifest = tmp_path / "menu.toml"
    manifest.write_text(
        f'[[tool]]\npath = "{tool["path"]}"\ntitle = "Sample"\n'
        'summary = "Draw a sample."\nopens = ""\ncovers = ["Old/Sample.py"]\n'
    )
    assert check(tmp_path) == []
    return manifest, script


def test_file_without_row(menu, tmp_path):
    manifest, _ = menu
    manifest.write_text("")
    assert any("file without row" in p for p in check(tmp_path))


def test_row_without_file(menu, tmp_path):
    _, script = menu
    script.unlink()
    assert any("row without file" in p for p in check(tmp_path))


def test_duplicate_path_and_coverage(menu, tmp_path):
    manifest, _ = menu
    manifest.write_text(manifest.read_text() * 2)
    problems = check(tmp_path)
    assert any("duplicate path" in p for p in problems)
    assert any("duplicate covers" in p for p in problems)


def test_duplicate_within_action(menu, tmp_path):
    manifest, _ = menu
    manifest.write_text(manifest.read_text().replace('"]', '", "Old/Sample.py"]'))
    assert any("duplicate covers" in p for p in check(tmp_path))


def test_wrong_depth(menu, tmp_path):
    _, script = menu
    script.rename(script.parent.parent / script.name)
    assert any("wrong folder depth" in p for p in check(tmp_path))


@pytest.mark.parametrize("missing", ["docstring", "this_file", "FLM"])
def test_missing_script_metadata(menu, tmp_path, missing):
    _, script = menu
    lines = {
        "this_file": f"# this_file: {script.relative_to(tmp_path).as_posix()}",
        "FLM": "# FLM: Sample",
        "docstring": '"""Draw a sample."""',
    }
    del lines[missing]
    script.write_text("\n".join(lines.values()))
    assert any(missing in p for p in check(tmp_path))


def test_script_edit_needs_no_hash_update(menu, tmp_path):
    _, script = menu
    with script.open("a") as source:
        source.write("\n# An ordinary source edit.\n")
    assert check(tmp_path) == []


def test_bad_toml_reports_the_manifest(menu, tmp_path):
    manifest, _ = menu
    manifest.write_text("[[tool]")
    assert check(tmp_path)[0].startswith("menu.toml:")


@pytest.mark.parametrize("kind", ["moved", "removed"])
def test_history_is_not_an_active_tool(menu, tmp_path, kind):
    manifest, script = menu
    destination = (
        "fontlab-python-examples/Scripts/Tools/New.py"
        if kind == "moved"
        else "View menu"
    )
    entry = (
        f'[[{kind}]]\npath = "Tools/Former.py"\ndestination = "{destination}"\n'
        'reason = "Replaced."\ncovers = ["Old/Former.py"]\n'
    )
    active = manifest.read_text()
    manifest.write_text(active + entry)
    assert check(tmp_path) == []
    assert len(load_menu(tmp_path)) == 1
    for old, new in [
        ("Replaced.", " "),
        (destination, ""),
        ("Old/Former.py", "Old/Sample.py"),
        ("Tools/Former.py", script.relative_to(tmp_path / "Scripts").as_posix()),
        ("Tools/Former.py", "../Former.py"),
        ("Old/Former.py", "Tools/Former.py"),
    ]:
        manifest.write_text(active + entry.replace(old, new))
        assert check(tmp_path), (old, new)
    manifest.write_text(active + entry * 2)
    assert check(tmp_path)


def test_move_requires_examples_script_path(menu, tmp_path):
    manifest, _ = menu
    with manifest.open("a") as stream:
        stream.write(
            '[[moved]]\npath = "Tools/Former.py"\nreason = "Demo."\ncovers = []\n'
            'destination = "fontlab-python-examples/Scripts/../New.py"\n'
        )
    assert any("invalid Examples destination" in p for p in check(tmp_path))
