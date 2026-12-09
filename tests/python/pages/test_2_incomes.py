"""Tests of app/pages/2_incomes.py (Incomes page)."""


def test_loads_without_errors(open_page):
    at = open_page("2_incomes.py").run()
    assert not at.exception, [e.value for e in at.exception]
