# this_file: tests/test_smallcap_consistency.py
"""Font Audit routes a fresh detached report into the owned report UI."""

from types import SimpleNamespace as NS

import fontlabapp.proof.reports.model as reports
import pytest
from fontlabapp.glyphs.smallcaps import capture
from fontlabapp.glyphs.smallcaps.model import GlyphFact, analyze


@pytest.fixture
def case_tab(offscreen_panel):
    from fontlabapp.studios.font_audit.tabs import CaseTab

    backends = NS(smallcaps=capture, reports=reports)
    tab = CaseTab(NS(views=[], backends=lambda: backends))
    yield tab
    tab.widget.close()


def test_menu_when_rerun_then_refreshes_snapshot_under_same_owned_key(
    monkeypatch, case_tab
):
    calls = []
    facts = [GlyphFact("a", True, "lower", "a")]
    monkeypatch.setattr(capture, "current_report", lambda: analyze(facts))
    monkeypatch.setattr(
        reports, "show_report", lambda report, **kw: calls.append((report, kw))
    )
    case_tab.smallcaps()
    facts.append(GlyphFact("a.smcp", True, "smallcap", "a"))
    case_tab.smallcaps()
    assert calls[0][0]["missing_lowercase_smallcaps"] == ["a"], (
        'Expected calls[0][0]["missing_lowercase_smallcaps"] == ["a"]'
    )
    assert calls[1][0]["missing_lowercase_smallcaps"] == [], (
        'Expected calls[1][0]["missing_lowercase_smallcaps"] == []'
    )
    assert calls[1][0]["legacy_lowercase_without_smallcaps"] == ["a"], (
        "The refreshed report retains the independent legacy .sc-only warning"
    )
    assert (
        calls[0][1]
        == calls[1][1]
        == {"title": "Smallcap Consistency", "key": "report_smallcap_consistency"}
    ), (
        'Expected calls[0][1] == calls[1][1] == {         "title": "Smallcap Consistency", "key": "report_smallcap_consistency"}'
    )


def test_menu_when_no_font_or_timeout_then_does_not_open_panel(monkeypatch, case_tab):
    calls = []
    monkeypatch.setattr(reports, "show_report", lambda *a, **kw: calls.append(a))
    for error in (
        ValueError("Open a font first"),
        TimeoutError("complete report expired"),
    ):

        def refuse(error=error):
            raise error

        monkeypatch.setattr(capture, "current_report", refuse)
        with pytest.raises(type(error), match=str(error)):
            case_tab.smallcaps()
    assert calls == [], "Expected calls == []"
