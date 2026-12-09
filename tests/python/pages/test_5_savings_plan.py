"""Tests of app/pages/5_savings_plan.py (Savings plan page)."""
import datetime as dt


def test_loads_without_errors(open_page):
    at = open_page("5_savings_plan.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Plan de Ahorro"


def test_calculates_with_the_default_values(open_page):
    at = open_page("5_savings_plan.py").run()
    assert "Tu plan" in at.subheader[0].value
    assert len(at.metric) == 3


def test_asks_for_a_goal_greater_than_zero(open_page, text_of):
    at = open_page("5_savings_plan.py").run()
    at.number_input(key="plan_goal").set_value(0.0).run()
    assert "mayor que cero" in text_of(at.markdown)
    assert len(at.metric) == 0


def test_asks_for_a_duration(open_page, text_of):
    at = open_page("5_savings_plan.py").run()
    at.number_input(key="plan_months").set_value(0).run()
    assert "al menos un mes" in text_of(at.markdown)


def test_accepts_years_and_months_together(open_page):
    at = open_page("5_savings_plan.py").run()
    at.number_input(key="plan_years").set_value(1).run()
    at.number_input(key="plan_months").set_value(3).run()
    assert not at.exception
    assert "1 año y 3 meses" in at.subheader[0].value


def test_warns_if_there_are_no_categories_to_cut(open_page, text_of):
    at = open_page("5_savings_plan.py").run()
    for _ in range(len(at.session_state["plan_order"])):
        at.button(key="plan_del_0").click().run()
    assert "al menos una categoría" in text_of(at.markdown)


def test_warns_if_there_are_few_months_of_history(open_page, data, text_of):
    today = dt.date.today()
    year, month = (today.year - 1, 12) if today.month == 1 else (today.year, today.month - 1)
    data.register_incomes(year, month, 1, "Salario", 1000, "salario")
    data.register_expense(year, month, 2, "Cine", 100, "deseo", "ocio")
    at = open_page("5_savings_plan.py").run()
    assert "pocos meses de historial" in text_of(at.caption)
