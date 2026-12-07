"""Ayudas comunes a los tests de las paginas (tests/python/pages/)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[3]          # carpeta Gestor-de-gastos


@pytest.fixture(autouse=True)
def en_carpeta_app(monkeypatch, datos):
    """Prolog con datos de prueba, y la pagina se ejecuta desde app/ como cuando se lanza la aplicacion."""
    monkeypatch.chdir(RAIZ / "app")


@pytest.fixture(autouse=True)
def sin_navegacion(monkeypatch):
    """AppTest ejecuta UNA pagina suelta, sin el menu de main.py, asi que st.page_link y st.switch_page
    no encuentran las otras paginas y lanzan error. Aqui se vuelven inofensivos."""
    monkeypatch.setattr("streamlit.delta_generator.DeltaGenerator.page_link", lambda self, *a, **k: None)
    monkeypatch.setattr("streamlit.page_link", lambda *a, **k: None)
    monkeypatch.setattr("streamlit.switch_page", lambda *a, **k: None)


@pytest.fixture
def abrir():
    """abrir("1_gastos.py") -> AppTest de esa pagina (todavia sin ejecutar)."""
    def _abrir(nombre):
        return AppTest.from_file(str(RAIZ / "app" / "pages" / nombre), default_timeout=30)
    return _abrir


@pytest.fixture
def texto_de():
    """texto_de(at.markdown) -> junta el texto de una lista de elementos de AppTest (markdown, error, info...)."""
    def _texto_de(elementos):
        return " ".join(e.value for e in elementos)
    return _texto_de