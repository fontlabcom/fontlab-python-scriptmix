# this_file: tests/test_menu.py
"""Exercise the menu checker on real scripts and a disposable one-tool menu."""

import shutil
import tomllib
from pathlib import Path

import pytest

from menu_layout import check, load_menu, retired, retired_list

ROOT = Path(__file__).resolve().parents[1]


def test_repository_menu_matches_scripts():
    assert check(ROOT) == []


def _old_menu():
    return (ROOT / "provenance/menu-v1.2.17.txt").read_text("utf-8").splitlines()


def test_every_old_script_is_kept_or_retired_in_the_menu():
    old = _old_menu()
    kept = [path for path in old if (ROOT / "Scripts" / path).is_file()]
    assert len(old) == 197 and len(retired(ROOT)) == 160
    assert sorted(kept + retired(ROOT)) == sorted(old)


def test_every_retired_script_has_a_row_in_the_lookup_page():
    page = (ROOT / "src_docs/md/moved.md").read_text("utf-8")
    rows = [
        line.split("|")[1].strip()
        for line in page.splitlines()
        if line.startswith("| ") and not line.startswith(("| Old script", "| ---"))
    ]
    # Two old scripts can share a name. The page adds the old category in brackets.
    names = sorted(
        row.partition(" (Proof)")[0].partition(" (Reports)")[0] for row in rows
    )
    names = [
        name.removesuffix(" (Masters Overview)")
        .removesuffix(" (Components Report)")
        .removesuffix(" (Masters)")
        for name in names
    ]
    assert sorted(names) == sorted(Path(path).stem for path in retired(ROOT))


def test_lookup_page_gives_the_examples_destination_of_each_moved_script():
    menu = tomllib.loads((ROOT / "menu.toml").read_text("utf-8"))
    page = (ROOT / "src_docs/md/moved.md").read_text("utf-8")
    for row in menu["moved"]:
        target = row["destination"].removeprefix("fontlab-python-examples/Scripts/")
        place = target.removesuffix(".py").replace("/", " → ")
        assert f"| {Path(row['path']).stem} | {place} |" in page, row["path"]


def test_install_page_lists_every_retired_script():
    page = (ROOT / "src_docs/md/install.md").read_text("utf-8")
    assert retired_list(ROOT) in page, "run: python3.11 menu_layout.py retired"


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
