"""Tests of app/pages/8_savings_accounts.py (Savings accounts page)."""
import datetime as dt


def press(at, label):
    """Press a button (or form button) by its label."""
    next(b for b in at.button if b.label == label).click().run()


def types_of(data):
    """Type of each savings movement (transfer, adjustment, percentages)."""
    return [m["type"] for m in data.savings_movements()]


def test_loads_without_errors(open_page):
    at = open_page("8_savings_accounts.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Cuentas de ahorro"


def fill_account(at, category="deseo", name="regalos", percentage=5.0):
    """Fill the 'Nueva cuenta de ahorro' form."""
    at.selectbox(key="na_category").select(category)
    at.text_input(key="na_name").set_value(name)
    at.text_input(key="na_desc").set_value("Para cumples")
    at.number_input(key="na_pct").set_value(percentage)
    at.date_input(key="na_date").set_value(dt.date(2026, 3, 20))


def test_creates_a_savings_account(open_page, data, text_of):
    at = open_page("8_savings_accounts.py").run()
    fill_account(at)
    press(at, "Crear cuenta")
    assert "creada" in text_of(at.success)
    assert "regalos" in [a["subname"] for a in data.savings_accounts_detail(2026, 3)]


def test_rejects_an_empty_account_name(open_page, text_of):
    at = open_page("8_savings_accounts.py").run()
    fill_account(at, name="  ")
    press(at, "Crear cuenta")
    assert "El nombre no puede estar vac" in text_of(at.error)


def test_rejects_a_percentage_that_does_not_fit(open_page, data, text_of):
    at = open_page("8_savings_accounts.py").run()
    fill_account(at, percentage=90.0)                              # the global account only has 70%
    press(at, "Crear cuenta")
    assert "No se creó" in text_of(at.error)
    assert "regalos" not in [a["subname"] for a in data.savings_accounts_detail(2026, 3)]


def test_the_global_account_has_no_delete_button(open_page):
    at = open_page("8_savings_accounts.py").run()
    assert not [b for b in at.button if b.key and b.key.startswith("del_global")]


def test_rejects_a_transfer_between_the_same_account(open_page, text_of):
    at = open_page("8_savings_accounts.py").run()
    first = at.selectbox(key="tr_source").options[0]
    at.selectbox(key="tr_source").select(first)
    at.selectbox(key="tr_target").select(first)
    at.number_input(key="tr_amount").set_value(10.0)
    press(at, "Transferir")
    assert "Elige 2 cuentas distintas" in text_of(at.error)


def test_rejects_a_transfer_of_zero(open_page, text_of):
    at = open_page("8_savings_accounts.py").run()
    options = at.selectbox(key="tr_source").options
    at.selectbox(key="tr_source").select(options[0])
    at.selectbox(key="tr_target").select(options[1])
    at.number_input(key="tr_amount").set_value(0.0)
    press(at, "Transferir")
    assert "mayor que 0" in text_of(at.error)


def test_rejects_a_transfer_bigger_than_the_balance(open_page, data, text_of):
    before = types_of(data).count("transfer")
    at = open_page("8_savings_accounts.py").run()
    options = at.selectbox(key="tr_source").options
    at.selectbox(key="tr_source").select(options[0])
    at.selectbox(key="tr_target").select(options[1])
    at.number_input(key="tr_amount").set_value(9999999.0)
    press(at, "Transferir")
    assert "No se transfirió" in text_of(at.error)
    assert types_of(data).count("transfer") == before


def test_registers_an_adjustment(open_page, data, text_of):
    before = types_of(data).count("adjustment")
    at = open_page("8_savings_accounts.py").run()
    at.number_input(key="adj_amount").set_value(50.0)
    at.date_input(key="adj_date").set_value(dt.date(2026, 3, 6))
    press(at, "Registrar ajuste")
    assert "Ajuste de" in text_of(at.success)
    assert types_of(data).count("adjustment") == before + 1


def test_rejects_an_adjustment_of_zero(open_page, data, text_of):
    before = types_of(data).count("adjustment")
    at = open_page("8_savings_accounts.py").run()
    at.number_input(key="adj_amount").set_value(0.0)
    press(at, "Registrar ajuste")
    assert "no puede ser 0" in text_of(at.error)
    assert types_of(data).count("adjustment") == before


def test_deletes_an_adjustment(open_page, data, text_of):
    index = types_of(data).index("adjustment")
    at = open_page("8_savings_accounts.py").run()
    at.button(key=f"mov_del_{index}").click().run()
    assert "Ajuste eliminado" in text_of(at.success)
    assert "adjustment" not in types_of(data)
