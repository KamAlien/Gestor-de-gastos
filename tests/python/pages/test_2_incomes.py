"""Tests of app/pages/2_incomes.py (Incomes page)."""


def fill(at, year=2026, month=3, day=10, desc="", amount=0):
    """Fill the income form (the type keeps its default value)."""
    at.number_input(key="i_year").set_value(year)
    at.number_input(key="i_month").set_value(month)
    at.number_input(key="i_day").set_value(day)
    at.text_input(key="i_desc").set_value(desc)
    at.number_input(key="i_amount").set_value(amount)


def register(at):
    """Press the 'Registrar ingreso' button."""
    next(b for b in at.button if b.label == "Registrar ingreso").click().run()


def test_loads_without_errors(open_page):
    at = open_page("2_incomes.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Ingresos"


def test_saves_an_income(open_page, data, text_of):
    before = data.number_of_incomes(2026, 3)
    at = open_page("2_incomes.py").run()
    fill(at, desc="Bono", amount=300)
    register(at)
    assert "Ingreso guardado" in text_of(at.success)
    assert data.number_of_incomes(2026, 3) == before + 1


def test_rejects_an_empty_description(open_page, data, text_of):
    before = data.number_of_incomes(2026, 3)
    at = open_page("2_incomes.py").run()
    fill(at, desc="", amount=300)
    register(at)
    assert "no puede estar vac" in text_of(at.error)
    assert data.number_of_incomes(2026, 3) == before


def test_rejects_a_zero_amount(open_page, data, text_of):
    before = data.number_of_incomes(2026, 3)
    at = open_page("2_incomes.py").run()
    fill(at, desc="Bono", amount=0)
    register(at)
    assert "mayor que 0" in text_of(at.error)
    assert data.number_of_incomes(2026, 3) == before


def test_rejects_a_date_that_does_not_exist(open_page, data, text_of):
    before = data.number_of_incomes(2026, 2)
    at = open_page("2_incomes.py").run()
    fill(at, month=2, day=30, desc="Bono", amount=300)
    register(at)
    assert "La fecha no existe" in text_of(at.error)
    assert data.number_of_incomes(2026, 2) == before


def test_the_month_filter_lists_that_month(open_page, text_of):
    at = open_page("2_incomes.py").run()
    at.number_input(key="if_year").set_value(2026)
    at.selectbox(key="if_month").select("Marzo").run()
    assert not at.exception, [e.value for e in at.exception]
    shown = text_of(at.markdown) + " " + " ".join(str(w.value) for w in at.get("text"))
    assert "Regalo" in shown or any("Regalo" in str(e.value) for e in at.get("markdown"))


def test_deletes_an_income(open_page, data):
    at = open_page("2_incomes.py").run()
    at.number_input(key="if_year").set_value(2026)
    at.selectbox(key="if_month").select("Marzo").run()
    # the newest income of March is the gift (day 4), which is the first row
    at.button(key="deli_0_4_Regalo").click().run()
    assert data.number_of_incomes(2026, 3) == 2
    assert "Regalo" not in [i["description"] for i in data.monthly_incomes(2026, 3)]
