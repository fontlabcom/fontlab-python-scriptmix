# this_file: tests/test_report_batch2.py
"""Exercise migrated report calculations and invalidation using owned doubles."""

from types import SimpleNamespace as NS

import pytest
from test_reports import load as report_load


@pytest.fixture
def load(monkeypatch):
    """Reuse the owned native and Qt import fixture."""
    return report_load.__wrapped__(monkeypatch)


def test_migration_when_requested_then_executable_module_exists():
    from pathlib import Path

    assert (Path(__file__).parents[1] / "Scripts/Reports/Live Glyph Info.py").is_file()


def test_calculations_when_owned_layers_then_preserve_real_values(load):
    module, _native, _state = load
    box = NS(x=lambda: 10, y=lambda: -20, width=lambda: 400, height=lambda: 700)
    contour = NS(nodes=lambda: [1, 2, 3])
    layer = NS(
        boundingBox=box,
        advanceWidth=500,
        getContours=lambda: [contour],
        shapes=[NS(shapeData=NS(componentGlyph="acute"))],
        anchors=[1],
    )
    glyph = NS(findLayer=lambda master: layer, fgGlyph=NS(unicodes=[0x10400]))
    package = NS(
        masters=["Regular", "Bold"], master="Bold", findName=lambda name: glyph
    )
    assert module("Live Glyph Info").glyph_info(package, "A")[0][1] == [
        "500",
        "10",
        "90",
        "10, -20, 400, 700",
        "1",
        "3",
        "acute",
        "1",
    ]


class Widget:
    """Owned minimal UI surface with deterministic display failures."""

    def __init__(self):
        self.count = 0
        self.fail = False
        self.text = ""
        self.currentIndex = 0
        self.value = 4

    def __getattr__(self, name):
        return lambda *a: None

    def setRowCount(self, count):
        self.count = count

    def isChecked(self):
        return False

    def setItem(self, *args):
        if self.fail:
            raise RuntimeError("owned display failure")

    def horizontalHeader(self):
        return self

    def setText(self, text):
        self.text = text


@pytest.mark.parametrize("failure", ["none", "scan", "display", "success"])
def test_refresh_when_missing_font_or_failure_then_invalidates_all_data(
    load, monkeypatch, failure
):
    module, native, state = load
    mod = module("Live Glyph Info")
    obj = mod.GlyphInfoLive.__new__(mod.GlyphInfoLive)
    for name in [
        "table",
        "subtitle",
        "status",
        "glyph_label",
        "context",
    ]:
        setattr(obj, name, Widget())
    obj.widget = NS(palette=NS(color=lambda *a: "blue"))
    obj.package_id = 7
    obj.rows = [("old",)]
    obj.shown_name = "A"
    state.package = (
        None
        if failure == "none"
        else NS(
            id=8,
            masters=["Regular"],
            master="Regular",
            info=NS(familyName="Sans", styleName="Regular"),
            fgPackage={"A": NS(unicodes=[65])},
            findName=lambda name: NS(
                fgGlyph=NS(unicodes=[65]), activeLayer=NS(name="Regular")
            ),
        )
    )
    native.CurrentFont = lambda: NS(glyphs=[NS(name="A", mark=89, unicodes=[65])])
    item = Widget()
    mod.QtGui = NS(
        QColor=lambda *a: "blue",
        QBrush=lambda *a: None,
        QPalette=NS(Link=1),
        QTableWidgetItem=lambda *a: item,
        QHeaderView=NS(Stretch=1, ResizeToContents=2),
    )
    mod.QtCore = NS(
        Qt=NS(AlignRight=1, AlignVCenter=2, DisplayRole=3),
        QTime=NS(currentTime=lambda: NS(toString=lambda *a: "now")),
    )
    monkeypatch.setattr(mod, "muted", lambda *a: "grey")
    monkeypatch.setattr(mod, "focused_name", lambda: "A")

    def calculate(*args):
        if failure == "scan":
            raise RuntimeError("owned scan failure")
        return [("Regular", ["500"] * 8)]

    monkeypatch.setattr(mod, "glyph_info", calculate)
    if failure == "display":
        obj.table.fail = True
    if failure in {"none", "success"}:
        obj.refresh()
    else:
        with pytest.raises(RuntimeError, match=f"owned {failure} failure"):
            obj.refresh()
    if failure == "success":
        assert obj.package_id == 8, "Completed display publishes the current font id"
        return
    assert obj.package_id is None, "Failed snapshots must stay unselectable"
    assert obj.rows == [] and obj.table.count == 0


def test_close_when_owned_signals_then_disconnects_and_stops_timer(load):
    module, _native, _state = load
    mod = module("Live Glyph Info")

    class Released:
        closed = False

        def close(self):
            self.closed = True

    # The real class on an owned base: only its own close steps run.
    owner = type("Owner", (mod.GlyphInfoLive, Released), {})
    obj = owner.__new__(owner)
    stopped, released = [], []
    obj.timer = NS(stop=lambda: stopped.append(True))
    mod.ap.core.scripting.release_script_tool = lambda *a: released.append(a)
    mod.GlyphInfoLive.close(obj)
    assert stopped and released == [(obj, mod.KEY)], "Stop the timer and release"


def test_zone_scan_when_transformed_oncurves_then_checks_all_masters(offscreen_panel):
    import fontlab
    from fontlabapp.studios.vertical_metrics import diagram as mod

    fontlab.FontMetrics = lambda package, master: NS(
        xHeight=500, capsHeight=700, ascender=800, descender=-200
    )
    transform = NS(map=lambda p: NS(x=lambda: p.x() + 10, y=lambda: p.y() + 2))
    contour = NS(
        nodes=lambda: [
            NS(x=5, y=696, isOn=lambda: True),
            NS(x=0, y=698, isOn=lambda: False),
        ]
    )
    shape = NS(shapeData=None, transform=transform, getContours=lambda: [contour])
    component = NS(shapeData=NS(componentGlyph="base"))
    layer = NS(shapes=[shape, component])
    package = NS(
        masters=["Regular", "Bold"],
        findName=lambda name: (
            NS(findLayer=lambda master: layer) if name == "A" else None
        ),
    )
    assert mod.scan(package, ["missing", "A"], 2) == [
        ("A", "Regular", "cap height", 700, 15, 698),
        ("A", "Bold", "cap height", 700, 15, 698),
    ], "Only own transformed on-curves must contribute across all masters"
