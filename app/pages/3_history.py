"""History page: your expenses by year, by month and by day."""
import calendar
import datetime as dt
import altair as alt
import pandas as pd
import streamlit as st
import puente_prolog as pl
from config.screen.category_ui import chip, color
from config.screen.cards import apply_cards, card

apply_cards()

MONTHS = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
SHORT = [m[:3] for m in MONTHS]
WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
INITIALS = ["L", "M", "X", "J", "V", "S", "D"]
VIEWS = ["Año", "Mes", "Día"]
BLUE, ORANGE, GREEN, DARK = "#2F4BDB", "#E8833A", "#0E9F6E", "#0F1C2E"
# spending level of a day -> (background, text)
LEVELS = [("#F1F5F9", "#64748B"), ("#DDE4FA", "#1E2F8A"), ("#B8C4F4", "#1E2F8A"), ("#7A8DEA", "#FFFFFF"), (BLUE, "#FFFFFF")]

today = dt.date.today()


def money(n):
    """Format an amount as $1,234 (negative: -$1,234)."""
    return f"-${abs(n):,.0f}" if n < 0 else f"${n:,.0f}"


# ---------------------------------------------------------------- state
st.session_state.setdefault("h_year", today.year)

header, year_filter = st.columns([5, 1], vertical_alignment="top")
with header:
    st.title("Historial")
    st.caption("Revisa tus gastos por año, por mes y por día.")
year = int(year_filter.selectbox("Año", list(range(2020, today.year + 2)), key="h_year"))

summary = pl.monthly_summary(year, 12, 12)                       # the 12 months of the year
months_with_data = [r["month"] for r in summary if r["expenses"] or r["incomes"]]
st.session_state.setdefault("h_month", months_with_data[-1] if months_with_data else today.month)
month = int(st.session_state["h_month"])

view = st.segmented_control("Vista", VIEWS, default="Mes", key="h_view", label_visibility="collapsed") or "Mes"

month_expenses = pl.monthly_expenses(year, month)
by_day = {}
for e in month_expenses:
    by_day[e["day"]] = by_day.get(e["day"], 0) + e["amount"]
if st.session_state.get("h_day_for") != (year, month):           # when the month changes, pick the last day with expenses
    st.session_state["h_day_for"] = (year, month)
    st.session_state["h_day"] = max(by_day) if by_day else None
day = st.session_state.get("h_day")


def pick_month(n):
    """Callback: choose the month shown."""
    st.session_state["h_month"] = n


def pick_day(d):
    """Callback: choose the day shown."""
    st.session_state["h_day"] = d


# ---------------------------------------------------------------- pieces
def month_selector():
    """A row of 12 buttons; the chosen month is dark."""
    with st.container(key="h_months"):
        for n, col in enumerate(st.columns(12, gap="small"), start=1):
            col.button(SHORT[n - 1], key=f"h_month_{n}", on_click=pick_month, args=(n,), width="stretch",
                       type="primary" if n == month else "secondary",
                       disabled=(n not in months_with_data and n != month))


def year_card():
    """Card with the bars of what was spent each month of the year."""
    with card(f"{year} de un vistazo", "Lo gastado cada mes. El mes elegido va en naranja.", key="h_year_card"):
        df = pd.DataFrame({"Mes": SHORT, "Gastos": [r["expenses"] for r in summary],
                           "Elegido": [n == month for n in range(1, 13)]})
        base = alt.Chart(df).encode(x=alt.X("Mes:N", sort=SHORT, title=None, axis=alt.Axis(labelAngle=0)))
        bars = base.mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=24).encode(
            y=alt.Y("Gastos:Q", title=None),
            color=alt.condition(alt.datum.Elegido, alt.value(ORANGE), alt.value(BLUE)),
            tooltip=["Mes", alt.Tooltip("Gastos:Q", format="$,.0f")])
        line = base.transform_filter(alt.datum.Gastos > 0).mark_line(
            color=GREEN, strokeWidth=2.5, point=alt.OverlayMarkDef(color=GREEN, fill="white", size=45)).encode(y="Gastos:Q")
        values = base.transform_filter(alt.datum.Gastos > 0).mark_text(dy=-12, fontSize=11, color="#0F172A").encode(
            y="Gastos:Q", text=alt.Text("Gastos:Q", format=",.0f"))
        st.altair_chart((bars + line + values).properties(height=300), width="stretch")
        if months_with_data:
            st.caption(f"Meses con datos: {MONTHS[months_with_data[0] - 1].lower()} a {MONTHS[months_with_data[-1] - 1].lower()}. Pulsa un mes para ver sus días.")
        else:
            st.caption("Todavía no hay movimientos en este año.")
        month_selector()


CSS_GENERAL = """
<style>
.st-key-h_calendar button { min-height: 50px; padding: 2px; line-height: 1.15; border-radius: 10px !important;
    border: 1px solid transparent !important; box-shadow: none; }
.st-key-h_calendar button p { font-size: 13px; margin: 0; white-space: pre-line; text-align: center; }
.st-key-h_calendar [data-testid="stVerticalBlock"], .st-key-h_calendar [data-testid="stHorizontalBlock"] { gap: 6px; }
.st-key-h_months button { min-height: 32px; padding: 0; border-radius: 8px !important; }
.st-key-h_months button p { font-size: 11px; white-space: nowrap; overflow: visible; }
.st-key-h_months [data-testid="stHorizontalBlock"] { gap: 4px; }
.hist-table th, .hist-table td { border: none !important; padding: 8px 8px; }
.hist-table tbody tr, .hist-table tfoot tr { border-bottom: 1px solid #EEF2F6; }
</style>
"""
st.markdown(CSS_GENERAL, unsafe_allow_html=True)


def calendar_css(level_of):
    """Paint each cell according to how much was spent that day."""
    rules = []
    for d, level in level_of.items():
        background, text = LEVELS[level]
        border = f"box-shadow: 0 0 0 3px {DARK};" if d == day else ""
        rules.append(f".st-key-h_day_{d} button {{ background: {background} !important; color: {text} !important; {border} }}"
                     f".st-key-h_day_{d} button p {{ color: {text} !important; }}")
    st.markdown("<style>" + "".join(rules) + "</style>", unsafe_allow_html=True)


def calendar_card(with_month_selector=False):
    """Card with the month calendar; each day is colored by how much was spent."""
    with card(f"{MONTHS[month - 1]} {year}", "Cada casilla es un día; el color indica cuánto gastaste. Pulsa un día para ver el detalle.", key="h_calendar_card"):
        if with_month_selector:
            month_selector()
        st.markdown(f'<span style="background:#EDF1F4;color:#334155;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:600">'
                    f'{len(by_day)} días con datos</span>', unsafe_allow_html=True)
        with st.container(key="h_calendar"):
            for col, initial in zip(st.columns(7, gap="small"), INITIALS):
                col.markdown(f"<div style='text-align:center;font-size:12px;color:#64748B;font-weight:600'>{initial}</div>", unsafe_allow_html=True)
            for week in calendar.Calendar(firstweekday=0).monthdayscalendar(year, month):
                for col, d in zip(st.columns(7, gap="small"), week):
                    if d == 0:
                        continue
                    amount = by_day.get(d, 0)
                    text = f"{d}\n${amount:,.0f}" if amount else f"{d}"
                    col.button(text, key=f"h_day_{d}", on_click=pick_day, args=(d,), width="stretch")
        legend = "".join(f'<span style="display:inline-block;width:18px;height:14px;border-radius:4px;background:{f};margin:0 3px"></span>' for f, _ in LEVELS[1:])
        st.markdown(f'<div style="font-size:12px;color:#64748B;margin-top:6px">Menos {legend} Más gasto</div>', unsafe_allow_html=True)


def day_card():
    """Card with the detail of the chosen day."""
    if day is None:
        with card("Detalle del día", "Elige un día del calendario.", key="h_day_card"):
            st.info("Este mes no tiene gastos.")
        return
    date = dt.date(year, month, day)
    expenses = [e for e in month_expenses if e["day"] == day]
    with card(f"{WEEKDAYS[date.weekday()].capitalize()} {day} de {MONTHS[month - 1].lower()}", "Qué gastaste ese día, por categoría.", key="h_day_card"):
        if not expenses:
            st.info("No hay gastos ese día.")
            return
        rows = "".join(f"<tr><td>{e['description']}</td><td>{e['general_description']}</td><td>{chip(e['category'])}</td>"
                       f"<td style='text-align:right'>{money(e['amount'])}</td></tr>" for e in expenses)
        total = sum(e["amount"] for e in expenses)
        st.markdown(f"""
        <table class="hist-table" style="width:100%;border-collapse:collapse;font-size:14px">
          <thead><tr style="color:#64748B;font-size:13px;text-align:left">
            <th style="padding:6px 8px">Descripción</th><th>General</th><th>Categoría</th><th style="text-align:right">Monto</th></tr></thead>
          <tbody>{rows}</tbody>
          <tfoot><tr style="border-top:1px solid #E2E8F0"><td colspan="3" style="padding:10px 8px;color:#64748B">Total del día</td>
            <td style="text-align:right;font-weight:700">{money(total)}</td></tr></tfoot>
        </table>""", unsafe_allow_html=True)


def category_bars(by_category):
    """Return (total, HTML) with one bar per category."""
    total = sum(by_category.values())
    html = ""
    for cat, amount in sorted(by_category.items(), key=lambda x: -x[1]):
        if amount <= 0:
            continue
        pct = 100 * amount / total
        html += (f'<div style="margin:14px 0 4px;display:flex;justify-content:space-between;align-items:center">{chip(cat)}'
                 f'<span><b>{money(amount)}</b> <span style="color:#64748B">{pct:.0f}%</span></span></div>'
                 f'<div style="background:#E8ECF4;border-radius:999px;height:10px"><div style="width:{pct:.1f}%;background:{color(cat)};'
                 f'border-radius:999px;height:10px"></div></div>')
    return total, html


def category_card(title, by_category, key):
    """Card with the spending split by category."""
    total, html = category_bars(by_category)
    with card(title, f"Total gastado: {money(total)}", key=key):
        if html:
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.info("No hay gastos para mostrar.")


def table_card():
    """Card with the table of incomes, expenses and savings month by month."""
    with card("Mes a mes", f"Ingresos, gastos y ahorro de {year}.", key="h_table_card"):
        if not months_with_data:
            st.info("Todavía no hay movimientos en este año.")
            return
        df = pd.DataFrame([{"Mes": MONTHS[r["month"] - 1], "Ingresos": money(r["incomes"]),
                            "Gastos": money(r["expenses"]), "Ahorro": money(r["savings"])}
                           for r in summary if r["incomes"] or r["expenses"]])
        st.dataframe(df.iloc[::-1], hide_index=True, width="stretch")


# ---------------------------------------------------------------- the three views
if view != "Año":
    biggest = max(by_day.values()) if by_day else 0
    calendar_css({d: (0 if by_day.get(d, 0) <= 0 else min(4, 1 + int(3.999 * by_day[d] / biggest)))
                  for d in range(1, calendar.monthrange(year, month)[1] + 1)})

if view == "Año":
    left, right = st.columns(2, gap="large")
    with left:
        year_card()
    with right:
        table_card()
    year_totals = {}
    for r in summary:
        if r["expenses"]:
            for cat, amount in pl.monthly_report(year, r["month"])["by_category"].items():
                year_totals[cat] = year_totals.get(cat, 0) + amount
    category_card(f"Por categoría en {year}", year_totals, "h_cat_year")

elif view == "Mes":
    left, right = st.columns(2, gap="large")
    with left:
        year_card()
    with right:
        calendar_card()
    left, right = st.columns(2, gap="large")
    with left:
        day_card()
    with right:
        category_card(f"Por categoría en {MONTHS[month - 1].lower()}", pl.monthly_report(year, month)["by_category"], "h_cat_month")

else:
    left, right = st.columns(2, gap="large")
    with left:
        calendar_card(with_month_selector=True)
    with right:
        day_card()
