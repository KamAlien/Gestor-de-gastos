"""Tests of app/pages/7_categories.py (Categories page)."""


def test_loads_without_errors(open_page):
    at = open_page("7_categories.py").run()
    assert not at.exception, [e.value for e in at.exception]
