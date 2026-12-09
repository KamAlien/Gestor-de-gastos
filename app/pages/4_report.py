"""Month summary: what came in, what went out, the 50/30/20 rule and the notices.
Nothing here is saved: Prolog computes it every time the page is opened."""
import datetime as dt
import pandas as pd
import altair as alt
import streamlit as st
import puente_prolog as pl
from config.screen.category_ui import chip, color
from config.screen.cards import apply_cards, card

apply_cards()

MONTHS = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
          "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
INK, MUTED, PALE, SLATE = "#0E1B2B", "#5A6B7B", "#D5DDE4", "#7C8FA3"


# ------------------------------------------------------------------ helpers
def money(n):
    """Format an amount as $1,234."""
    return f"${n:,.0f}"


def previous_month(y, m):
    """(year, month) of the month before."""
    return (y - 1, 12) if m == 1 else (y, m - 1)


def link(path, text):
    """page_link that does not break the page if the path is not in your menu."""
    try:
        st.page_link(path, label=text)
    except Exception:
        pass


def pill(text, good=None):
    """Small rounded label; good=True is green, False is red, None is gray."""
    bg, fg = {True: ("#DDF4EA", "#0A6B49"), False: ("#FCE6E4", "#A12720"), None: ("#E8EDF1", "#3F4F5F")}[good]
    return (f'<span style="display:inline-block;padding:3px 10px;border-radius:999px;background:{bg};'
            f'color:{fg};font-size:12px;font-weight:600;white-space:nowrap">{text}</span>')


st.markdown("<style>[class*='st-key-card_kpi_']{min-height:172px}</style>", unsafe_allow_html=True)


def kpi(title, value, pills):
    """Card with a big number and some pills under it."""
    with card(title, key=f"kpi_{title.replace(' ', '_').lower()}"):
        st.markdown(f'<div style="font-family:\'Space Grotesk\',sans-serif;font-size:34px;font-weight:700;'
                    f'color:{INK};line-height:1.1;margin-top:-6px">{value}</div>'
                    f'<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">{"".join(pills)}</div>',
                    unsafe_allow_html=True)


def bar(pct, col, height=12):
    """HTML progress bar (pct from 0 to 100)."""
    pct = max(0, min(100, pct))
    return (f'<div style="background:#E8EDF1;border-radius:999px;height:{height}px;overflow:hidden">'
            f'<div style="width:{pct}%;height:100%;background:{col};border-radius:999px"></div></div>')


def notice(text, kind):
    """Colored box with a message (kind: warn, ok or error)."""
    bg, fg = {"warn": ("#FCEBDD", "#7A3608"), "ok": ("#DDF4EA", "#0A6B49"), "error": ("#FCE6E4", "#A12720")}[kind]
    st.markdown(f'<div style="background:{bg};color:{fg};padding:12px 14px;border-radius:10px;'
                f'font-size:14px;line-height:1.5;margin-bottom:8px">{text}</div>', unsafe_allow_html=True)


# --------------------------------------------------------------- choose the month
today = dt.date.today()
options, y, m = [], today.year, today.month
for _ in range(12):
    options.append((y, m))
    y, m = previous_month(y, m)

top_left, top_right = st.columns([2, 1], vertical_alignment="bottom")
chosen = top_right.selectbox("Mes", options, format_func=lambda ym: f"{MONTHS[ym[1] - 1]} {ym[0]}", key="r_month")
year, month = chosen
prev_year, prev_month = previous_month(year, month)
prev_name = MONTHS[prev_month - 1].lower()

report = pl.monthly_report(year, month)
prev = pl.monthly_report(prev_year, prev_month)
user = pl.get_user()
user_name = user[0] if user else ""

top_left.title(f"{MONTHS[month - 1]} {year}")
greeting = f"Hola, {user_name}. " if user_name else ""
top_left.caption(f"{greeting}Llevas {money(report['expenses'])} gastados y {money(report['savings'])} ahorrados este mes.")

incomes, expenses, savings = report["incomes"], report["expenses"], report["savings"]
if incomes == 0 and expenses == 0:
    st.info("Todavía no hay movimientos en este mes. Registra algo en las páginas de Registro.")
    st.stop()

# ------------------------------------------------------------------ the 4 numbers
accounts = pl.savings_account(year, month)
accumulated = sum(c["balance"] for c in accounts)

income_diff = incomes - prev["incomes"]
income_pill = pill(f"{'+' if income_diff > 0 else ''}{money(income_diff)} vs {prev_name}" if income_diff else f"= {prev_name}",
                   True if income_diff > 0 else (False if income_diff < 0 else None))
if prev["expenses"]:
    expense_diff = (expenses - prev["expenses"]) * 100 / prev["expenses"]
    expense_pill = pill(f"{expense_diff:+.1f}% vs {prev_name}".replace("-", "−"), expense_diff <= 0)
else:
    expense_pill = pill("sin mes anterior")
savings_pct = savings * 100 / incomes if incomes else 0

k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi("Ingresos", money(incomes), [income_pill, pill(f"{pl.number_of_incomes(year, month)} ingresos")])
with k2:
    kpi("Gastos", money(expenses), [expense_pill, pill(f"{pl.number_of_expenses(year, month)} movimientos")])
with k3:
    kpi("Ahorro del mes", money(savings), [pill(f"{savings_pct:.0f}% del ingreso", savings_pct >= 0)])
with k4:
    kpi("Ahorro acumulado", money(accumulated), [pill(f"{len(accounts)} cuentas")])

# ------------------------------------------ where it went + incomes and expenses
col_left, col_right = st.columns([5, 7])

goals = {c: p for c, p in pl.category_goals().items() if p}
by_category = dict(report["by_category"])
unassigned = max(incomes - expenses - max(savings, 0), 0)
parts = [(c, v) for c, v in by_category.items() if v] + [("ahorro", max(savings, 0)), ("Sin asignar", unassigned)]
parts = [(c, v) for c, v in parts if v > 0]
colors = {c: (PALE if c == "Sin asignar" else color(c)) for c, _ in parts}

with col_left:
    with card("A dónde fue tu ingreso", f"{MONTHS[month - 1]} {year}, frente a la regla 50/30/20.", key="donut"):
        df = pd.DataFrame([{"concept": c, "amount": v} for c, v in parts])
        arc = (alt.Chart(df).mark_arc(innerRadius=62, outerRadius=96)
               .encode(theta=alt.Theta("amount:Q", stack=True),
                       color=alt.Color("concept:N", legend=None,
                                       scale=alt.Scale(domain=[c for c, _ in parts], range=[colors[c] for c, _ in parts])),
                       tooltip=["concept", alt.Tooltip("amount:Q", format=",.0f")]))
        center = (alt.Chart(pd.DataFrame({"t": [money(incomes)], "s": ["ingreso"]}))
                  .mark_text(fontSize=22, fontWeight="bold", color=INK, dy=-6).encode(text="t:N",
                                                                                     x=alt.value(105), y=alt.value(105)))
        sub = (alt.Chart(pd.DataFrame({"s": ["ingreso"]}))
               .mark_text(fontSize=12, color=MUTED, dy=14).encode(text="s:N", x=alt.value(105), y=alt.value(105)))
        st.altair_chart((arc + center + sub).properties(width=210, height=210)
                        .configure(background="transparent").configure_view(stroke=None), width="content")
        for c, v in parts:
            label = "Necesidades" if c == "necesidad" else ("Deseos" if c == "deseo" else c.capitalize())
            pct = v * 100 / incomes if incomes else 0
            goal_text = f'<div style="color:{MUTED};font-size:12px">meta {goals[c]}%</div>' if c in goals else ""
            st.markdown(f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:14px;padding:5px 0">'
                        f'<div style="display:flex;align-items:center;gap:8px"><span style="width:10px;height:10px;border-radius:3px;'
                        f'background:{colors[c]};flex:none"></span><div>{label}{goal_text}</div></div>'
                        f'<div style="text-align:right;white-space:nowrap"><strong>{money(v)}</strong>'
                        f'<div style="color:{MUTED};font-size:12px">{pct:.0f}%</div></div></div>',
                        unsafe_allow_html=True)

with col_right:
    with card("Ingresos y gastos", "Últimos seis meses.", key="bars"):
        points, y, m = [], year, month
        for _ in range(6):
            data = pl.monthly_report(y, m)
            for concept, value in (("Ingresos", data["incomes"]), ("Gastos", data["expenses"])):
                points.append({"month": MONTHS[m - 1][:3], "order": y * 12 + m, "concept": concept, "amount": value})
            y, m = previous_month(y, m)
        df_bars = pd.DataFrame(points).sort_values("order")
        order = list(dict.fromkeys(df_bars["month"]))
        bars = (alt.Chart(df_bars).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(x=alt.X("month:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
                        xOffset="concept:N", y=alt.Y("amount:Q", title=None),
                        color=alt.Color("concept:N", legend=alt.Legend(title=None, orient="top", direction="horizontal"),
                                        scale=alt.Scale(domain=["Ingresos", "Gastos"], range=[INK, SLATE])),
                        tooltip=["month", "concept", alt.Tooltip("amount:Q", format=",.0f")])
                .properties(height=300).configure(background="transparent").configure_view(stroke=None))
        st.altair_chart(bars, width="stretch")

# -------------------------------------------- 50/30/20 rule + latest expenses
rule_col, latest_col = st.columns([1, 2])

with rule_col:
    with card("Regla 50/30/20", "Lo gastado en cada grupo frente a su presupuesto.", key="rule"):
        segments = "".join(
            f'<div style="flex:{p};background:{color(c)};color:#fff;font-size:12px;font-weight:700;padding:7px 10px">{p}%</div>'
            for c, p in goals.items())
        st.markdown(f'<div style="display:flex;border-radius:10px;overflow:hidden;gap:2px">{segments}</div>',
                    unsafe_allow_html=True)
        for c, p in goals.items():
            real = savings if c == "ahorro" else by_category.get(c, 0)
            budget = incomes * p / 100
            left_over = budget - real
            real_pct = real * 100 / incomes if incomes else 0
            left_text = (f'<span style="color:{MUTED}">Quedan {money(left_over)}</span>' if left_over >= 0 else
                         f'<span style="color:#A12720;font-weight:600">Te pasaste {money(-left_over)}</span>')
            if c == "ahorro" and left_over > 0:
                left_text = f'<span style="color:{MUTED}">Faltan {money(left_over)} para tu meta</span>'
            st.markdown(
                f'<div style="margin-top:10px"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px">'
                f'<span>{chip(c)} <span style="color:{MUTED};font-size:13px">{real_pct:.0f}% del ingreso</span></span>'
                f'<span style="font-size:14px"><strong>{money(real)}</strong> de {money(budget)}</span></div>'
                f'<div style="margin:8px 0 4px">{bar(real * 100 / budget if budget else 0, color(c))}</div>'
                f'<div style="font-size:13px">{left_text}</div></div>', unsafe_allow_html=True)

with latest_col:
    with card("Últimos gastos", key="latest"):
        link("pages/1_expenses.py", "Registrar gasto")
        rows = pl.recent_expenses(5)
        if not rows:
            st.info("Todavía no hay gastos.")
        else:
            WIDTHS = [1, 2.4, 1.8, 1.2]
            for cc, t in zip(st.columns(WIDTHS), ["Fecha", "Descripción", "Categoría", "Monto"]):
                cc.caption(t)
            for e in rows:
                cc = st.columns(WIDTHS, vertical_alignment="center")
                cc[0].write(f"{e['day']} {MONTHS[e['month'] - 1][:3].lower()}")
                cc[1].write(e["description"])
                cc[2].markdown(chip(e["category"]), unsafe_allow_html=True)
                cc[3].write(money(e["amount"]))

    with card("Avisos", key="notices"):
        any_notice = False
        pending = pl.pending_expenses(year, month)
        if pending:
            any_notice = True
            notice(f"{pending} gasto{'s' if pending > 1 else ''} no se pudo clasificar solo. Elige su categoría en la página de Gastos.", "warn")
        for c, p in goals.items():
            if c != "ahorro" and incomes and by_category.get(c, 0) > incomes * p / 100:
                any_notice = True
                notice(f"Superaste tu presupuesto de {c} en {money(by_category[c] - incomes * p / 100)}.", "error")
        comparison = pl.compare(year, month).get("expenses")
        if comparison:
            any_notice = True
            notice(comparison["message"], "ok" if comparison["difference"] <= 0 else "warn")
        if not any_notice:
            st.caption("Sin avisos por ahora.")

    with card("Cuentas de ahorro", key="accounts"):
        link("pages/8_savings_accounts.py", "Ver cuentas")
        if not accounts:
            st.caption("Todavía no tienes cuentas de ahorro.")
        for acc in accounts:
            c1, c2 = st.columns([2, 1])
            c1.write(acc["name"])
            c2.markdown(f"<div style='text-align:right'>{money(acc['balance'])}</div>", unsafe_allow_html=True)
