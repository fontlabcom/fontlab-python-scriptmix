# this_file: tests_docs/test_source_snapshot.py
"""Public metadata retains exact source identity without rendering implementation."""

import hashlib
import importlib.util
from pathlib import Path
from urllib.parse import quote

import pytest

from tests_docs.menu_fixture import add_report

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "name", ["A (B).py", "Accented Ż.py", "Tick's Proof.py", "Dots.A.py"]
)
def test_menu_source_when_filename_contains_punctuation_then_exact_safe_include(
    tmp_path, name
):
    spec = importlib.util.spec_from_file_location(
        "owned_menu_docs", ROOT / "src_docs/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    source = add_report(
        tmp_path, name, '"""Owned report fixture."""\nprint("source is not executed")\n'
    )
    data = source.read_bytes()
    module.catalogue(tmp_path, revision="a" * 40)
    pages = [
        p
        for p in (tmp_path / "src_docs/md/scripts").glob("*/*.md")
        if p.name != "index.md"
    ]
    assert len(pages) == 1
    text = pages[0].read_text()
    digest = hashlib.sha256(data).hexdigest()
    assert "Owned report fixture." in text
    assert digest in text
    assert (
        "https://github.com/fontlabcom/fontlab-python-scriptmix/blob/"
        + "a" * 40
        + "/"
        + quote(source.relative_to(tmp_path).as_posix(), safe="/")
        in text
    )
    assert "codeinclude" not in text and 'print("source is not executed")' not in text
    assert (tmp_path / ".build/menu-sources" / (digest + ".py")).read_bytes() == data
    assert source.read_bytes() == data


@pytest.mark.parametrize("revision", ["", "main", "0" * 39, "g" * 40])
def test_catalogue_when_revision_invalid_then_existing_output_survives(
    tmp_path, revision
):
    spec = importlib.util.spec_from_file_location(
        "owned_menu_docs", ROOT / "src_docs/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    output = tmp_path / "src_docs/md/scripts/sentinel.md"
    output.parent.mkdir(parents=True)
    output.write_bytes(b"owned prior output")
    with pytest.raises(ValueError, match="complete source commit"):
        module.catalogue(tmp_path, revision=revision)
    assert output.read_bytes() == b"owned prior output"


def _build_module():
    spec = importlib.util.spec_from_file_location(
        "owned_menu_docs", ROOT / "src_docs/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git(repo, *args):
    import subprocess

    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def _repo_with_scripts(tmp_path):
    add_report(tmp_path, "Committed.py", '"""Committed."""\n')
    dirty = add_report(tmp_path, "Dirty.py", '"""Dirty."""\n')
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "Scripts", "menu.toml")
    _git(tmp_path, "commit", "-qm", "init")
    import subprocess

    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=tmp_path, text=True
    ).strip()
    return dirty, head


def test_catalogue_when_menu_is_committed_then_link_is_kept(tmp_path):
    _, head = _repo_with_scripts(tmp_path)
    _build_module().catalogue(tmp_path, revision=head)
    page = (tmp_path / "src_docs/md/scripts/reports/committed.md").read_text()
    assert f"/blob/{head}/Scripts/Reports/Committed.py" in page


def test_catalogue_when_menu_is_dirty_then_no_false_immutable_link(tmp_path):
    dirty, head = _repo_with_scripts(tmp_path)
    dirty.write_text(dirty.read_text().replace('"""Dirty."""', '"""Dirty edited."""'))
    _build_module().catalogue(tmp_path, revision=head)
    page = (tmp_path / "src_docs/md/scripts/reports/dirty.md").read_text()
    assert "/blob/" not in page
    assert "not committed at" in page and head[:12] in page
    assert hashlib.sha256(dirty.read_bytes()).hexdigest() in page
    assert (
        "/blob/" in (tmp_path / "src_docs/md/scripts/reports/committed.md").read_text()
    )


def test_catalogue_when_menu_is_untracked_then_no_false_immutable_link(tmp_path):
    _, head = _repo_with_scripts(tmp_path)
    add_report(tmp_path, "Fresh.py", '"""Fresh."""\n')
    _build_module().catalogue(tmp_path, revision=head)
    page = (tmp_path / "src_docs/md/scripts/reports/fresh.md").read_text()
    assert "/blob/" not in page and "not committed at" in page


def test_committed_pages_when_linked_then_blob_exists_at_revision_with_page_hash():
    """Every committed immutable link resolves to the exact bytes whose SHA256 the page states."""
    import re
    import subprocess
    from urllib.parse import unquote

    root = Path(__file__).resolve().parents[1]
    pattern = re.compile(r"/blob/([0-9a-f]{40})/(\S+?)\)")
    problems = []
    for page in sorted((root / "src_docs/md/scripts").rglob("*.md")):
        text = page.read_text()
        link = pattern.search(text)
        if not link:
            continue
        revision, path = link.group(1), unquote(link.group(2))
        shown = subprocess.run(
            ["git", "show", f"{revision}:{path}"],
            cwd=root,
            capture_output=True,
            check=False,
        )
        digest = re.search(r"SHA256: `([0-9a-f]{64})`", text)
        if (
            shown.returncode
            or not digest
            or hashlib.sha256(shown.stdout).hexdigest() != digest.group(1)
        ):
            problems.append(f"{page.relative_to(root)} -> {revision[:12]}:{path}")
    assert not problems, "Stale immutable links:\n" + "\n".join(problems)
