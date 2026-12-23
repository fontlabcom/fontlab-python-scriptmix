# this_file: tests_docs/menu_fixture.py
"""Create a documented script and its menu entry in a temporary catalogue."""

import json
from pathlib import Path


def add_report(root: Path, name: str, body: str) -> Path:
    source = root / "Scripts/Reports" / name
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text(
        f"# this_file: Scripts/Reports/{name}\n# FLM: Reports · {source.stem}\n{body}"
    )
    with (root / "menu.toml").open("a") as menu:
        menu.write(
            f'[[tool]]\npath = {json.dumps("Reports/" + name)}\n'
            f'title = {json.dumps(source.stem)}\nsummary = "Read a font."\n'
            'opens = ""\ncovers = []\n'
        )
    return source
