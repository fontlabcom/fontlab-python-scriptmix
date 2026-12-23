# this_file: tests/test_wp08_retirement_evidence.py
"""Keep licences and links to the behaviour tests for proposed retirements."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "path",
    [
        "Scripts/Reports/Event Log.py",
        "Scripts/Utilities/Find Font Files.py",
    ],
)
def test_retirement_when_documented_then_source_and_oracles_are_preserved(path):
    assert "SPDX-License-Identifier: Apache-2.0" in (ROOT / path).read_text()
    document = (ROOT / "src_docs/md/retirement-decisions.md").read_text()
    assert path in document
    assert "tests/test_event_log.py" in document
    assert "tests/test_issue208_app_reach_tools.py" in document
