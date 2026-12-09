"""Helpers shared by the page tests (tests/python/pages/)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[3]          # the Gestor-de-gastos folder


@pytest.fixture(autouse=True)
def in_test_project(data):
    """Prolog with test data. The folder is NOT changed: Prolog saves to the relative path data/, so
    the pages must run from the temporary copy of the project (where the `prolog` fixture left us).
    Moving to app/ would make every save create app/data/ with test data."""
    return data


@pytest.fixture(autouse=True)
def no_navigation(monkeypatch):
    """AppTest runs ONE page alone, without the menu from main.py, so st.page_link and st.switch_page
    cannot find the other pages and raise an error. Here they become harmless."""
    monkeypatch.setattr("streamlit.delta_generator.DeltaGenerator.page_link", lambda self, *a, **k: None)
    monkeypatch.setattr("streamlit.page_link", lambda *a, **k: None)
    monkeypatch.setattr("streamlit.switch_page", lambda *a, **k: None)


@pytest.fixture
def open_page():
    """open_page("1_expenses.py") -> AppTest of that page (not run yet)."""
    def _open(name):
        return AppTest.from_file(str(ROOT / "app" / "pages" / name), default_timeout=30)
    return _open


@pytest.fixture
def text_of():
    """text_of(at.markdown) -> joins the text of a list of AppTest elements (markdown, error, info...)."""
    def _text_of(elements):
        return " ".join(e.value for e in elements)
    return _text_of
