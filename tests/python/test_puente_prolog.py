"""Tests of app/puente_prolog.py. Two parts:

  1. WITHOUT Prolog:  query_one / get_all_results are replaced by a spy that stores the goal the bridge
                      builds and returns whatever the test tells it to. Nothing is touched and Prolog is not started.
  2. WITH Prolog:     the bridge against real Prolog (Janus), with test data on a temporary copy of the
                      project. Each test asks for the `data` fixture (see conftest.py).
"""
import pytest
import puente_prolog as pb

OK = {"truth": True}


class Spy:
    """Stores the goals it receives. `one` and `many` can be a fixed value or a function(goal)."""
    def __init__(self, one=OK, many=None):
        self.goals = []
        self.one = one
        self.many = [] if many is None else many

    def query_one(self, goal):
        self.goals.append(goal)
        return self.one(goal) if callable(self.one) else self.one

    def get_all_results(self, goal):
        self.goals.append(goal)
        return self.many(goal) if callable(self.many) else self.many


@pytest.fixture
def spy(monkeypatch):
    """spy(one=..., many=...) -> Spy already plugged into the bridge."""
    def _spy(one=OK, many=None):
        s = Spy(one, many)
        monkeypatch.setattr(pb, "query_one", s.query_one)
        monkeypatch.setattr(pb, "get_all_results", s.get_all_results)
        return s
    return _spy


# ------------------------------------------------------------------ Python -> Prolog conversion
def test_atom_simple():
    assert pb.atom("necesidad") == "'necesidad'"


def test_atom_with_single_quote():
    assert pb.atom("it's") == "'it\\'s'"


def test_atom_with_backslash():
    assert pb.atom("a\\b") == "'a\\\\b'"


def test_atom_accepts_numbers():
    assert pb.atom(5) == "'5'"


def test_string_simple():
    assert pb.string("Super mercado") == '"Super mercado"'


def test_string_with_double_quotes():
    assert pb.string('dijo "hola"') == '"dijo \\"hola\\""'


def test_string_keeps_accents():
    assert pb.string("Café") == '"Café"'


def test_priorities_in_prolog_format():
    assert pb._priorities_to_prolog([("deseo", 50), ("necesidad", 10)]) == "['deseo'-50.0,'necesidad'-10.0]"


def test_empty_priorities():
    assert pb._priorities_to_prolog([]) == "[]"


# ------------------------------------------------------------------ words of a description
def test_strip_accents():
    assert pb._strip_accents("canción áéíóú") == "cancion aeiou"


def test_rule_words_drop_stop_words():
    assert pb.rule_words("Fui a comer aguacate") == ["comer", "aguacate"]


def test_rule_words_without_repeats():
    assert pb.rule_words("pan pan pan") == ["pan"]


def test_rule_words_ignore_numbers_and_one_letter_words():
    assert pb.rule_words("x pan 123") == ["pan"]


def test_rule_words_keep_two_letter_words():
    assert pb.rule_words("tv ab") == ["tv", "ab"]


def test_rule_words_empty_if_everything_is_a_stop_word():
    assert pb.rule_words("me fui de la") == []


def test_rule_words_stop_words_with_accents():
    assert pb.rule_words("Compré café") == ["café"]


def test_rule_words_in_lowercase():
    assert pb.rule_words("AGUACATE") == ["aguacate"]


def test_account_name_global():
    assert pb._account_name("global", "anything") == "Cuenta global"


def test_account_name_normal():
    assert pb._account_name("deseo", "viajes") == "deseo · viajes"


# ------------------------------------------------------------------ numbers it returns (or zero if it fails)
@pytest.mark.parametrize("function, goal", [
    (pb.total_incomes, "total_incomes(2026, 3, T)"),
    (pb.total_expenses, "total_expenses(2026, 3, T)"),
    (pb.monthly_savings, "total_month_saving(2026, 3, T)"),
])
def test_totals_build_the_goal_and_return_the_value(spy, function, goal):
    s = spy(one={"truth": True, "T": 1700})
    assert function(2026, 3) == 1700
    assert s.goals == [goal]


@pytest.mark.parametrize("function", [pb.total_incomes, pb.total_expenses, pb.monthly_savings])
def test_totals_are_zero_if_prolog_fails(spy, function):
    spy(one=None)
    assert function(2026, 3) == 0


def test_expense_by_category(spy):
    s = spy(one={"truth": True, "T": 300})
    assert pb.expense_by_category("deseo", 2026, 3) == 300
    assert s.goals == ["expense_by_category('deseo', 2026, 3, T)"]


def test_percentages(spy):
    s = spy(one={"truth": True, "P": 42})
    assert pb.category_percentage("deseo", 2026, 3) == 42
    assert pb.total_spending_percentage(2026, 3) == 42
    assert pb.savings_percentage(2026, 3) == 42
    assert s.goals == ["spending_percentage_by_category('deseo', 2026, 3, P)",
                       "total_spending_percentage(2026, 3, P)", "savings_percentage(2026, 3, P)"]


def test_percentages_are_zero_if_prolog_fails(spy):
    spy(one=None)
    assert pb.category_percentage("deseo", 2026, 3) == 0
    assert pb.total_spending_percentage(2026, 3) == 0
    assert pb.savings_percentage(2026, 3) == 0


def test_compare_returns_difference_and_message(spy):
    spy(one={"truth": True, "R": 50, "M": "Gastaste mas"})
    r = pb.compare(2026, 3)
    assert r["expenses"] == {"difference": 50, "message": "Gastaste mas"}
    assert set(r) == {"expenses", "incomes", "savings"}


def test_compare_is_none_if_prolog_fails(spy):
    spy(one=None)
    assert pb.compare(2026, 3) == {"expenses": None, "incomes": None, "savings": None}


def test_monthly_report_gathers_everything(spy):
    spy(one={"truth": True, "T": 10}, many=lambda g: [{"C": "necesidad"}, {"C": "deseo"}])
    r = pb.monthly_report(2026, 3)
    assert r == {"incomes": 10, "expenses": 10, "savings": 10, "by_category": {"necesidad": 10, "deseo": 10}}


# ------------------------------------------------------------------ lists of categories and types
def test_expense_categories(spy):
    s = spy(many=[{"C": "necesidad"}, {"C": "deseo"}])
    assert pb.expense_categories() == ["necesidad", "deseo"]
    assert s.goals == ["expenses_type(C)"]


def test_income_type(spy):
    s = spy(many=[{"T": "salario"}])
    assert pb.income_type() == ["salario"]
    assert s.goals == ["income_type(T)"]


def test_all_categories(spy):
    spy(many=[{"C": "necesidad"}, {"C": "ahorro"}])
    assert pb.all_categories() == ["necesidad", "ahorro"]


def test_category_goals(spy):
    spy(many=[{"C": "necesidad", "P": 50}, {"C": "deseo", "P": 30}])
    assert pb.category_goals() == {"necesidad": 50, "deseo": 30}


def test_category_details_do_not_repeat_names(spy):
    spy(many=[{"C": "deseo", "D": "Gustos", "P": 30}, {"C": "deseo", "D": "Gustos", "P": 30},
              {"C": "necesidad", "D": "Basico", "P": 50}])
    assert pb.category_details() == [{"name": "deseo", "description": "Gustos", "percentage": 30},
                                     {"name": "necesidad", "description": "Basico", "percentage": 50}]


# ------------------------------------------------------------------ classifier
def test_classify_builds_the_goal(spy):
    s = spy(one={"truth": True, "C": "necesidad"})
    assert pb.classify("Doctor", "hospital") == "necesidad"
    assert s.goals == ['suggest_category("Doctor", "hospital", C)']


def test_classify_gives_pendiente_if_it_does_not_know(spy):
    spy(one=None)
    assert pb.classify("Aguacate", "mercado") == "pendiente"


# ------------------------------------------------------------------ actions: they build the goal and say if Prolog accepted
EXPENSE = {"year": 2026, "month": 12, "day": 5, "description": "Cine", "amount": 40, "category": "deseo",
           "general_description": "Ocio"}
INCOME = {"year": 2026, "month": 12, "day": 5, "description": "Salario", "amount": 1000, "type": "salario"}

ACTIONS = [
    ("register_expense", lambda: pb.register_expense(2026, 12, 5, "Cine", 40, "deseo", "Ocio"),
     'register_expenses(2026, 12, 5, "Cine", 40, \'deseo\', "Ocio")'),
    ("register_incomes", lambda: pb.register_incomes(2026, 12, 5, "Salario", 1000, "salario"),
     'register_incomes(2026, 12, 5, "Salario", 1000, \'salario\')'),
    ("delete_expense", lambda: pb.delete_expense(EXPENSE),
     'delete_expenses(2026, 12, 5, "Cine", 40, \'deseo\', "Ocio")'),
    ("delete_income", lambda: pb.delete_income(INCOME),
     'delete_income(2026, 12, 5, "Salario", 1000, \'salario\')'),
    ("create_category", lambda: pb.create_category("mascotas", "Perros y gatos"),
     'register_categories(\'mascotas\', "Perros y gatos")'),
    ("rename_category", lambda: pb.rename_category("deseo", "Ambicion", "Gustos"),
     'update_categories(\'deseo\', \'Ambicion\', "Gustos")'),
    ("delete_category", lambda: pb.delete_category("mascotas"),
     "delete_categories('mascotas')"),
    ("change_percentages", lambda: pb.change_percentages({"necesidad": 50, "deseo": 30}),
     "change_percents_categories(['necesidad'-50, 'deseo'-30])"),
    ("learn_rule", lambda: pb.learn_rule("aguacate", "necesidad", 2026, 12, 5),
     "learn_rule(\"aguacate\", 'necesidad', 2026, 12, 5)"),
    ("forget_rule", lambda: pb.forget_rule("aguacate", "necesidad"),
     "forget_rule(\"aguacate\", 'necesidad')"),
    ("create_savings_account", lambda: pb.create_savings_account(2026, 12, 5, "deseo", "viajes", "Vacaciones", 10),
     "register_saving_account(2026, 12, 5, 'deseo', \"viajes\", \"Vacaciones\", 10)"),
    ("delete_savings_account", lambda: pb.delete_savings_account(2026, 12, 5, "deseo", "viajes"),
     "delete_saving_account(2026, 12, 5, 'deseo', \"viajes\")"),
    ("transfer_funds", lambda: pb.transfer_funds(2026, 12, 5, ("necesidad", "hospital"), ("deseo", "viajes"), 10),
     "create_transfer(2026, 12, 5, 'necesidad', \"hospital\", 'deseo', \"viajes\", 10)"),
    ("adjust_savings", lambda: pb.adjust_savings(2026, 12, 5, 100),
     "register_change_saving(2026, 12, 5, 100)"),
    ("delete_savings_adjustment", lambda: pb.delete_savings_adjustment(2026, 12, 5, 100),
     "delete_change(2026, 12, 5, 100)"),
]
IDS = [a[0] for a in ACTIONS]


@pytest.mark.parametrize("name, call, goal", ACTIONS, ids=IDS)
def test_action_builds_the_goal(spy, name, call, goal):
    s = spy(one=OK)
    call()
    assert s.goals[-1] == goal


@pytest.mark.parametrize("name, call, goal", ACTIONS, ids=IDS)
def test_action_says_true_if_prolog_accepts(spy, name, call, goal):
    spy(one=OK)
    assert call() is True


@pytest.mark.parametrize("name, call, goal", ACTIONS, ids=IDS)
def test_action_says_false_if_prolog_rejects(spy, name, call, goal):
    spy(one=None)
    assert call() is False


# ------------------------------------------------------------------ user
def test_get_user_returns_a_tuple(spy):
    spy(one={"truth": True, "N": "Kam", "A": 20, "E": "k@x.com"})
    assert pb.get_user() == ("Kam", 20, "k@x.com")


def test_get_user_is_none_if_there_is_none(spy):
    spy(one=None)
    assert pb.get_user() is None


def test_save_user_creates_if_it_does_not_exist(spy):
    def one(goal):
        return None if goal.startswith("user(") else OK
    s = spy(one=one)
    assert pb.save_user("Kam", 20, "k@x.com") is True
    assert s.goals[-1] == 'create_user("Kam", 20, "k@x.com")'


def test_save_user_updates_if_it_exists(spy):
    def one(goal):
        return {"truth": True, "N": "Kam", "A": 20, "E": "k@x.com"} if goal.startswith("user(") else OK
    s = spy(one=one)
    assert pb.save_user("Kam", 21, "k@x.com") is True
    assert s.goals[-1] == 'update_user("Kam", 21, "k@x.com")'


# ------------------------------------------------------------------ expenses and incomes of the month
def test_monthly_expenses_newest_first(spy):
    spy(many=[{"D": 1, "Desc": "Renta", "A": 1000, "C": "necesidad", "G": "alquiler"},
              {"D": 4, "Desc": "Doctor", "A": 100, "C": "necesidad", "G": "hospital"}])
    expenses = pb.monthly_expenses(2026, 3)
    assert [e["day"] for e in expenses] == [4, 1]
    assert expenses[0] == {"year": 2026, "month": 3, "day": 4, "description": "Doctor", "amount": 100,
                           "category": "necesidad", "general_description": "hospital"}


def test_monthly_incomes_newest_first(spy):
    spy(many=[{"D": 2, "Desc": "Salario", "A": 1000, "T": "salario"},
              {"D": 4, "Desc": "Regalo", "A": 200, "T": "ingreso_extra"}])
    assert [i["day"] for i in pb.monthly_incomes(2026, 3)] == [4, 2]


def test_counters(spy):
    spy(many=[{}, {}, {}])
    assert pb.number_of_incomes(2026, 3) == 3
    assert pb.number_of_expenses(2026, 3) == 3
    assert pb.pending_expenses(2026, 3) == 3


def test_recent_expenses_take_the_newest_from_any_month(spy):
    rows = [{"Y": 2026, "M": 2, "D": 28, "Desc": "a", "A": 1, "C": "x", "G": "g"},
            {"Y": 2026, "M": 3, "D": 4, "Desc": "b", "A": 2, "C": "x", "G": "g"},
            {"Y": 2026, "M": 3, "D": 1, "Desc": "c", "A": 3, "C": "x", "G": "g"}]
    spy(many=rows)
    assert [e["description"] for e in pb.recent_expenses(2)] == ["b", "c"]


def test_expenses_by_day_adds_up_each_day(spy):
    spy(many=[{"D": 1, "Desc": "a", "A": 10, "C": "x", "G": "g"},
              {"D": 1, "Desc": "b", "A": 5, "C": "x", "G": "g"},
              {"D": 3, "Desc": "c", "A": 7, "C": "x", "G": "g"}])
    assert pb.expenses_by_day(2026, 3) == {1: 15, 3: 7}


def test_monthly_summary_crosses_the_year_and_goes_oldest_first(monkeypatch):
    monkeypatch.setattr(pb, "total_incomes", lambda y, m: m)
    monkeypatch.setattr(pb, "total_expenses", lambda y, m: m * 2)
    monkeypatch.setattr(pb, "monthly_savings", lambda y, m: -m)
    rows = pb.monthly_summary(2026, 2, how_many=3)
    assert [(r["year"], r["month"]) for r in rows] == [(2025, 12), (2026, 1), (2026, 2)]
    assert rows[0] == {"year": 2025, "month": 12, "incomes": 12, "expenses": 24, "savings": -12}


def test_category_usage(spy):
    spy(many=lambda goal: [{}, {}] if goal.startswith("expenses") else [{}])
    assert pb.category_usage("deseo") == {"expenses": 2, "accounts": 1}


# ------------------------------------------------------------------ alerts
def test_alerts_put_errors_before_warnings(spy):
    spy(many=[{"N": "warn", "C": "low_savings", "M": "a"}, {"N": "error", "C": "negative_account(x)", "M": "b"}])
    assert [a["level"] for a in pb.alerts(2026, 3)] == ["error", "warn"]


def test_alerts_filter_by_type(spy):
    spy(many=[{"N": "warn", "C": "low_savings", "M": "a"}, {"N": "error", "C": "negative_account(x)", "M": "b"}])
    r = pb.alerts(2026, 3, types=["low_savings"])
    assert [a["code"] for a in r] == ["low_savings"]


# ------------------------------------------------------------------ classifier rules
def test_rules_learned_first_newest_first_then_base(spy):
    def many(goal):
        if goal.startswith("learned_rule"):
            return [{"W": "viejo", "C": "deseo", "Y": 2026, "M": 1, "D": 2},
                    {"W": "nuevo", "C": "necesidad", "Y": 2026, "M": 12, "D": 5}]
        return [{"W": "renta", "C": "necesidad"}, {"W": "renta", "C": "necesidad"}]
    spy(many=many)
    r = pb.classifier_rules()
    assert [x["word"] for x in r] == ["nuevo", "viejo", "renta"]
    assert r[0]["date"] == "05/12/2026" and r[0]["origin"] == "learned"
    assert r[2]["origin"] == "base" and r[2]["date"] == ""


# ------------------------------------------------------------------ savings accounts
def test_accounts_detail_puts_the_global_first(spy):
    def many(goal):
        return [{"C": "deseo", "S": "viajes", "D": "Vacaciones", "P": 10},
                {"C": "global", "S": "Cuenta de Ahorro global", "D": "x", "P": 90}]
    spy(one={"truth": True, "B": 25}, many=many)
    accounts = pb.savings_accounts_detail(2026, 3)
    assert accounts[0]["is_global"] is True and accounts[0]["name"] == "Cuenta global"
    assert accounts[1]["name"] == "deseo · viajes" and accounts[1]["balance"] == 25


def test_savings_account_names_the_global_one(spy):
    spy(one={"truth": True, "B": 5}, many=[{"C": "global", "S": "x"}, {"C": "deseo", "S": "viajes"}])
    assert [c["name"] for c in pb.savings_account(2026, 3)] == ["Ahorro global", "Deseo · viajes"]
    assert pb.accumulated_savings(2026, 3) == 10


def test_balance_history_crosses_the_year(monkeypatch):
    monkeypatch.setattr(pb, "savings_accounts_detail", lambda y, m: [{"name": "Cuenta global", "balance": m}])
    rows = pb.balance_history(2026, 2, how_many=3)
    assert [r["month"] for r in rows] == ["12/2025", "01/2026", "02/2026"]
    assert [r["balance"] for r in rows] == [12, 1, 2]


def test_movements_newest_first(spy):
    def many(goal):
        if goal.startswith("transfer_money"):
            return [{"Y": 2026, "M": 3, "D": 2, "CO": "necesidad", "SO": "hospital", "CD": "deseo", "SD": "viajes", "A": 10}]
        if goal.startswith("savings_adjustments"):
            return [{"Y": 2026, "M": 3, "D": 5, "A": 100}]
        return [{"Y": 2026, "M": 3, "D": 1, "C": "global", "S": "g", "P": 70},
                {"Y": 2026, "M": 3, "D": 1, "C": "deseo", "S": "viajes", "P": 10}]
    spy(many=many)
    movements = pb.savings_movements()
    assert [m["type"] for m in movements] == ["adjustment", "transfer", "percentages"]
    assert movements[1]["detail"] == "necesidad · hospital → deseo · viajes"
    assert movements[2]["amount"] is None and "Cuenta global 70%" in movements[2]["detail"]


def test_data_status_says_if_the_file_exists(spy, monkeypatch, tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "user.pl").write_text("x")
    monkeypatch.setattr(pb, "ROOT", tmp_path)
    spy(many=[{}, {}])
    status = pb.data_status()
    assert len(status) == len(pb.DATA_FILES)
    by_file = {s["file"]: s for s in status}
    assert by_file["user.pl"]["saved"] is True
    assert by_file["expenses.pl"]["saved"] is False
    assert by_file["expenses.pl"]["rows"] == 2


def test_the_adjustment_keeps_the_type_of_the_amount(spy):
    """Registering and deleting must write the amount the same way (50 is not 50.0 in Prolog), or the delete does not find the adjustment."""
    s = spy(one=OK)
    pb.adjust_savings(2026, 12, 5, 50.5)
    pb.delete_savings_adjustment(2026, 12, 5, 50.5)
    pb.adjust_savings(2026, 12, 5, 50)
    pb.delete_savings_adjustment(2026, 12, 5, 50)
    assert s.goals == ["register_change_saving(2026, 12, 5, 50.5)", "delete_change(2026, 12, 5, 50.5)",
                       "register_change_saving(2026, 12, 5, 50)", "delete_change(2026, 12, 5, 50)"]


# ------------------------------------------------------------------ save and reload
def test_save_and_reload(spy):
    s = spy(one=OK)
    assert pb.save_everything() is True and pb.reload_everything() is True
    assert s.goals == ["save_all_data", "load_all_data"]


# ------------------------------------------------------------------ savings plan
def test_duration_in_months(spy):
    s = spy(one={"truth": True, "Total": 15})
    assert pb.duration_in_months(1, 3) == 15
    assert s.goals == ["plan_duration_months(1, 3, Total)"]


def test_duration_in_months_is_none_if_empty(spy):
    spy(one=None)
    assert pb.duration_in_months(0, 0) is None


def test_is_valid_plan_builds_the_goal(spy):
    s = spy(one=OK)
    assert pb.is_valid_plan(1000, 3, [("deseo", 50)]) is True
    assert s.goals == ["valid_savings_plan(1000.0, 3, ['deseo'-50.0])"]


def test_is_valid_plan_false_if_prolog_rejects(spy):
    spy(one=None)
    assert pb.is_valid_plan(0, 3, [("deseo", 50)]) is False


def test_savings_plan_gathers_summary_and_cuts(spy):
    def one(goal):
        if goal.startswith("savings_plan_window_size"):
            return {"truth": True, "Size": 3}
        return {"truth": True, "Needed": 333.3, "Average": 250, "Gap": 83.3, "Remaining": 0, "Status": "with_cuts", "Extra": 0}
    s = spy(one=one, many=[{"Cat": "deseo", "Spent": 250, "Cut": 83.3, "Available": 125}])
    plan = pb.savings_plan(2026, 12, 1000, 3, [("deseo", 50)])
    assert plan["status"] == "with_cuts" and plan["base_months"] == 3
    assert plan["cuts"] == [{"category": "deseo", "spent": 250, "cut": 83.3, "maximum": 125, "new": 250 - 83.3}]
    assert s.goals[0].startswith("savings_plan(2026, 12, 1000.0, 3, ['deseo'-50.0], Needed")


def test_savings_plan_is_none_if_prolog_fails(spy):
    spy(one=None)
    assert pb.savings_plan(2026, 12, 1000, 3, [("deseo", 50)]) is None


# ====================================================================================================
# PART 2: WITH REAL PROLOG (each test asks for the `data` fixture)
# ====================================================================================================


# ------------------------------------------------------------------ totals of the month
def test_march_total_incomes(data):
    assert data.total_incomes(2026, 3) == 1700


def test_march_total_expenses(data):
    assert data.total_expenses(2026, 3) == 1800


def test_month_without_data_gives_zero(data):
    assert data.total_incomes(2030, 1) == 0
    assert data.total_expenses(2030, 1) == 0


def test_expense_by_category_with_prolog(data):
    assert data.expense_by_category("necesidad", 2026, 3) == 1300
    assert data.expense_by_category("deseo", 2026, 3) == 500


def test_monthly_report_with_prolog(data):
    report = data.monthly_report(2026, 3)
    assert report["incomes"] == 1700 and report["expenses"] == 1800
    assert report["by_category"]["deseo"] == 500


# ------------------------------------------------------------------ lists
def test_monthly_expenses_newest_first_with_prolog(data):
    expenses = data.monthly_expenses(2026, 3)
    assert [e["day"] for e in expenses] == [4, 3, 2, 1]
    assert expenses[0]["description"] == "Doctor"


def test_monthly_incomes_with_prolog(data):
    assert [i["description"] for i in data.monthly_incomes(2026, 3)] == ["Regalo", "Venta", "Salario"]


def test_counters_with_prolog(data):
    assert data.number_of_expenses(2026, 3) == 4
    assert data.number_of_incomes(2026, 3) == 3
    assert data.pending_expenses(2026, 3) == 0


def test_recent_expenses_cross_months(data):
    recent = data.recent_expenses(5)
    assert len(recent) == 5
    assert (recent[0]["month"], recent[0]["day"]) == (3, 4)
    assert (recent[-1]["month"], recent[-1]["day"]) == (2, 28)


def test_expenses_by_day_with_prolog(data):
    assert data.expenses_by_day(2026, 3) == {1: 1000, 2: 200, 3: 500, 4: 100}


def test_monthly_summary_with_prolog(data):
    rows = data.monthly_summary(2026, 3, how_many=2)
    assert [(r["month"], r["expenses"]) for r in rows] == [(2, 1000), (3, 1800)]


def test_categories_an_expense_accepts(data):
    categories = data.expense_categories()
    assert "necesidad" in categories and "deseo" in categories
    assert "ahorro" not in categories


def test_all_categories_include_ahorro(data):
    assert "ahorro" in data.all_categories()


def test_category_goals_add_up_to_a_hundred(data):
    goals = data.category_goals()
    assert goals["necesidad"] == 50 and goals["deseo"] == 30 and goals["ahorro"] == 20


# ------------------------------------------------------------------ register and delete expenses
def test_register_a_valid_expense(data):
    assert data.register_expense(2026, 3, 10, "Cine", 40, "deseo", "ocio") is True
    assert data.number_of_expenses(2026, 3) == 5
    assert data.total_expenses(2026, 3) == 1840


@pytest.mark.parametrize("year, month, day, description, amount, category", [
    (2026, 2, 30, "Cine", 40, "deseo"),           # February 30th
    (2026, 13, 1, "Cine", 40, "deseo"),           # month 13
    (2026, 3, 10, "", 40, "deseo"),               # no description
    (2026, 3, 10, "Cine", -5, "deseo"),           # negative amount
    (2026, 3, 10, "Cine", 40, "no_existe"),       # category that does not exist
], ids=["february_30", "month_13", "no_description", "negative_amount", "unknown_category"])
def test_an_invalid_expense_changes_nothing(data, year, month, day, description, amount, category):
    before = data.number_of_expenses(2026, 3)
    assert data.register_expense(year, month, day, description, amount, category, "x") is False
    assert data.number_of_expenses(2026, 3) == before


def test_delete_an_expense(data):
    doctor = data.monthly_expenses(2026, 3)[0]
    assert data.delete_expense(doctor) is True
    assert data.number_of_expenses(2026, 3) == 3


def test_delete_an_expense_that_does_not_exist(data):
    fake = {"year": 2026, "month": 3, "day": 20, "description": "Nada", "amount": 1, "category": "deseo",
            "general_description": "x"}
    assert data.delete_expense(fake) is False


# ------------------------------------------------------------------ register and delete incomes
def test_register_a_valid_income(data):
    assert data.register_incomes(2026, 3, 10, "Extra", 100, "ingreso_extra") is True
    assert data.total_incomes(2026, 3) == 1800


def test_register_an_invalid_income(data):
    assert data.register_incomes(2026, 3, 10, "Extra", 100, "loteria") is False
    assert data.register_incomes(2026, 2, 30, "Extra", 100, "salario") is False


def test_delete_an_income(data):
    gift = data.monthly_incomes(2026, 3)[0]
    assert data.delete_income(gift) is True
    assert data.number_of_incomes(2026, 3) == 2


# ------------------------------------------------------------------ user
def test_user_is_created_and_updated(data):
    assert data.get_user() is None
    assert data.save_user("Kam", 20, "kam@example.com") is True
    assert data.get_user() == ("Kam", 20, "kam@example.com")
    assert data.save_user("Kam", 21, "kam@example.com") is True
    assert data.get_user()[1] == 21


# ------------------------------------------------------------------ categories
def test_create_and_delete_a_category(data):
    assert data.create_category("mascotas", "Perros y gatos") is True
    assert "mascotas" in data.all_categories()
    assert data.category_usage("mascotas") == {"expenses": 0, "accounts": 0}
    assert data.delete_category("mascotas") is True
    assert "mascotas" not in data.all_categories()


def test_a_repeated_category_is_not_created(data):
    assert data.create_category("deseo", "otra vez") is False


def test_rename_a_category(data):
    assert data.rename_category("deseo", "Ambicion", "Gustos") is True
    names = [c["name"] for c in data.category_details()]
    assert "Ambicion" in names and "deseo" not in names


def test_category_usage_with_data(data):
    assert data.category_usage("necesidad")["expenses"] == 4


def test_category_details_with_prolog(data):
    details = {c["name"]: c for c in data.category_details()}
    assert details["necesidad"]["percentage"] == 50
    assert set(details["deseo"]) == {"name", "description", "percentage"}


# ------------------------------------------------------------------ classifier and rules
def test_classify_returns_a_category_that_exists(data):
    assert data.classify("Doctor", "hospital") in data.all_categories()


def test_learn_and_forget_a_rule(data):
    try:
        assert data.learn_rule("aguacate", "necesidad", 2026, 12, 5) is True
        learned = [r for r in data.classifier_rules() if r["origin"] == "learned"]
        assert [(r["word"], r["category"]) for r in learned] == [("aguacate", "necesidad")]
        assert learned[0]["date"] == "05/12/2026"
    finally:
        data.forget_rule("aguacate", "necesidad")
    assert not [r for r in data.classifier_rules() if r["origin"] == "learned"]


def test_a_rule_with_an_impossible_date_is_not_learned(data):
    assert data.learn_rule("aguacate", "necesidad", 1999, 12, 3) is False


# ------------------------------------------------------------------ savings accounts
def test_accounts_detail_the_global_goes_first(data):
    accounts = data.savings_accounts_detail(2026, 3)
    assert accounts[0]["is_global"] is True
    assert len(accounts) == 3
    assert all(isinstance(c["balance"], (int, float)) for c in accounts)


def test_accumulated_savings_is_the_sum_of_the_accounts(data):
    accounts = data.savings_account(2026, 3)
    assert data.accumulated_savings(2026, 3) == sum(c["balance"] for c in accounts)


def test_balance_history_has_one_row_per_account_and_month(data):
    assert len(data.balance_history(2026, 3, how_many=4)) == 4 * 3


def test_savings_movements(data):
    types = {m["type"] for m in data.savings_movements()}
    assert types == {"transfer", "adjustment", "percentages"}


def test_a_savings_adjustment_is_registered_and_deleted(data):
    before = len(data.savings_movements())
    assert data.adjust_savings(2026, 3, 20, 50) is True
    assert len(data.savings_movements()) == before + 1
    assert data.delete_savings_adjustment(2026, 3, 20, 50) is True
    assert len(data.savings_movements()) == before


def test_create_and_delete_a_savings_account(data):
    assert data.create_savings_account(2026, 3, 20, "deseo", "regalos", "Para cumples", 5) is True
    assert any(c["subname"] == "regalos" for c in data.savings_accounts_detail(2026, 3))
    assert data.delete_savings_account(2026, 3, 21, "deseo", "regalos") is True


def test_the_global_account_is_not_deleted(data):
    assert data.delete_savings_account(2026, 3, 21, "global", "Cuenta de Ahorro global") is False


def test_a_transfer_with_an_account_that_does_not_exist_is_rejected(data):
    assert data.transfer_funds(2026, 3, 20, ("deseo", "no_existe"), ("deseo", "viajes"), 5) is False


# ------------------------------------------------------------------ alerts and data
def test_alerts_is_a_list_of_notices(data):
    notices = data.alerts(2026, 3)
    assert isinstance(notices, list)
    assert all({"level", "code", "message"} <= set(a) for a in notices)


def test_data_status_with_prolog(data):
    status = data.data_status()
    assert {s["file"] for s in status} == {f[0] for f in data.DATA_FILES}
    expenses = next(s for s in status if s["file"] == "expenses.pl")
    assert expenses["rows"] == 5


# ------------------------------------------------------------------ savings plan
def test_duration_in_months_with_prolog(data):
    assert data.duration_in_months(1, 3) == 15
    assert data.duration_in_months(0, 6) == 6
    assert data.duration_in_months(0, 0) is None


def test_a_valid_plan(data):
    assert data.is_valid_plan(1000, 3, [("deseo", 50), ("necesidad", 10)]) is True


@pytest.mark.parametrize("goal, months, priorities", [
    (0, 3, [("deseo", 50)]),
    (1000, 0, [("deseo", 50)]),
    (1000, 3, []),
    (1000, 3, [("ahorro", 50)]),
    (1000, 3, [("deseo", 150)]),
    (1000, 3, [("deseo", 50), ("deseo", 20)]),
], ids=["zero_goal", "zero_months", "no_priorities", "cut_savings", "percentage_150", "repeated_category"])
def test_an_invalid_plan(data, goal, months, priorities):
    assert data.is_valid_plan(goal, months, priorities) is False


def test_plan_without_data(data):
    plan = data.savings_plan(2030, 12, 1000, 3, [("deseo", 50)])
    assert plan["status"] == "no_data"
    assert plan["base_months"] == 0
    assert round(plan["needed"], 2) == 333.33


def test_plan_with_two_months_of_data(data):
    # April looks at March and February (both have data) and January (it has none)
    plan = data.savings_plan(2026, 4, 1000, 3, [("deseo", 50), ("necesidad", 10)])
    assert plan["base_months"] == 2
    assert [r["category"] for r in plan["cuts"]] == ["deseo", "necesidad"]
    assert set(plan) == {"needed", "average", "gap", "remaining", "status", "extra", "base_months", "cuts"}
