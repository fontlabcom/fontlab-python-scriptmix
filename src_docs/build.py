# this_file: src_docs/build.py
"""Build a source-backed menu catalogue without importing FontLab scripts."""

import argparse
import ast
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

if __name__ == "__main__" and not __package__:  # Running python src_docs/build.py directly.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from menu_layout import ROOT, check


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def committed_blobs(root: Path, revision: str) -> dict[str, str] | None:
    """Map each committed Scripts path at ``revision`` to its git blob id.

    Returns None when ``root`` is not itself a git checkout (fixtures), where no
    claim about commits can be checked.
    """
    top = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if top.returncode or Path(top.stdout.strip()).resolve() != root.resolve():
        return None
    listing = subprocess.check_output(
        ["git", "ls-tree", "-r", "-z", revision, "--", "Scripts"], cwd=root, text=True
    )
    blobs = {}
    for entry in filter(None, listing.split("\0")):
        meta, path = entry.split("\t", 1)
        blobs[path] = meta.split()[2]
    return blobs


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def catalogue(root: Path, *, revision: str | None = None) -> None:
    """Retain every menu description, exact source hash and immutable source link."""
    if revision is None:
        revision = subprocess.check_output(
            ["git", "log", "-1", "--format=%H", "--", "Scripts"], cwd=root, text=True
        ).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("A complete source commit is required")
    if problems := check(root):
        raise ValueError("\n".join(problems))
    blobs = committed_blobs(root, revision)
    output = root / "src_docs/md/scripts"
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    snapshots = root / ".build/menu-sources"
    if snapshots.exists():
        shutil.rmtree(snapshots)
    snapshots.mkdir(parents=True)
    index = [
        "# Script catalogue",
        "",
        "Choose a category, then a script. Each page retains its usage and exact source identity.",
        "",
    ]
    for folder in sorted((root / "Scripts").iterdir()):
        if not folder.is_dir():
            continue
        sources = sorted(folder.glob("*.py"))
        if not sources:
            continue
        category = output / slug(folder.name)
        category.mkdir()
        lines = [f"# {folder.name}", ""]
        index.append(f"## {folder.name}")
        index.append("")
        for source in sources:
            target = category / (slug(source.stem) + ".md")
            if target.exists():
                raise ValueError(f"Duplicate documentation slug: {source.name}")
            data = source.read_bytes()
            snapshot = snapshots / (hashlib.sha256(data).hexdigest() + ".py")
            snapshot.write_bytes(data)
            description = (
                ast.get_docstring(ast.parse(data))
                or "Read the source before running this script."
            )
            header = (
                f"this_file: {target.relative_to(root).as_posix()}\n"
                f"tags: {json.dumps([folder.name])}\n"
                f"categories: {json.dumps([folder.name])}\n"
            )
            text = f"---\n{header}---\n\n# {source.stem}\n\n{description}\n\n"
            text += f"Run **{folder.name} > {source.stem}** from FontLab's Scripts menu.\n\n"
            text += "Read [installation](../../install.md) and [working with scripts](../../use.md) before use.\n\n"
            relative = source.relative_to(root).as_posix()
            text += (
                "## Source identity\n\n"
                + f"SHA256: `{hashlib.sha256(data).hexdigest()}`\n\n"
            )
            if blobs is None or blobs.get(relative) == blob_id(data):
                text += (
                    f"[Python source at `{revision[:12]}`](https://github.com/fontlabcom/fontlab-python-scriptmix/blob/"
                    + revision
                    + "/"
                    + quote(relative, safe="/")
                    + ")\n"
                )
            else:
                # The bytes hashed above are not those committed at ``revision``.
                text += f"This source is not committed at `{revision[:12]}`; no immutable link is offered.\n"
            target.write_text(text)
            lines.append(f"- [{source.stem}]({target.name})")
            index.append(f"- [{source.stem}]({slug(folder.name)}/{target.name})")
        (category / "index.md").write_text("\n".join(lines) + "\n")
        index.append("")
    (output / "index.md").write_text("\n".join(index).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline", action="store_true", help="use cached build dependencies"
    )
    parser.add_argument(
        "--serve", action="store_true", help="preview locally with Markdown editing"
    )
    args = parser.parse_args()
    catalogue(ROOT)
    command = [
        "properdocs",
        "serve" if args.serve else "build",
        "--strict",
        "-f",
        "src_docs/mkdocs.yml",
    ]
    subprocess.run(command, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
