"""Tests of app/pages/8_savings_accounts.py (Savings accounts page)."""


def test_loads_without_errors(open_page):
    at = open_page("8_savings_accounts.py").run()
    assert not at.exception, [e.value for e in at.exception]
