# this_file: tests/test_issue122_C5.py
"""Backup names and legacy discovery; installed-App import checks."""

import ast
import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest
from conftest import app_names_used, check_real_app_names
from test_issue122_S8 import load as load_layer
from test_issue122_S8 import world  # noqa: F401 - App tab fixture for usefixtures

ROOT = Path(__file__).parents[1]
TOOLS = [
    "Masters/Layer Manager",
    "Contours/Round Coordinates",
    "Masters/Display Next Layer",
    "Masters/Display Previous Layer",
]


def load(title: str) -> ModuleType:
    if title in {"Duplicate Current Layer", "Restore Backup Layer", "Layer Cleanup"}:
        return load_layer(title)
    relative = (
        title
        if "/" in title
        else next(name for name in TOOLS if name.endswith("/" + title))
    )
    spec = importlib.util.spec_from_file_location(
        "c5_" + title.replace(" ", "_"), ROOT / "Scripts" / f"{relative}.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "base,suffix",
    [
        ("Regular", "@ old"),
        ("Regular", "# old"),
        ("|temp|Regular", " backup"),
        ("Regular", "draft |temp| note"),
        ("Regular", ""),
    ],
)
@pytest.mark.usefixtures("world")
def test_new_backup_name_when_reserved_or_empty_then_refused(
    base: str, suffix: str
) -> None:
    module = load("Duplicate Current Layer")
    with pytest.raises(ValueError):
        module.backup_name(base, [], suffix, [base])


@pytest.mark.usefixtures("world")
def test_backup_name_when_plain_suffix_taken_then_case_insensitive_numbering() -> None:
    module = load("Duplicate Current Layer")
    assert (
        module.backup_name(
            "Light",
            ["LIGHT backup before", "Light backup before (2)"],
            "before",
            ["Light"],
        )
        == "Light backup before (3)"
    )


@pytest.mark.parametrize(
    "name,expected",
    [
        ("Light backup", "Light"),
        ("Light Text backup", "Light Text"),
        ("Light", None),
        ("Light#alt", None),
        ("|temp|Light backup", None),
        ("Light Other@ old", None),
    ],
)
@pytest.mark.usefixtures("world")
def test_legacy_backup_discovery_when_space_prefix_then_longest_master(
    name: str, expected: str | None
) -> None:
    module = load("Restore Backup Layer")
    assert module.backup_master(name, ["Light", "Light Text"]) == expected


def test_all_used_app_names_when_imported_from_installed_distribution_then_exist() -> (
    None
):
    check_real_app_names(
        app_names_used([ROOT / "Scripts" / f"{name}.py" for name in TOOLS])
    )


@pytest.mark.parametrize("suffix", ["Italic", "Italic draft"])
@pytest.mark.usefixtures("world")
def test_new_backup_when_master_names_overlap_then_resolves_to_own_master(
    suffix: str,
) -> None:
    duplicate = load("Duplicate Current Layer")
    restore = load("Restore Backup Layer")
    masters = ["Light", "Light Italic"]
    name = duplicate.backup_name("Light", [], suffix, masters)
    assert name == f"Light backup {suffix}"
    assert name not in masters and restore.backup_master(name, masters) == "Light"


@pytest.mark.parametrize(
    "masters,message",
    [
        (["Light", "Light backup Italic"], "master name"),
        (["Light", "Light backup"], "read as master"),
    ],
)
@pytest.mark.usefixtures("world")
def test_new_backup_when_candidate_is_master_or_wrong_prefix_then_refused(
    masters: list[str], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        load("Duplicate Current Layer").backup_name("Light", [], "Italic", masters)


@pytest.mark.parametrize("title", ["Display Next Layer", "Display Previous Layer"])
def test_navigation_when_new_and_legacy_backups_then_all_in_own_cycle(
    title: str,
) -> None:
    module = load(title)
    names = [
        "Light",
        "Light backup Italic",
        "Light old",
        "Light@ old",
        "Light Italic",
        "Light Italic backup draft",
    ]
    cycle = module.layer_cycle(
        [(name, True) for name in names], "Light", ["Light", "Light Italic"]
    )
    assert cycle == names[:4]
    assert module.pick_layer(cycle, "Light", module.STEP) == cycle[module.STEP]


@pytest.mark.parametrize("name", ["Light backup Italic", "Light old", "Light@ old"])
@pytest.mark.usefixtures("world")
def test_cleanup_when_new_or_legacy_backup_then_classified_as_backup(name: str) -> None:
    layer = SimpleNamespace(
        name=name, isMaskLayer=False, isService=False, isImgLayer=False
    )
    assert load("Layer Cleanup").kind(layer, ["Light", "Light Italic"]) == "backup"


@pytest.mark.usefixtures("world")
def test_backup_rule_when_used_by_companions_then_calls_installed_app() -> None:
    for title in [
        "Duplicate Current Layer",
        "Restore Backup Layer",
        "Display Next Layer",
        "Display Previous Layer",
        "Layer Cleanup",
    ]:
        module = load(title)
        tree = ast.parse(Path(module.__file__).read_text())
        assert not any(
            isinstance(node, ast.FunctionDef) and node.name == "_backup_master"
            for node in ast.walk(tree)
        )
        assert module.backup_master("light text old", ["Light", "Light Text"]) is None
        assert module.backup_master("LIGHT", ["Light"]) is None


@pytest.mark.parametrize(
    "title",
    [
        "Duplicate Current Layer",
        "Restore Backup Layer",
        "Display Next Layer",
        "Display Previous Layer",
        "Layer Cleanup",
    ],
)
@pytest.mark.parametrize(
    "name,expected",
    [
        ("bold backup x", None),
        ("regular sketch", None),
        ("bold@x", None),
        ("Bold |TEMP| x", "Bold"),
        ("Bold |temp| x", None),
        ("BOLD backup x", "BOLD"),
        ("BOLD@x", "BOLD"),
        ("bold", None),
        ("Bold Italic old", "Bold Italic"),
    ],
)
@pytest.mark.usefixtures("world")
def test_backup_prefix_when_case_varies_then_retains_exact_master_spelling(
    title: str, name: str, expected: str | None
) -> None:
    assert (
        load(title).backup_master(name, ["Bold", "BOLD", "Bold Italic", "Regular"])
        == expected
    ), "Resolve exact-case prefixes; exclude master names casefolded"


@pytest.mark.usefixtures("world")
def test_backup_name_when_masters_differ_only_by_case_then_stays_with_its_base() -> (
    None
):
    module = load("Duplicate Current Layer")
    masters = ["Bold", "BOLD"]
    for base in masters:
        name = module.backup_name(base, [], "trial", masters)
        assert module.backup_master(name, masters) == base, (
            "Case-twin masters must not cross-route"
        )
