"""Configuracion comun de los tests de Python (pytest).

Hay tres capas de tests:
  test_puente_prolog.py    -> el puente: primero sin Prolog (goals), luego contra Prolog real con datos de prueba
  pages/test_<pagina>.py   -> las paginas de Streamlit cargan y reaccionan (AppTest)

Los tests que usan Prolog real trabajan sobre una COPIA temporal del proyecto, y al final se
comprueba que la carpeta data/ de verdad no cambio.
"""
import hashlib
import os
import shutil
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]          # carpeta Gestor-de-gastos
sys.path.insert(0, str(RAIZ / "app"))               # para poder hacer: import puente_prolog


# ------------------------------------------------------------------ vigilante de data/
def _huella_data():
    carpeta = RAIZ / "data"
    if not carpeta.exists():
        return {}
    return {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(carpeta.glob("*.pl"))}


@pytest.fixture(scope="session", autouse=True)
def data_real_intacta():
    """Si algun test cambia la carpeta data/ real, toda la corrida falla."""
    antes = _huella_data()
    yield
    assert _huella_data() == antes, "Algun test modifico la carpeta data/ real"


# ------------------------------------------------------------------ Prolog real sobre una copia
@pytest.fixture(scope="session")
def prolog(tmp_path_factory):
    """Carga Prolog UNA vez (Janus solo permite una) usando una copia del proyecto en una carpeta temporal."""
    import puente_prolog as pb
    copia = tmp_path_factory.mktemp("proyecto")
    shutil.copytree(RAIZ / "prolog", copia / "prolog")
    (copia / "data").mkdir()
    pb.RAIZ = copia
    pb.Archivo_prolog = copia / "prolog" / "main.pl"
    cwd = os.getcwd()
    os.chdir(copia)
    pb.iniciar()
    yield pb
    os.chdir(cwd)


DINAMICOS = [
    "categories(_, _, _)", "expenses(_, _, _, _, _, _, _)", "incomes(_, _, _, _, _, _)",
    "savings_adjustments(_, _, _, _)", "savings_account(_, _, _, _)",
    "savings_account_percent(_, _, _, _, _, _)", "transfer_money(_, _, _, _, _, _, _, _)",
    "user(_, _, _)", "learned_rule(_, _, _, _, _)",
]

HECHOS_BASE = [
    'categories(necesidad, "Gastos basicos", 50)',
    'categories(deseo, "Gustos", 30)',
    'categories(ahorro, "Ahorro del mes", 20)',
    'categories(pendiente, "Sin clasificar", 0)',
    'expenses(2026, 2, 28, "Renta", 1000, necesidad, "alquiler")',
    'expenses(2026, 3, 1, "Renta", 1000, necesidad, "alquiler")',
    'expenses(2026, 3, 2, "Super mercado", 200, necesidad, "super mercado")',
    'expenses(2026, 3, 3, "Restaurante", 500, deseo, "salidas")',
    'expenses(2026, 3, 4, "Doctor", 100, necesidad, "hospital")',
    'incomes(2026, 3, 2, "Salario", 1000, salario)',
    'incomes(2026, 3, 3, "Venta", 500, ingreso_extra)',
    'incomes(2026, 3, 4, "Regalo", 200, ingreso_extra)',
    'savings_adjustments(2026, 3, 5, 100)',
    'savings_account(global, "Cuenta de Ahorro global", "Cuenta global", 70)',
    'savings_account(necesidad, "hospital", "Cualquier tipo de necesidad medica", 20)',
    'savings_account(deseo, "viajes", "Viajes en vacaciones", 10)',
    'savings_account_percent(2026, 3, 2, global, "Cuenta de Ahorro global", 70)',
    'savings_account_percent(2026, 3, 2, necesidad, "hospital", 20)',
    'savings_account_percent(2026, 3, 2, deseo, "viajes", 10)',
    'transfer_money(2026, 3, 2, necesidad, "hospital", deseo, "viajes", 10)',
]


@pytest.fixture
def datos(prolog):
    """Deja Prolog con los datos de prueba de siempre, para que cada test arranque igual."""
    import janus_swi as janus
    for patron in DINAMICOS:
        janus.query_once("retractall(%s)" % patron)
    for hecho in HECHOS_BASE:
        janus.query_once("assertz(%s)" % hecho)
    return prolog