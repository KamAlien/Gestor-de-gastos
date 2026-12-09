"""Bridge between Streamlit and Prolog (Janus). The pages only talk to Prolog through this module."""
from pathlib import Path
import json
import janus_swi as janus
import re
import unicodedata

ROOT = Path(__file__).resolve().parent.parent
PROLOG_FILE = ROOT /"prolog" / "main.pl"
ROOT
_loaded = False

STOP_WORDS = {
    "me", "mi", "mis", "tu", "tus", "su", "sus", "el", "la", "los", "las", "un", "una", "unos", "unas",
    "de", "del", "al", "en", "y", "o", "u", "con", "sin", "por", "para", "que", "se", "lo", "le", "les",
    "nos", "te", "fui", "fue", "voy", "van", "ido", "hoy", "ayer", "mas", "muy", "pero", "como", "cuando",
    "compre", "pague", "gaste", "comi", "tome", "saque", "puse", "hice", "dia", "hubo", "tuve", "tengo",
}
DATA_FILES  = [
    ("categories.pl", "Categorías", ["categories(_, _, _)"]),
    ("expenses.pl", "Gastos", ["expenses(_, _, _, _, _, _, _)"]),
    ("incomes.pl", "Ingresos", ["incomes(_, _, _, _, _, _)"]),
    ("savings_accounts.pl", "Cuentas de ahorro", ["savings_account(_, _, _, _)"]),
    ("savings_percents.pl", "Historial de porcentajes", ["savings_account_percent(_, _, _, _, _, _)"]),
    ("transfers.pl", "Transferencias", ["transfer_money(_, _, _, _, _, _, _, _)"]),
    ("savings_adjustments.pl", "Ajustes de ahorro", ["savings_adjustments(_, _, _, _)"]),
    ("classification.pl", "Reglas del clasificador", ["text_rule(W, C), \\+ learned_rule(W, C, _, _, _)",
                                                       "context_exception(_, _, _)",
                                                       "general_description_category(_, _)"]),
    ("learned_rules.pl", "Reglas aprendidas", ["learned_rule(_, _, _, _, _)"]),
    ("user.pl", "Usuario", ["user(_, _, _)"]),
]

def start():
    """Load Prolog and data files from data/ once."""
    global _loaded
    if _loaded:
        return 
    janus.consult(str(PROLOG_FILE))
    query_one("load_all_data")
    _loaded = True


def save_everything():
    """Save all data loaded in Prolog to disk."""
    return query_one("save_all_data") is not None

def reload_everything():
    """Reload all data from the data files into Prolog."""
    return query_one("load_all_data") is not None


def atom(text):
    """necesidad -> 'necesidad' (atom between single quotes)"""
    return "'" + str(text).replace("\\", "\\\\").replace("'", "\\'") + "'"

def string(text):
    """Format text as a double-quoted Prolog string."""
    return json.dumps(str(text), ensure_ascii=False)

def query_one(goal):
    """Return a dict with the variables if the goal succeeds, None if it fails."""
    r = janus.query_once(goal)
    return r if r.get("truth") else None

def get_all_results(goal):
    """Return the list of all solutions (each one is a dict)."""
    return [dict(s) for s in janus.query(goal)]


# REPORTS
def total_incomes(year, month):
    """Total income of the month (0 if Prolog fails)."""
    r = query_one("total_incomes(%d, %d, T)" %(year, month))
    return r["T"] if r else 0

def total_expenses(year, month):
    """Total spent in the month (0 if Prolog fails)."""
    r = query_one("total_expenses(%d, %d, T)" % (year, month))
    return r["T"] if r else 0

def monthly_savings(year, month):
    """Savings of the month: incomes minus expenses (0 if Prolog fails)."""
    r = query_one("total_month_saving(%d, %d, T)" % (year, month))
    return r["T"] if r else 0

def expense_by_category(category, year, month):
    """Total spent in the month on one category (0 if Prolog fails)."""
    r = query_one("expense_by_category(%s, %d, %d, T)" % (atom(category), year, month))
    return r["T"] if r else 0

def monthly_report(year, month):
    """Everything the Summary screen needs in a single dictionary."""
    return {
        "incomes": total_incomes(year, month),
        "expenses": total_expenses(year, month),
        "savings": monthly_savings(year, month),
        "by_category": {c: expense_by_category(c, year, month) for c in expense_categories()}
            }

def compare(year, month):
    """Differences from the previous month (+ Prolog message)."""
    result = {}
    for key, pred in (("expenses", "compare_expenses"), ("incomes", "compare_income"), ("savings", "compare_savings")):
        r = query_one("%s(%d, %d, R, M)" % (pred, year, month))
        result[key] = {"difference": r["R"], "message": r["M"]} if r else None
    return result

def expense_categories():
    """Categories Prolog accepts for an expense (the same ones valid_expenses checks)."""
    return [r["C"] for r in get_all_results("expenses_type(C)")]

def income_type():
    """Income types Prolog accepts (salario, ingreso_extra)."""
    return [r["T"] for r in get_all_results("income_type(T)")]

def classify(description, description_general):
    """Category suggested by the classifier, or 'pendiente' if it is not sure."""
    r = query_one("suggest_category(%s, %s, C)" % (string(description), string(description_general)))
    return r["C"] if r else "pendiente"

# EXPENSES AND INCOMES
def register_expense(year, month, day, description, amount, category, description_general):
    """Validate and save. True if Prolog accepted it; False if it rejected it (nothing changes)."""
    goal = "register_expenses(%d, %d, %d, %s, %d, %s, %s)" % ( year, month, day, string(description), amount, atom(category), string(description_general))
    return query_one(goal) is not None

def register_incomes(year, month, day, description, amount, income_type):
    """True if Prolog accepted it (it passed validation), False if it rejected it."""
    goal = "register_incomes(%d, %d, %d, %s, %d, %s)" % ( year, month, day, string(description), amount, atom(income_type))
    return query_one(goal) is not None

def monthly_expenses(year, month):
    """Return the month's expenses, newest first. Each item is a dictionary."""
    rows = get_all_results("expenses(%d, %d, D, Desc, A, C, G)" % (year, month))
    expenses = [{"year": year, "month": month, "day": f["D"], "description": f["Desc"],
                 "amount": f["A"], "category": f["C"], "general_description": f["G"]} for f in rows]
    return sorted(expenses, key= lambda e: e["day"], reverse=True)

def delete_expense(e):
    """Delete an expense (the dictionary returned by monthly_expenses). True if it existed."""
    goal = "delete_expenses(%d, %d, %d, %s, %d, %s, %s)" % (
        e["year"], e["month"], e["day"], string(e["description"]), e["amount"], atom(e["category"]), string(e["general_description"]))
    return query_one(goal) is not None

def monthly_incomes(year, month):
    """List of the month's incomes (newest first). Each one is a dictionary."""
    rows = get_all_results("incomes(%d, %d, D, Desc, A, T)" % (year, month))
    incomes = [{"year": year, "month": month, "day": f["D"],
                "description": f["Desc"], "amount": f["A"], "type": f["T"]} for f in rows]
    return sorted(incomes, key=lambda i :i["day"], reverse=True)

def delete_income(i):
    """Delete an income (the dictionary returned by monthly_incomes). True if it existed."""
    goal = "delete_income(%d, %d, %d, %s, %d, %s)" % (
        i["year"], i["month"], i["day"], string(i["description"]), i["amount"], atom(i["type"]))
    return query_one(goal) is not None

def number_of_incomes(year, month):
    """How many incomes were registered in the month."""
    return len(get_all_results("incomes(%d, %d, _, _, _, _)" % (year, month)))

def number_of_expenses(year, month):
    """How many expenses were registered in the month."""
    return len(get_all_results("expenses(%d, %d, _, _, _, _, _)" % (year, month)))

def pending_expenses(year, month):
    """How many expenses in the month remain unclassified."""
    return len(get_all_results("expenses(%d, %d, _, _, _, pendiente, _)" % (year, month)))

def recent_expenses(n=5):
    """The n most recent expenses from any month."""
    rows = get_all_results("expenses(Y, M, D, Desc, A, C, G)")
    rows.sort(key=lambda f: (f["Y"], f["M"], f["D"]), reverse=True)
    return [{"year": f["Y"], "month": f["M"], "day": f["D"],
             "description": f["Desc"], "amount": f["A"], "category": f["C"],
             "general_description": f["G"]} for f in rows[:n]]

def expenses_by_day(year, month):
    """{day: total spent that day} for the month."""
    by_day = {}
    for e in monthly_expenses(year, month):
        by_day[e["day"]] = by_day.get(e["day"], 0) + e["amount"]
    return by_day

def monthly_summary(year, month, how_many = 12):
    """Incomes, expenses and savings of `how_many` months, ending at (year, month), oldest first."""
    months = []
    a, m = year, month
    for _ in range(how_many):
        months.append((a, m))
        m -= 1
        if m == 0:
            a, m = a - 1, 12
    return [{"year": a, "month": m , "incomes": total_incomes(a, m), "expenses": total_expenses(a, m), "savings": monthly_savings(a, m)}
            for a, m in reversed(months)]

# USER
def get_user():
    """(name, age, email) or None if there is no user yet."""
    r = query_one("user(N, A, E)")
    return (r["N"], r["A"], r["E"]) if r else None

def save_user(name, age, email):
    """Create the user if it does not exist; if it does, update it. True if Prolog accepted it."""
    op = "update_user" if get_user() else "create_user"
    return query_one("%s(%s, %d, %s)" % (op, string(name), age, string(email))) is not None

# CATEGORIES
def category_goals():
    """"Return {category: target percentage} from categories/3 (necesidad: 50, deseo: 30, ahorro: 20, ...)."""
    return {r["C"]: r["P"] for r in get_all_results("categories(C, _, P)")}

def category_percentage(category, year, month):
    """% of the income spent on that category (0 if there are no incomes)."""
    r = query_one("spending_percentage_by_category(%s, %d, %d, P)" % (atom(category), year, month))
    return r["P"] if r else 0

def total_spending_percentage(anio, mes):
    """% of the income spent in the month in total (0 if there are no incomes)."""
    r = query_one("total_spending_percentage(%d, %d, P)" % (anio, mes))
    return r["P"] if r else 0

def savings_percentage(year, month):
    """% of the income saved in the month (0 if there are no incomes)."""
    r = query_one("savings_percentage(%d, %d, P)" % (year, month))
    return r["P"] if r else 0

def all_categories():
    """Every category that exists right now (user-created ones too), including ahorro and pendiente."""
    return [r["C"] for r in get_all_results("categories(C, _, _)")]

def category_details():
    """[{'name', 'description', 'percentage'}] of every category (names not repeated)."""
    seen, output = set(), []
    for r in get_all_results("categories(C, D, P)"):
        name = str(r["C"])
        if name in seen:
            continue
        seen.add(name)
        output.append({"name": name, "description": str(r["D"]), "percentage": r["P"]})
    return output

def category_usage(name):
    """How many expenses and savings accounts use the category."""
    expenses = len(get_all_results("expenses(_, _, _, _, _, %s, _)" % atom(name)))
    accounts = len(get_all_results("savings_account(%s, _, _, _)" % atom(name)))
    return {"expenses": expenses, "accounts": accounts}

def create_category(name, description):
    """Create a category with 0%. True if Prolog accepted it."""
    return query_one("register_categories(%s, %s)" % (atom(name), string(description))) is not None

def rename_category(old, new, description):
    """Rename a category (and everything that uses it). True if Prolog accepted it."""
    return query_one("update_categories(%s, %s, %s)" % (atom(old), atom(new), string(description))) is not None

def delete_category(name):
    """Delete a category that is at 0% and not in use. True if Prolog accepted it."""
    return query_one("delete_categories(%s)" % atom(name)) is not None

def change_percentages(changes):
    """changes: {category: new percentage}."""
    items = ", ".join("%s-%g" % (atom(c), float(p)) for c, p in changes.items())
    return query_one("change_percents_categories([%s])" % items) is not None

# CLASSIFIER RULES
def _strip_accents(text):
    """Remove accents: canción -> cancion."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")

def rule_words(text):
    """Words of a description that are useful as a rule (lowercase, not repeated, at least 3 letters)."""
    seen = []
    for p in re.findall(r"[^\W\d_]{2,}", str(text).lower()):
        if _strip_accents(p) in STOP_WORDS or p in seen:
            continue
        seen.append(p)
    return seen

def classifier_rules():
    """Learned rules (newest first) and then the base ones. origin: 'learned' or 'base'."""
    output = []
    learned = get_all_results("learned_rule(W, C, Y, M, D)")
    for r in sorted(learned, key=lambda r:(r["Y"], r["M"], r["D"]), reverse=True):
        output.append({"word": str(r["W"]),
                       "category": str(r["C"]),
                       "origin": "learned",
                       "date": "%02d/%02d/%d" % (r["D"], r["M"], r["Y"])})
    seen = set()
    for r in get_all_results("classification_rule(W, C, base)"):
        key = (str(r["W"]), str(r["C"]))
        if key in seen:
            continue
        seen.add(key)
        output.append({"word": key[0], "category": key[1], "origin":"base", "date":""})
    return output

def learn_rule(word, category, year, month, day):
    """Teach the classifier that `word` means `category`. True if Prolog accepted the rule."""
    goal = "learn_rule(%s, %s, %d, %d, %d)" % (string(word), atom(category), year, month, day)
    return query_one(goal) is not None

def forget_rule(word, category):
    """Forget a learned rule. True if it existed."""
    return query_one("forget_rule(%s, %s)" % (string(word), atom(category))) is not None

# SAVINGS ACCOUNTS
def _account_name(category, subname):
    """Name shown for an account: 'Cuenta global' or 'category · subname'."""
    return "Cuenta global" if str(category) == "global" else "%s · %s" %(category, subname)

def savings_account(year, month):
    """Balance of each savings account up to that month: [{'name', 'balance'}]."""
    accounts = []
    for c in get_all_results("savings_account(C, S, _, _)"):
        r = query_one("savings_account_balance(%s, %s, %d, %d, B)" % (atom(c["C"]), string(c["S"]), year, month))
        name = "Ahorro global" if c["C"] == "global" else "%s · %s" % (str(c["C"]).capitalize(), c["S"])
        accounts.append({"name": name, "balance": r["B"] if r else 0})
    return accounts

def accumulated_savings(year, month):
    """Sum of the balances of all savings accounts up to that month."""
    return sum(c["balance"] for c in savings_account(year, month))

def savings_accounts_detail(year, month):
    """Every account with its data and balance. The global account goes first."""
    accounts = []
    for c in get_all_results("savings_account(C, S, D, P)"):
        r = query_one("savings_account_balance(%s, %s, %d, %d, B)" % (atom(c["C"]), string(c["S"]), year, month))
        accounts.append({"category": str(c["C"]),
                         "subname": str(c["S"]),
                         "name": _account_name(c["C"], c["S"]),
                         "description": str(c["D"]),
                         "percentage": c["P"],
                         "balance": r["B"] if r else 0,
                         "is_global": str(c["C"]) == "global"})
    return sorted(accounts, key = lambda c : (not c["is_global"], c["name"]))

def balance_history(year, month, how_many = 6):
    """Balance of each account at the end of each of the last `how_many` months."""
    months = []
    y, m = year, month
    for _ in range(how_many):
        months.append((y, m))
        m -=1
        if m == 0:
            y, m = y - 1, 12
    rows = []
    for y, m in reversed(months):
        for c in savings_accounts_detail(y, m):
            rows.append({"month": "%02d/%d" % (m, y), "account": c["name"], "balance": c["balance"]})
    return rows

def savings_movements():
    """Transfers, adjustments and percentage changes, newest first. type: transfer | adjustment | percentages."""
    mov = []
    for t in get_all_results("transfer_money(Y, M, D, CO, SO, CD, SD, A)"):
        mov.append({"type": "transfer", "date": (t["Y"], t["M"], t["D"]), "amount": t["A"],
                    "detail": "%s → %s" % (_account_name(t["CO"], t["SO"]), _account_name(t["CD"], t["SD"]))})
    for a in get_all_results("savings_adjustments(Y, M, D, A)"):
        mov.append({"type": "adjustment", "date": (a["Y"], a["M"], a["D"]), "amount": a["A"], "detail": "Ajuste manual"})
    by_date = {}
    for p in get_all_results("savings_account_percent(Y, M, D, C, S, P)"):
        by_date.setdefault((p["Y"], p["M"], p["D"]), []).append("%s %g%%" % (_account_name(p["C"], p["S"]), p["P"]))
    for date, parts in by_date.items():
        mov.append({"type": "percentages", "date": date, "amount":None, "detail": " · ".join(parts)})
    return sorted(mov, key=lambda x: x["date"], reverse=True)

def create_savings_account(year, month, day, category, name, description, percentage):
    """Create a savings account with a share of the monthly savings. True if Prolog accepted it."""
    goal = "register_saving_account(%d, %d, %d, %s, %s, %s, %g)" % (
        year, month, day,
        atom(category),
        string(name),
        string(description),
        float(percentage))
    return query_one(goal) is not None

def delete_savings_account(year, month, day, category, name):
    """Delete a savings account (only possible with balance 0). True if Prolog accepted it."""
    goal = "delete_saving_account(%d, %d, %d, %s, %s)" % (
        year, month, day,
        atom(category), string(name))
    return query_one(goal) is not None

def transfer_funds(year, month, day, source , destination, amount):
    """source / target: (category, subname) of each account."""
    goal = "create_transfer(%d, %d, %d, %s, %s, %s, %s, %g)" % (
        year, month, day,
        atom(source[0]), string(source[1]),
        atom(destination[0]), string(destination[1]),
        float(amount))
    return query_one(goal) is not None

def adjust_savings(year,  month, day, amount):
    """Register a manual adjustment (+ or -) of the savings. True if Prolog accepted it."""
    return query_one("register_change_saving(%d, %d, %d, %s)" % (year,  month, day, amount)) is not None

def delete_savings_adjustment(year,  month, day, amount):
    """Delete a manual adjustment. The amount must be written exactly as it was registered (50 is not 50.0)."""
    return query_one("delete_change(%d, %d, %d, %s)" % (year,  month, day, amount)) is not None

# ALERTS AND DATA FILES
def alerts(year, month, types = None):
    """Alerts of the month [{'level', 'code', 'message'}], errors first. `types` keeps only those alert codes."""
    rows = get_all_results("alert(%d, %d, N, _C0, M), term_to_atom(_C0, C)" % (year, month))
    order = {"error": 0, "warn": 1}
    alerts = [{"level": str(f["N"]), "code": str(f["C"]), "message": f["M"]} for f in rows]
    if types:
        alerts = [a for a in alerts if a["code"].split("(")[0] in types]
    return sorted(alerts, key=lambda a: order.get(a["level"], 2))

def data_status():
    """For each data file: how many rows Prolog holds and whether the file exists in data/."""
    output = []
    for file, what, goals in DATA_FILES:
        rows = sum(len(get_all_results(g)) for g in goals)
        output.append({"file": file, "what": what, "rows": rows, "saved": (ROOT/"data"/file).exists()})
    return output

# SAVINGS PLAN
def _priorities_to_prolog(priorities):
    return "[" + "," .join("%s-%s" % (atom(c), repr(float(p))) for c, p in priorities) + "]"

def duration_in_months(years, months):
    """Years + months as a total number of months (None if the duration is empty or invalid)."""
    r = query_one("plan_duration_months(%d, %d, Total)" % (years, months))
    return r["Total"] if r else None

def is_valid_plan(goal_amount, months, priorities):
    """True if Prolog accepts the goal amount, the duration and the cut priorities."""
    goal = "valid_savings_plan(%s, %d, %s)" % (repr(float(goal_amount)), months, _priorities_to_prolog(priorities))
    return query_one(goal) is not None

def savings_plan(year, month, goal_amount, months, priorities):
    """Plan to reach the goal: amounts, status and the cuts per category. None if Prolog cannot compute it."""
    args = "%d, %d, %s, %d, %s" % (year, month, repr(float(goal_amount)), months, _priorities_to_prolog(priorities))
    r = query_one("savings_plan(%s, Needed, Average, Gap, Remaining, Status, Extra)" % args)
    if r is None:
        return None
    base = query_one("savings_plan_window_size(%d, %d, Size)" % (year, month))
    cuts = []
    for f in get_all_results("savings_plan_cut(%s, Cat, Spent, Cut, Available)" % args):
        cuts.append({"category": str(f["Cat"]), "spent": f["Spent"], "cut": f["Cut"], "maximum": f["Available"], "new": f["Spent"] - f["Cut"]})
    return {"needed": r["Needed"], "average": r["Average"], "gap": r["Gap"], "remaining": r["Remaining"], "status": str(r["Status"]), "extra": r["Extra"], "base_months": base["Size"] if base else 0,
            "cuts": cuts}