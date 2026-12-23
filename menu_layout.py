# this_file: menu_layout.py
"""Check the FontLab Scripts menu without importing or executing its tools."""

import ast
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_menu(root: Path = ROOT) -> list[dict]:
    """Read the tools in menu order, with paths relative to Scripts/."""
    with (root / "menu.toml").open("rb") as stream:
        tools = tomllib.load(stream).get("tool", [])
    if not isinstance(tools, list) or not all(isinstance(t, dict) for t in tools):
        raise ValueError("Expected [[tool]] entries")
    return tools


def check(root: Path = ROOT) -> list[str]:
    """Return all menu and script problems, including unlisted files."""
    try:
        tools = load_menu(root)
    except (OSError, ValueError) as error:
        return [f"menu.toml: {error}"]

    problems = []
    rows = {}
    covered = {}
    for number, tool in enumerate(tools, 1):
        path = tool.get("path")
        if not isinstance(path, str) or not path:
            problems.append(f"tool {number}: missing path")
            continue
        if path in rows:
            problems.append(f"duplicate path: {path}")
        rows[path] = tool
        for key in ("title", "summary", "opens"):
            value = tool.get(key)
            if not isinstance(value, str) or (key != "opens" and not value.strip()):
                problems.append(f"{path}: missing or invalid {key}")
        covers = tool.get("covers")
        if not isinstance(covers, list) or not all(
            isinstance(p, str) and p for p in covers
        ):
            problems.append(f"{path}: invalid covers")
            continue
        for old in covers:
            if old in covered:
                problems.append(
                    f"duplicate covers entry {old}: {covered[old]} and {path}"
                )
            covered[old] = path

    scripts = root / "Scripts"
    files = {
        p.relative_to(scripts).as_posix(): p
        for p in scripts.rglob("*.py")
        if p.is_file()
    }
    for path in sorted(rows.keys() | files.keys()):
        parts = path.split("/")
        if len(parts) != 2 or any(p in {"", ".", ".."} for p in parts) or "\\" in path:
            problems.append(f"wrong folder depth: {path}")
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
    errors = check()
    for error in errors:
        print(error)
    raise SystemExit(bool(errors))
