"""Tests of app/pages/9_profile.py (Profile page)."""


def test_loads_without_errors(open_page):
    at = open_page("9_profile.py").run()
    assert not at.exception, [e.value for e in at.exception]
