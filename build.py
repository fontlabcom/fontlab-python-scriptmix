#!/usr/bin/env -S uv run -s
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# this_file: build.py
"""Build the documentation site into docs/ in its locked environment.

Arguments go to src_docs.build. --offline also keeps uv off the network.

Usage: ./build.py [--offline]
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".docs-venv"


def run(*command: str) -> None:
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> None:
    if "--offline" in sys.argv[1:]:
        os.environ["UV_OFFLINE"] = "true"
    python = str(VENV / "bin" / "python")
    run("uv", "venv", "--allow-existing", "--python", "3.13", str(VENV))
    requirements = ["--require-hashes", "-r", "src_docs/requirements.txt"]
    run("uv", "pip", "install", "--python", python, *requirements)
    if not os.environ.get("SOURCE_DATE_EPOCH"):
        os.environ["SOURCE_DATE_EPOCH"] = subprocess.check_output(
            ["git", "show", "-s", "--format=%ct", "HEAD"], cwd=ROOT, text=True
        ).strip()
    os.environ["PATH"] = f"{VENV / 'bin'}{os.pathsep}{os.environ['PATH']}"
    run(python, "-m", "src_docs.build", *sys.argv[1:])
    (ROOT / "docs" / ".nojekyll").touch()


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"error: {error}")
