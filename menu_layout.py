# this_file: menu_layout.py
"""Check the FontLab Scripts menu without importing or executing its tools."""

import ast
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _entries(menu: dict, key: str) -> list[dict]:
    rows = menu.get(key, [])
    if not isinstance(rows, list) or not all(isinstance(t, dict) for t in rows):
        raise ValueError(f"Expected [[{key}]] entries")
    return rows


def load_menu(root: Path = ROOT) -> list[dict]:
    """Read only active tools in menu order."""
    return _entries(tomllib.loads((root / "menu.toml").read_text("utf-8")), "tool")


def retired(root: Path = ROOT) -> list[str]:
    """Return the 1.2.17 scripts that the menu merged into a tool or moved away."""
    menu = tomllib.loads((root / "menu.toml").read_text("utf-8"))
    gone = {old for tool in _entries(menu, "tool") for old in tool["covers"]}
    for row in [*_entries(menu, "moved"), *_entries(menu, "removed")]:
        gone.update([row["path"], *row["covers"]])
    old = (root / "provenance/menu-v1.2.17.txt").read_text("utf-8").splitlines()
    return [path for path in old if path in gone]


def retired_list(root: Path = ROOT) -> str:
    """Return the retired scripts as Markdown, one line for each category."""
    folders: dict[str, list[str]] = {}
    for path in retired(root):
        folder, name = path.split("/")
        folders.setdefault(folder, []).append(f"`{name}`")
    return "\n".join(
        f"- **{folder}:** {', '.join(names)}" for folder, names in folders.items()
    )


def _script_path(path: str) -> bool:
    parts = path.split("/")
    return (
        len(parts) == 2
        and all(part.strip() and part not in {".", ".."} for part in parts)
        and "\\" not in path
        and parts[1].endswith(".py")
        and parts[1] != ".py"
    )


def check(root: Path = ROOT) -> list[str]:
    """Return all menu and script problems, including unlisted files."""
    try:
        menu = tomllib.loads((root / "menu.toml").read_text("utf-8"))
        entries = [
            (key, row)
            for key in ("tool", "moved", "removed")
            for row in _entries(menu, key)
        ]
    except (OSError, ValueError) as error:
        return [f"menu.toml: {error}"]

    problems = []
    rows = {}
    covered = {}
    history = set()
    for number, (kind, tool) in enumerate(entries, 1):
        path = tool.get("path")
        if not isinstance(path, str) or not path:
            problems.append(f"{kind} {number}: missing path")
            continue
        if path in rows:
            problems.append(f"duplicate path: {path}")
        rows[path] = tool
        keys = ("title", "summary", "opens")
        if kind != "tool":
            history.add(path)
            keys = ("destination", "reason")
            if kind == "moved":
                target = tool.get("destination")
                prefix = "fontlab-python-examples/Scripts/"
                if not (
                    isinstance(target, str)
                    and target.startswith(prefix)
                    and _script_path(target[len(prefix) :])
                ):
                    problems.append(f"{path}: invalid Examples destination")
        for key in keys:
            value = tool.get(key)
            if not isinstance(value, str) or (key != "opens" and not value.strip()):
                problems.append(f"{path}: missing or invalid {key}")
        covers = tool.get("covers")
        if not isinstance(covers, list) or not all(
            isinstance(p, str) and _script_path(p) for p in covers
        ):
            problems.append(f"{path}: invalid covers")
            continue
        for old in covers:
            if old in covered:
                problems.append(
                    f"duplicate covers entry {old}: {covered[old]} and {path}"
                )
            covered[old] = path

    for path in sorted(rows.keys() & covered.keys()):
        problems.append(f"duplicate covers entry {path}: also a menu path")

    scripts = root / "Scripts"
    files = {
        p.relative_to(scripts).as_posix(): p
        for p in scripts.rglob("*.py")
        if p.is_file()
    }
    for path in sorted(rows.keys() | files.keys()):
        if not _script_path(path):
            problems.append(f"wrong folder depth: {path}")
        if path in history:
            if path in files:
                problems.append(f"historical path still installed: {path}")
            continue
        if path not in rows:
            problems.append(f"file without row: {path}")
        if path not in files:
            problems.append(f"row without file: {path}")
            continue
        try:
            text = files[path].read_text(encoding="utf-8")
            tree = ast.parse(text, filename=path)
        except (OSError, SyntaxError, UnicodeError) as error:
            problems.append(f"{path}: {error}")
            continue
        if not (ast.get_docstring(tree) or "").strip():
            problems.append(f"{path}: missing docstring")
        header = (
            text.splitlines()[: tree.body[0].lineno - 1]
            if tree.body
            else text.splitlines()
        )
        if f"# this_file: Scripts/{path}" not in header:
            problems.append(f"{path}: missing or incorrect this_file header")
        if rows.get(path, {}).get("flm", True) is not False and not any(
            line.startswith(("# FLM:", "#FLM:")) and line.partition(":")[2].strip()
            for line in header
        ):
            problems.append(f"{path}: missing FLM header")
    return problems


if __name__ == "__main__":
    if sys.argv[1:] == ["retired"]:  # The list in src_docs/md/install.md.
        print(retired_list())
        raise SystemExit
    errors = check()
    for error in errors:
        print(error)
    raise SystemExit(bool(errors))
