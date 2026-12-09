"""Tests of app/pages/4_report.py (Report page)."""


def test_loads_without_errors(open_page):
    at = open_page("4_report.py").run()
    assert not at.exception, [e.value for e in at.exception]
