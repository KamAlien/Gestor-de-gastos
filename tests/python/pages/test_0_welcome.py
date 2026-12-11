"""Tests of app/pages/0_welcome.py (Welcome page)."""


def test_loads_without_errors(open_page):
    at = open_page("0_welcome.py").run()
    assert not at.exception, [e.value for e in at.exception]
