# this_file: tests/test_issue122_G11.py
# SPDX-License-Identifier: Apache-2.0
"""Anchor Transfer, Anchor Studio and Mark Attachment on the original G11 inputs."""

import math
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any

import pytest
from test_issue122_S5 import Pin, anchor_world, studio_host  # noqa: F401


def catalogue(monkeypatch, rows):
    from fontlabapp.studios.anchor_transfer import transfer

    monkeypatch.setattr(transfer, "catalog_rows", lambda: rows)


def test_original_credits_are_retained():
    notice = (Path(__file__).parents[1] / "NOTICE").read_text()
    assert "Simon Cozens" in notice and "MIT" in notice
    for name in (
        "Add Anchors From File",
        "Copy Myanmar Anchors",
        "Derive Anchors From Components",
        "Optical Center",
        "Remove Extraneous Mark Anchors",
        "Auto Cursive Attachment Add Anchors",
        "Auto Cursive Attachment Get Sample",
    ):
        assert "Anchors/" + name in notice


def test_csv_exact_values_and_blank_cells(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    read = transfer.parse_table
    assert read("name,top_x,top_y,bottom_x,bottom_y\na,12,600,,\n") == {
        "a": {"top": (12, 600)}
    }
    assert read("glyph,top_x,top_y\na,-2.5,600.25\n") == {"a": {"top": (-2, 600)}}


@pytest.mark.parametrize(
    "text",
    [
        "name,top_x\na,2\n",
        "name,top_x,top_y\na,nan,2\n",
        "name,top_x,top_y\na,2,\n",
        "name,top_x,top_y\na,1,2\na,2,3\n",
        "name,top_x,top_y\na\u00a0,1,2\n",
        "x,y\n1,2\n",
    ],
)
def test_csv_refuses_malformed_input(world: Any, text: str) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    with pytest.raises(ValueError):
        transfer.parse_table(text)


def test_mark_removals_are_conditional_and_all_master_one_step(world: Any) -> None:
    world.glyph(
        "acute",
        anchors={
            "Light": [("_top", 20, 0), ("bottom", 20, -10), ("top", 20, 100)],
            "Bold": [("_bottom", 30, 100), ("top", 30, 200)],
        },
    )
    panel = world.panel("CleanupTab")
    assert panel.run(
        "remove extraneous anchors",
        panel.studio.extraneous_planner(),
        masters=world.masters,
    )
    assert set(world.points("acute")) == {"_top", "top"}
    assert set(world.points("acute", "Bold")) == {"_bottom"}
    assert len(world.notifications()) == 1
    assert world.notifications()[0][2] == ["acute/Light", "acute/Bold", "acute"]


@pytest.mark.parametrize("bad", ["auto", "pending", "partial"])
def test_writer_refusals_and_partial_failure(
    world: Any, bad: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    world.glyph(
        "mark",
        anchors={"Light": [("_top", 1, 2), ("bottom", 4, 5)]},
        auto=("Bold",) if bad == "auto" else (),
    )
    panel = world.panel("CleanupTab")
    if bad == "pending":
        world.pending = [123]
    if bad == "partial":

        def fail(pin: Any) -> None:
            raise RuntimeError("injected anchor removal failure")

        monkeypatch.setattr(world.layer("mark"), "removeAnchor", fail)
    success = panel.run(
        "remove extraneous anchors",
        panel.studio.extraneous_planner(),
        masters=world.masters,
    )
    if bad == "pending":
        assert success and world.pending == [123] and world.notifications()
        assert "modification dates" in world.shell.status.text()
    else:
        assert not success and len(world.notifications()) == (
            1 if bad == "partial" else 0
        )
        if bad == "partial":
            assert "Undo" in world.shell.status.text()


def test_myanmar_routing_uses_unicode_not_names(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    route = transfer.route_names
    rows = [
        ("round", "U+101D", ""),
        ("angular", "U+1000", ""),
        ("target", "U+1001", ""),
        ("other", "U+1003", ""),
    ]
    assert route(rows) == {"target": "round", "other": "angular"}
    with pytest.raises(ValueError, match="source"):
        route(rows[1:])


def test_component_affine_inverse(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    project = transfer.attachment_in_base
    assert project((10, 20), (2, 0, 0, 3, 5, 7), (1, 0, 0, 1, 8, 12)) == (17, 55)
    assert project((10, 20), (1, 0, 0, 1, 100, 200), (2, 0, 0, 2, 10, 20)) == (50, 100)
    with pytest.raises(ValueError):
        project((1, 2), (1, 0, 0, 1, 0, 0), (0, 0, 0, 0, 0, 0))


def test_optical_median_uses_absolute_origin(world: Any) -> None:
    from fontlabapp.studios.anchor_studio import model

    calc = model.optical_position
    assert calc([(100, 1), (110, 3), (120, 1)], 100, 140) == pytest.approx(
        116.6666666667
    )
    with pytest.raises(ValueError):
        calc([], 0, 10)


def test_cursive_strip_edges_and_tangents(world: Any) -> None:
    from fontlabapp.studios.mark_attachment import cursive as tool

    rings = [[(0, 0), (100, 0), (100, 40), (0, 40), (0, 0)]]
    assert tool.vertical_spans(rings, 50) == [(0, 40, 0, 0)]
    assert tool.vertical_spans(rings, 110) == []
    profile = tool.measure_sample(rings, [(50, 10)])
    assert profile == {"below": 10, "above": 30, "lower_angle": 0, "upper_angle": 0}
    with pytest.raises(ValueError):
        tool.measure_sample(rings, [(50, 100)])


def test_cursive_exact_zero_score_and_form_routing(world: Any) -> None:
    from fontlabapp.studios.mark_attachment import cursive as tool

    rings = [[(0, 0), (100, 0), (100, 40), (0, 40), (0, 0)]]
    profile = {"below": 10, "above": 30, "lower_angle": 0, "upper_angle": 0}
    assert tool.choose_attachment(rings, profile, [10, 20]) == (10, 10)
    assert tool.needed_connections("beh.medi") == ["exit", "entry"]
    assert tool.needed_connections("beh.isol") == []


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"below": -1, "above": 3, "lower_angle": 0, "upper_angle": 0},
        {"below": 0, "above": 0, "lower_angle": 0, "upper_angle": 0},
        {"below": 1, "above": 2, "lower_angle": math.nan, "upper_angle": 0},
    ],
)
def test_cursive_bad_profile(world: Any, data: dict) -> None:
    from fontlabapp.studios.mark_attachment import cursive

    with pytest.raises(ValueError):
        cursive.validate_profile(data)


def test_csv_panel_reads_replaced_file_before_apply(world: Any, tmp_path: Path) -> None:
    world.glyph("a")
    path = tmp_path / "anchors.csv"
    path.write_text("name,top_x,top_y\na,12,600\n")
    panel = world.panel("CsvPanel")
    panel.csv_path.setText(str(path))
    panel.tool.reload()
    assert panel.apply_button.isEnabled()
    path.write_text("name,top_x,top_y\na,14,610\n")
    assert not panel.apply() and not world.notifications()
    panel.tool.reload()
    assert panel.apply()
    assert world.points("a") == {"top": (14, 610)}
    assert world.points("a", "Bold") == {}
    assert world.notifications()[0][2] == ["a/Light", "a"]


def test_csv_unknown_glyph_disables_import(world: Any, tmp_path: Path) -> None:
    world.glyph("a")
    path = tmp_path / "anchors.csv"
    path.write_text("name,top_x,top_y\nmissing,12,600\n")
    panel = world.panel("CsvPanel")
    panel.csv_path.setText(str(path))
    panel.tool.reload()
    assert not panel.apply_button.isEnabled()
    assert "Missing glyphs" in panel.subtitle.text()
    assert not world.notifications()


def test_myanmar_copies_by_named_master_in_one_step(
    world: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    world.glyph(
        "round", anchors={"Light": [("top", 12, 600)], "Bold": [("top", 20, 700)]}
    )
    world.glyph(
        "angular", anchors={"Light": [("top", 30, 500)], "Bold": [("top", 40, 550)]}
    )
    world.glyph("recipient")
    catalogue(
        monkeypatch,
        [
            ("round", "U+101D", ""),
            ("angular", "U+1000", ""),
            ("recipient", "U+1001", ""),
        ],
    )
    panel = world.panel("FromGlyphPanel")
    panel.myanmar.setChecked(True)
    panel.apply()
    assert world.points("recipient") == {"top": (12, 600)}
    assert world.points("recipient", "Bold") == {"top": (20, 700)}
    assert world.notifications()[0][2] == [
        "recipient/Light",
        "recipient/Bold",
        "recipient",
    ]


def matrix(values: tuple = (1, 0, 0, 1, 0, 0)) -> Any:
    return NS(
        isAffine=lambda: True,
        **{
            name: lambda v=value: v
            for name, value in zip(("m11", "m12", "m21", "m22", "dx", "dy"), values)
        },
    )


def composite_fixture(world: Any) -> None:
    world.glyph("base")
    world.glyph(
        "mark", anchors={"Light": [("_top", 10, 20)], "Bold": [("_top", 15, 25)]}
    )
    world.glyph("composite")
    for master in world.masters:
        world.layer("composite", master).shapes = [
            NS(
                isComponent=True,
                shapeData=NS(componentGlyph="base", componentLayer=""),
                transform=matrix(),
            ),
            NS(
                isComponent=True,
                shapeData=NS(componentGlyph="mark", componentLayer=""),
                transform=matrix((1, 0, 0, 1, 100, 200)),
            ),
        ]


def test_component_evidence_writes_only_base_layers(
    world: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    composite_fixture(world)
    catalogue(monkeypatch, [(name, "", "") for name in world.glyphs])
    panel = world.panel("ComponentsPanel")
    panel.apply()
    assert world.points("base") == {"top": (110, 220)}
    assert world.points("base", "Bold") == {"top": (115, 225)}
    assert world.notifications()[0][2] == ["base/Light", "base/Bold", "base"]
    assert world.points("composite") == {}


def test_component_conflicts_refuse_before_history(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    composite_fixture(world)
    world.glyph("other")
    shapes = list(world.layer("composite").shapes)
    world.layer("other").shapes = [
        shapes[0],
        NS(
            isComponent=True,
            shapeData=NS(componentGlyph="mark", componentLayer=""),
            transform=matrix((1, 0, 0, 1, 200, 300)),
        ),
    ]
    notes = {}
    result = transfer.derived_points(
        world.package, list(world.glyphs), world.masters, notes
    )
    assert result["base", "Light"] == {}
    assert result["base", "Bold"] == {"top": (115, 225)}
    assert any(
        "conflicting evidence" in row.new and row.edit is None and not row.problem
        for row in notes["base", "Light"]
    )

    assert not world.notifications()


def test_cursive_profile_file_roundtrip_and_no_overwrite(
    world: Any, tmp_path: Path
) -> None:
    from fontlabapp.studios.mark_attachment import cursive as tool

    path = tmp_path / "profile.json"
    profile = {"below": 10, "above": 30, "lower_angle": 0, "upper_angle": 0}
    document = {
        "format": "fontlab-cursive-sample-1",
        "master": "Light",
        "profile": profile,
    }
    tool.save_document(str(path), document)
    assert tool.read_sample(str(path), "Light") == profile
    with pytest.raises(ValueError, match="Choose a new file name"):
        tool.save_document(str(path), document)
    with pytest.raises(ValueError, match="master"):
        tool.read_sample(str(path), "Bold")


def test_sample_captures_existing_pins_and_rejects_missing(
    world: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fontlabapp.studios.mark_attachment import cursive as tool

    rings = [[(0, 0), (100, 0), (100, 40), (0, 40), (0, 0)]]
    monkeypatch.setitem(
        tool.sample_document.__globals__, "outline_rings", lambda layer: rings
    )
    world.glyph("sample", anchors={"Light": [("entry", 50, 10)]})
    assert (
        tool.sample_document(world.layer("sample"), "Light")["profile"]["below"] == 10
    )
    with pytest.raises(ValueError, match="entry or exit"):
        tool.sample_document(world.layer("sample", "Bold"), "Bold")


def test_cursive_winding_holes_and_overlaps(world: Any) -> None:
    from fontlabapp.studios.mark_attachment import cursive as tool

    outer = [(0, 0), (100, 0), (100, 100), (0, 100), (0, 0)]
    counter = [(20, 20), (20, 80), (80, 80), (80, 20), (20, 20)]
    assert [
        (low, high) for low, high, _, _ in tool.vertical_spans([outer, counter], 50)
    ] == [(0, 20), (80, 100)]
    assert [
        (low, high) for low, high, _, _ in tool.vertical_spans([outer, outer], 50)
    ] == [(0, 100)]


def test_optical_scanline_weights_from_real_rings(world: Any) -> None:
    from fontlabapp.studios.anchor_studio import model as tool

    outer = [(100, 0), (140, 0), (140, 40), (100, 40), (100, 0)]
    counter = [(110, 10), (110, 30), (130, 30), (130, 10), (110, 10)]
    assert tool.column_weight([outer, counter], 120, math.inf) == 20
    assert tool.column_weight([outer, counter], 105, math.inf) == 40
    assert tool.column_weight([outer, outer], 120, math.inf) == 40
    assert tool.estimate_rings([outer], math.inf) == 120


def test_csv_new_anchor_appearance_and_origin_refusal(
    world: Any, tmp_path: Path
) -> None:
    world.glyph("a", anchors={"Light": [("bottom", 10, 20)]})
    path = tmp_path / "anchors.csv"
    path.write_text("name,top_x,top_y\na,12,600\n")
    panel = world.panel("CsvPanel")
    panel.csv_path.setText(str(path))
    panel.tool.reload()
    panel.apply()
    top = next(pin for pin in world.layer("a").anchors if pin.name == "top")
    assert top.appearance == 5
    path.write_text("name,bottom_x,bottom_y\na,0,0\n")
    panel.tool.reload()
    assert not panel.apply_button.isEnabled()
    assert "0, 0" in panel.count.text() and not panel.apply()
    assert len(world.notifications()) == 1


def test_component_keeps_existing_anchor(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    composite_fixture(world)
    world.layer("base").anchors = [Pin(world, "top", 1, 2)]
    result = transfer.derived_points(world.package, list(world.glyphs), world.masters)
    assert result["base", "Light"] == {}
    assert result["base", "Bold"] == {"top": (115, 225)}


def test_cursive_empty_candidate_search_refuses(world: Any) -> None:
    from fontlabapp.studios.mark_attachment import cursive

    profile = {"below": 10, "above": 30, "lower_angle": 0, "upper_angle": 0}
    with pytest.raises(ValueError, match="No suitable"):
        cursive.choose_attachment([], profile, [1, 2])


def test_myanmar_ambiguous_encoding_refuses(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    with pytest.raises(ValueError, match="Several glyphs"):
        transfer.route_names([("a", "U+101D", ""), ("b", "U+101D", "")])


def test_csv_duplicate_target_names_refuse_before_history(
    world: Any, tmp_path: Path
) -> None:
    world.glyph("a", anchors={"Light": [("top", 1, 2), ("top", 3, 4)]})
    path = tmp_path / "anchors.csv"
    path.write_text("name,top_x,top_y\na,12,600\n")
    panel = world.panel("CsvPanel")
    panel.csv_path.setText(str(path))
    panel.tool.reload()
    assert not panel.apply_button.isEnabled()
    assert "several anchors" in panel.count.text() and not panel.apply()
    assert not world.notifications()


def test_stacked_marks_derive_first_attachment(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    composite_fixture(world)
    world.glyph("upper", anchors={"Light": [("_top", 0, 0)], "Bold": [("_top", 0, 0)]})
    for master in world.masters:
        world.layer("composite", master).shapes.append(
            NS(
                isComponent=True,
                shapeData=NS(componentGlyph="upper", componentLayer=""),
                transform=matrix((1, 0, 0, 1, 100, 400)),
            )
        )
    result = transfer.derived_points(world.package, list(world.glyphs), world.masters)
    assert result["base", "Light"] == {"top": (110, 220)}, (
        "Stack must keep the first mark next to the base"
    )


def test_fractional_csv_rounds_before_strong_rounding_write(
    world: Any, tmp_path: Path
) -> None:
    world.glyph("a", anchors={"Light": [("top", 10, 500)]})
    world.strong_rounding = True
    path = tmp_path / "fractional.csv"
    path.write_text("name,top_x,top_y\na,-2.5,600.5\n")
    panel = world.panel("CsvPanel")
    panel.csv_path.setText(str(path))
    panel.tool.reload()
    panel.apply()
    assert world.points("a") == {"top": (-2, 601)}, (
        "CSV must plan half-up integer coordinates"
    )


@pytest.mark.parametrize("fault", ["missing", "auto", "ambiguous", "nonmaster"])
def test_doubtful_component_evidence_is_a_note_not_a_font_refusal(
    world: Any, fault: str
) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    composite_fixture(world)
    world.glyph("broken")
    base, mark = world.layer("composite").shapes
    if fault == "missing":
        mark = NS(
            isComponent=True,
            shapeData=NS(componentGlyph="absent", componentLayer=""),
            transform=matrix(),
        )
    elif fault == "auto":
        world.glyph("automatic", anchors={"Light": [("_top", 0, 0)]}, auto=("Light",))
        mark = NS(
            isComponent=True,
            shapeData=NS(componentGlyph="automatic", componentLayer=""),
            transform=matrix(),
        )
    elif fault == "ambiguous":
        world.glyph(
            "ambiguous", anchors={"Light": [("_top", 0, 0), ("_bottom", 0, 10)]}
        )
        mark = NS(
            isComponent=True,
            shapeData=NS(componentGlyph="ambiguous", componentLayer=""),
            transform=matrix(),
        )
    else:
        world.glyphs["base"].by_master["Light@copy"] = world.layer("base")
        base = NS(
            isComponent=True,
            shapeData=NS(componentGlyph="base", componentLayer="Light@copy"),
            transform=matrix(),
        )
    world.layer("broken").shapes = [base, mark]
    notes = {}
    result = transfer.derived_points(
        world.package, list(world.glyphs), world.masters, notes
    )
    assert result["base", "Light"] == {"top": (110, 220)}, (
        "Clean evidence must survive a doubtful composite"
    )
    assert notes["broken", "Light"]
    assert all(row.edit is None and not row.problem for row in notes["broken", "Light"])


def test_one_conflicting_base_does_not_remove_another_clean_base(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    composite_fixture(world)
    world.glyph("secondbase")
    world.glyph("clean")
    base, mark = world.layer("composite").shapes
    world.layer("clean").shapes = [
        NS(
            isComponent=True,
            shapeData=NS(componentGlyph="secondbase", componentLayer=""),
            transform=matrix(),
        ),
        mark,
    ]
    world.glyph("conflict")
    world.layer("conflict").shapes = [
        base,
        NS(
            isComponent=True,
            shapeData=NS(componentGlyph="mark", componentLayer=""),
            transform=matrix((1, 0, 0, 1, 200, 300)),
        ),
    ]
    notes = {}
    result = transfer.derived_points(
        world.package, list(world.glyphs), world.masters, notes
    )
    assert result["base", "Light"] == {}
    assert result["secondbase", "Light"] == {"top": (110, 220)}
    assert "conflicting evidence" in notes["base", "Light"][0].new


def test_derive_budgets_are_per_layer(
    world: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fontlabapp.studios.anchor_transfer import transfer as tool

    composite_fixture(world)
    for i in range(20):
        world.glyph(f"copy{i}")
        world.layer(f"copy{i}").shapes = list(world.layer("composite").shapes)
    clock = iter(i * 0.1 for i in range(1000))
    monkeypatch.setitem(
        tool.derived_points.__globals__, "monotonic", lambda: next(clock)
    )
    notes = {}
    result = tool.derived_points(
        world.package, list(world.glyphs), world.masters, notes
    )
    assert result["base", "Light"] == {"top": (110, 220)}
    assert not notes, "Cumulative font work must not exhaust a single shared deadline"


@pytest.mark.parametrize("converted", [False, True])
def test_csv_conversion_report_matches_bytes(
    world: Any, tmp_path: Path, converted: bool
) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    path = tmp_path / "table.csv"
    text = "name, top_x , top_y \na,1.5,600.5\n"
    path.write_bytes(
        (b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode())
        if converted
        else text.encode()
    )
    records, report = transfer.load_table(str(path))
    assert records == {"a": {"top": (2, 601)}}
    assert ("BOM removed" in report) == converted
    assert ("CR/CRLF" in report) == converted
    assert "round half up" in report


def test_unknown_csv_column_has_clear_message(world: Any) -> None:
    from fontlabapp.studios.anchor_transfer import transfer

    with pytest.raises(ValueError, match="Unknown CSV columns: top_X"):
        transfer.parse_table("name,top_x,top_y,top_X\na,1,2,3\n")


@pytest.mark.parametrize("converted", [False, True])
def test_sample_conversion_report_matches_bytes(
    world: Any, tmp_path: Path, converted: bool
) -> None:
    import json

    from fontlabapp.studios.mark_attachment import cursive

    data = {
        "format": "fontlab-cursive-sample-1",
        "master": "Light",
        "profile": {"below": 10, "above": 30, "lower_angle": 0, "upper_angle": 0},
    }
    text = json.dumps(data, indent=2) + "\n"
    path = tmp_path / "sample.json"
    path.write_bytes(
        (b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode())
        if converted
        else text.encode()
    )
    notes = []
    cursive.read_sample(str(path), "Light", notes)
    assert ("BOM removed" in notes) == converted
    assert ("CR/CRLF read as LF" in notes) == converted


def test_empty_cursive_path_requests_sample(world: Any) -> None:
    from fontlabapp.studios.mark_attachment import cursive

    with pytest.raises(ValueError, match=r"^Choose a sample file\.$"):
        cursive.read_sample("", "Light")


def test_cursive_sloped_tangents(world: Any) -> None:
    rings = [[(0, 0), (100, 100), (100, 140), (0, 40), (0, 0)]]
    from fontlabapp.studios.mark_attachment import cursive as tool

    low, high, bottom, top = tool.vertical_spans(rings, 50)[0]
    assert (low, high) == (50, 90)
    assert bottom == pytest.approx(math.pi / 4)
    assert top == pytest.approx(math.pi / 4)
    sample = tool.measure_sample(rings, [(50, 60)])
    assert sample["below"] == 10 and sample["above"] == 30
    assert sample["lower_angle"] == pytest.approx(math.pi / 4)


def test_conflict_note_does_not_disable_clean_base_writer(
    world: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    composite_fixture(world)
    world.glyph("secondbase")
    world.glyph("clean")
    base, mark = world.layer("composite").shapes
    world.layer("clean").shapes = [
        NS(
            isComponent=True,
            shapeData=NS(componentGlyph="secondbase", componentLayer=""),
            transform=matrix(),
        ),
        mark,
    ]
    world.glyph("conflict")
    world.layer("conflict").shapes = [
        base,
        NS(
            isComponent=True,
            shapeData=NS(componentGlyph="mark", componentLayer=""),
            transform=matrix((1, 0, 0, 1, 200, 300)),
        ),
    ]
    catalogue(monkeypatch, [(name, "", "") for name in world.glyphs])
    panel = world.panel("ComponentsPanel")
    assert panel.apply_button.isEnabled(), (
        "A nonblocking note must not disable clean base edits"
    )
    panel.apply()
    assert world.points("base") == {}
    assert world.points("secondbase") == {"top": (110, 220)}
    assert len(world.notifications()) == 1


def test_myanmar_bad_source_layer_is_a_note_and_other_master_runs(
    world: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    world.glyph("round", anchors={"Bold": [("top", 20, 600)]}, auto=("Light",))
    world.glyph("angular")
    world.glyph("recipient")
    catalogue(
        monkeypatch,
        [
            ("round", "U+101D", ""),
            ("angular", "U+1000", ""),
            ("recipient", "U+1001", ""),
        ],
    )
    panel = world.panel("FromGlyphPanel")
    panel.myanmar.setChecked(True)
    assert panel.apply_button.isEnabled()
    panel.apply()
    assert world.points("recipient") == {}
    assert world.points("recipient", "Bold") == {"top": (20, 600)}
    assert world.notifications()[0][2] == ["recipient/Bold", "recipient"]


def test_optical_timeout_skips_only_slow_layer_and_keeps_y(world):
    world.glyph("slow", anchors={"Light": [("top", 10, 500)]})
    world.glyph("clean", anchors={"Light": [("top", 20, 500)]})
    world.glyph("empty")
    tab = world.panel("AlignTab")

    def rings(layer, deadline):
        if layer.glyph == "slow":
            raise TimeoutError("layer time budget exceeded")
        return [[(100, 0), (140, 0), (140, 40), (100, 40)]]

    tab.studio._rings = rings
    plan = tab.studio.optical_planner()
    rows = tab.preview(plan, action="align top optically")
    assert "skipped" in rows[0].changes[0].new and not rows[0].blocked
    assert rows[-1].changes[0].new == "120" and not rows[-1].edits
    assert tab.run("align top optically", plan)
    assert world.points("slow")["top"] == (10, 500)
    assert world.points("clean")["top"] == (120, 500)
    assert world.notifications()[0][2] == ["clean/Light", "clean"]


def test_optical_flattens_placed_components_once(world, monkeypatch):
    from fontlabapp.studios.anchor_studio.model import estimate_rings
    from fontlabapp.studios.anchor_studio.session import layer_rings
    from PythonQt import QtGui

    calls = []
    path = QtGui.QPainterPath()
    path.addRect(0, 0, 40, 40)

    def placed(outline):
        calls.append(outline)
        return QtGui.QTransform.fromTranslate(100, 0).map(outline)

    component = NS(
        getContours=lambda: [NS(path=lambda: path)], transform=NS(map=placed)
    )
    assert estimate_rings(layer_rings(NS(shapes=[component])), math.inf) == 120
    assert len(calls) == 1


def test_cursive_adds_only_missing_connection_in_one_notification(
    world,
    monkeypatch,
    tmp_path,
    studio_host,  # noqa: F811
):
    from fontlabapp.anchors.inspect import model as inspect
    from fontlabapp.studios import mark_attachment
    from fontlabapp.studios.mark_attachment import cursive

    world.glyph("beh.medi", anchors={"Light": [("entry", 90, 10)]})
    monkeypatch.setattr(inspect, "font_glyph_names", lambda: list(world.glyphs))
    shell = mark_attachment.show(
        package=lambda: world.package, font=dict, preview=lambda *_: None
    )
    studio_host.qt.owned.append(shell)
    panel = next(
        v.__self__
        for v in shell.kerning_tool.views
        if isinstance(v.__self__, cursive.CursivePanel)
    )
    assert "Choose a sample file" in panel.count.text()
    rings = [[(0, 0), (100, 0), (100, 40), (0, 40), (0, 0)]]
    monkeypatch.setattr(cursive, "outline_rings", lambda layer: rings)
    path = tmp_path / "sample.json"
    document = cursive.sample_document(world.layer("beh.medi"), "Light")
    assert document["profile"]["below"] == 10
    with pytest.raises(ValueError, match="entry or exit"):
        cursive.sample_document(world.layer("beh.medi", "Bold"), "Bold")
    cursive.save_document(str(path), document)
    monkeypatch.setattr(panel, "open_path", lambda: str(path))
    panel.choose_profile()
    assert panel.apply(), shell.status.text()
    assert world.points("beh.medi") == {"entry": (90, 10), "exit": (1, 10)}
    assert world.notifications()[0][2] == ["beh.medi/Light", "beh.medi"]
    assert not world.points("beh.medi", "Bold")


def test_component_scan_timeout_disables_action(world, monkeypatch):
    from fontlabapp.studios.anchor_transfer import transfer

    composite_fixture(world)
    panel = world.panel("ComponentsPanel")
    assert panel.apply_button.isEnabled()

    def fail():
        raise TimeoutError("injected scan deadline")

    monkeypatch.setattr(transfer, "catalog_names", fail)
    panel.tool.reload()
    assert not panel.apply_button.isEnabled() and "deadline" in panel.subtitle.text()
    assert not world.events


def test_myanmar_routing_and_derivation_capture_their_inputs_once_per_plan(
    world, monkeypatch
):
    from fontlabapp.studios.anchor_transfer import transfer

    rows = [
        ("round", "U+101D", ""),
        ("angular", "U+1000", ""),
        ("recipient", "U+1001", ""),
    ]
    for name, _, _ in rows:
        world.glyph(name)
    source = world.panel("FromGlyphPanel")
    components = next(
        v.__self__
        for v in source.tool.views
        if type(v.__self__).__name__ == "ComponentsPanel"
    )
    calls = []
    monkeypatch.setattr(
        transfer, "catalog_rows", lambda: calls.append("routing") or rows
    )
    source.myanmar.setChecked(True)
    assert calls == ["routing"]
    source.sync()
    assert calls == ["routing"]
    monkeypatch.setattr(
        transfer, "catalog_names", lambda: calls.append("names") or list(world.glyphs)
    )
    components.plan()
    assert calls == ["routing", "names"]
    components.sync()
    assert calls == ["routing", "names"]


def test_csv_chooser_loads_the_selected_table(world, monkeypatch, tmp_path):
    from PythonQt import QtGui

    world.glyph("a")
    path = tmp_path / "anchor.csv"
    path.write_text("name,top_x,top_y\na,12,600\n")
    panel = world.panel("CsvPanel")
    monkeypatch.setattr(
        QtGui.QFileDialog, "getOpenFileName", lambda *_: (str(path), "")
    )
    panel.choose_csv()
    assert panel.path() == str(path)
    assert panel.apply_button.isEnabled() and not world.events
