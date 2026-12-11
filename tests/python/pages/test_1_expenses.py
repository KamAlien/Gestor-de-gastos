"""Tests of app/pages/1_expenses.py (Expenses page)."""


def fill(at, year=2026, month=3, day=10, desc="", general="qwxz", amount=0, category=None):
    """Fill the expense form (the general description has a default so it is not empty)."""
    at.number_input(key="e_year").set_value(year)
    at.number_input(key="e_month").set_value(month)
    at.number_input(key="e_day").set_value(day)
    at.text_input(key="e_desc").set_value(desc)
    at.text_input(key="e_general").set_value(general)
    at.number_input(key="e_amount").set_value(amount)
    if category:
        at.selectbox(key="e_cat").select(category)


def register(at):
    """Press the 'Registrar gasto' button."""
    next(b for b in at.button if b.label == "Registrar gasto").click().run()


def test_loads_without_errors(open_page):
    at = open_page("1_expenses.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Gastos"


def test_rejects_an_empty_description(open_page, text_of):
    at = open_page("1_expenses.py").run()
    fill(at, desc="", amount=40, category="deseo")
    register(at)
    assert "no puede estar vac" in text_of(at.error)


def test_rejects_an_empty_general_description(open_page, text_of):
    at = open_page("1_expenses.py").run()
    fill(at, desc="Cine", general="", amount=40, category="deseo")
    register(at)
    assert "tipo de gasto no puede estar vac" in text_of(at.error)


def test_rejects_a_zero_amount(open_page, text_of):
    at = open_page("1_expenses.py").run()
    fill(at, desc="Cine", amount=0, category="deseo")
    register(at)
    assert "mayor que 0" in text_of(at.error)


def test_rejects_a_date_that_does_not_exist(open_page, text_of):
    at = open_page("1_expenses.py").run()
    fill(at, month=2, day=30, desc="Cine", amount=40, category="deseo")
    register(at)
    assert "La fecha no existe" in text_of(at.error)


def test_saves_an_expense_with_the_chosen_category(open_page, data, text_of):
    before = data.number_of_expenses(2026, 3)
    at = open_page("1_expenses.py").run()
    fill(at, desc="Cine", general="ocio", amount=40, category="deseo")
    register(at)
    assert "Gasto guardado" in text_of(at.success)
    assert data.number_of_expenses(2026, 3) == before + 1


def test_after_saving_the_form_is_empty(open_page):
    at = open_page("1_expenses.py").run()
    fill(at, desc="Cine", general="ocio", amount=40, category="deseo")
    register(at)
    assert at.text_input(key="e_desc").value == ""
    assert at.number_input(key="e_amount").value == 0


def test_an_expense_that_cannot_be_classified_stays_pending(open_page, data):
    at = open_page("1_expenses.py").run()
    fill(at, desc="zzzxqw", amount=10)
    register(at)
    assert "pending_expense" in at.session_state
    assert data.number_of_expenses(2026, 3) == 4          # it was not saved yet


def test_the_pending_expense_is_saved_when_a_category_is_chosen(open_page, data):
    at = open_page("1_expenses.py").run()
    fill(at, desc="zzzxqw", amount=10)
    register(at)
    at.button(key="pend_deseo").click().run()
    assert "pending_expense" not in at.session_state
    assert data.number_of_expenses(2026, 3) == 5


def test_a_pending_expense_can_be_cancelled(open_page, data):
    at = open_page("1_expenses.py").run()
    fill(at, desc="zzzxqw", amount=10)
    register(at)
    at.button(key="pend_cancel").click().run()
    assert "pending_expense" not in at.session_state
    assert data.number_of_expenses(2026, 3) == 4
