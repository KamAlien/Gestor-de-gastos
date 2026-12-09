"""Tests of app/pages/6_rules.py (Rules page)."""


def test_loads_without_errors(open_page):
    at = open_page("6_rules.py").run()
    assert not at.exception, [e.value for e in at.exception]
