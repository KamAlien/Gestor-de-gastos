"""Common setup for the Python tests (pytest).

There are three layers of tests:
  test_puente_prolog.py    -> the bridge builds the right goals (no Prolog, nothing is touched)
                              and the bridge against real Prolog, with test data
  pages/test_*.py          -> the Streamlit pages load and react (AppTest)

The tests that use real Prolog work on a temporary COPY of the project, and at the end it is
checked that the real data/ folder did not change.
"""
import hashlib
import os
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]          # the Gestor-de-gastos folder
sys.path.insert(0, str(ROOT / "app"))               # so that `import puente_prolog` works


# ------------------------------------------------------------------ watchdog for data/
def _data_fingerprint():
    """MD5 of every .pl file in the real data/ folder."""
    folder = ROOT / "data"
    if not folder.exists():
        return {}
    return {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(folder.glob("*.pl"))}


@pytest.fixture(scope="session", autouse=True)
def real_data_untouched():
    """If any test changes the real data/ folder, the whole run fails."""
    before = _data_fingerprint()
    yield
    assert _data_fingerprint() == before, "A test modified the real data/ folder"
    assert not (ROOT / "app" / "data").exists(), "A test created app/data/ (Prolog saved from the wrong folder)"


# ------------------------------------------------------------------ real Prolog on a copy
@pytest.fixture(scope="session")
def prolog(tmp_path_factory):
    """Load Prolog ONCE (Janus allows only one) using a copy of the project in a temporary folder."""
    import puente_prolog as pb
    copy = tmp_path_factory.mktemp("project")
    shutil.copytree(ROOT / "prolog", copy / "prolog")
    (copy / "data").mkdir()
    pb.ROOT = copy
    pb.PROLOG_FILE = copy / "prolog" / "main.pl"
    cwd = os.getcwd()
    os.chdir(copy)
    pb.start()
    yield pb
    os.chdir(cwd)


DYNAMIC = [
    "categories(_, _, _)", "expenses(_, _, _, _, _, _, _)", "incomes(_, _, _, _, _, _)",
    "savings_adjustments(_, _, _, _)", "savings_account(_, _, _, _)",
    "savings_account_percent(_, _, _, _, _, _)", "transfer_money(_, _, _, _, _, _, _, _)",
    "user(_, _, _)", "learned_rule(_, _, _, _, _)",
]

BASE_FACTS = [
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
def data(prolog):
    """Leave Prolog with the usual test data, so that every test starts the same way."""
    import janus_swi as janus
    for pattern in DYNAMIC:
        janus.query_once("retractall(%s)" % pattern)
    for fact in BASE_FACTS:
        janus.query_once("assertz(%s)" % fact)
    return prolog
