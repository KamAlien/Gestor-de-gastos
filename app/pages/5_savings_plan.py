"""Savings plan page: how much you want to save, in how long, and where the money can be cut from."""
import datetime as dt
import pandas as pd
import streamlit as st
import puente_prolog as pl
from config.screen.cards import apply_cards, card

apply_cards()

today = dt.date.today()

def money(n):
    """Format an amount as $1,234.56 (negative: -$1,234.56)."""
    return f"-${abs(n):,.2f}" if n < 0 else f"${n:,.2f}"

def box(text, level):
    """Colored box with a message (level: ok, warn, error or info)."""
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[level]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{text}</div>', unsafe_allow_html=True)

def duration_text(total):
    """34 months -> '2 años y 10 meses'."""
    years, months = divmod(int(total), 12)
    partes = []
    if years:
        partes.append(f"{years} año" + ("s" if years !=  1 else ""))
    if months:
        partes.append(f"{months} mes" + ("es" if months != 1 else ""))
    return " y ".join(partes) or "0 meses"

categories = pl.expense_categories()


def initial_order():
    """Expense categories with a budget, from the lowest to the highest percentage (the most expendable first).
    The first one can be cut up to 50 %, the others up to 10 %."""
    details = {c["name"]: c["percentage"] for c in pl.category_details()}
    names = [n for n in categories if details.get(n, 0) > 0]
    names.sort(key=lambda n: details[n])
    return [(n, 50 if i == 0 else 10) for i, n in enumerate(names)]


if "plan_order" not in st.session_state:
    initial = initial_order()
    st.session_state.plan_order = [n for n, _ in initial]
    for n, p in initial:
        st.session_state.setdefault(f"plan_max_{n}", p)
st.session_state.plan_order = [c for c in st.session_state.plan_order if c in categories]

def move_up(i):
    """Callback: move a category up in the cut order."""
    o = st.session_state.plan_order
    if i > 0:
        o[i - 1], o[i] = o[i], o[i - 1]

def move_down(i):
    """Callback: move a category down in the cut order."""
    o = st.session_state.plan_order
    if i < len(o) - 1:
        o[i + 1], o[i] = o[i], o[i + 1]

def remove(i):
    """Callback: take a category out of the cut order."""
    st.session_state.plan_order.pop(i)

def add():
    """Callback: add the category chosen in the selector to the cut order."""
    c = st.session_state.plan_new
    if c and c not in st.session_state.plan_order:
        st.session_state.plan_order.append(c)
        st.session_state.setdefault(f"plan_max_{c}", 20)
    st.session_state.plan_new = None

st.title("Plan de Ahorro")
st.caption("Dime cuánto quieres ahorrar y en cuánto tiempo; yo busco de dónde recortar.")

with card("Tu meta", "Puedes poner años, meses o ambos", key = "plan_goal_card"):
    c1, c2, c3 = st.columns(3, gap = "medium")
    goal = c1.number_input("Cuánto quieres ahorrar ($)", min_value = 0.0, value = 1000.0, step = 100.0, key = "plan_goal")
    years = c2.number_input("Años", min_value=0, max_value=50, value=0, step=1, key = "plan_years")
    months = c3.number_input("Meses", min_value=0, max_value=600, value = 3, step = 1, key = "plan_months")

with card("Que puedo recortar", "Se recorta de arriba hacia abajo, hasta el máximo de cada una", key = "plan_order_card"):
    order = st.session_state.plan_order
    if not order:
        st.caption("Agrega al menos una categoría para poder recortar.")
    for i, cat in enumerate(order):
        col_name, col_pct, col_up, col_down, col_del = st.columns([3, 2, 1, 1, 1], vertical_alignment="center")
        col_name.markdown(f"**{i + 1}.** {cat}")
        col_pct.number_input("Recortar hasta (%)", min_value = 0, max_value = 100, step = 5, key = f"plan_max_{cat}", label_visibility="collapsed")
        col_up.button("↑", key=f"plan_up{i}", on_click=move_up, args = (i,), disabled= (i == 0))
        col_down.button("↓", key = f"plan_down_{i}", on_click=move_down, args=(i,), disabled=(i == len(order) - 1))
        col_del.button("✕", key = f"plan_del_{i}", on_click=remove, args = (i,))
    free = [c for c in categories if c not in order]
    if free:
        st.selectbox("Agregar categoría", free, index=None, placeholder="Elige una para agregarla", key = "plan_new", on_change=add)
    st.caption("El % es lo maximo que se recortará de lo que sueles gastar al mes en esa categoría.")

total = pl.duration_in_months(int(years), int(months))
order = st.session_state.plan_order
priorities = [(c, st.session_state.get(f"plan_max_{c}", 0)) for c in order]

if total is None:
    box("Pon al menos un mes o un año de duración.", "warn")
    st.stop()
if goal <= 0:
    box("La meta tiene que ser mayor que cero.", "warn")
    st.stop()
if not order:
    box("Agrega al menos una categoría de la que se pueda recortar.", "warn")
    st.stop()
if not pl.is_valid_plan(goal, total, priorities):
    box("Revisa los datos: la duración maxima es de 50 años y los porcentajes van de 0 a 100.", "error")
    st.stop()

plan = pl.savings_plan(today.year, today.month, goal, total, priorities)
if plan is None:
    box("No se pudo calcular el plan.", "error")
    st.stop()

st.subheader(f"Tu plan: {money(goal)} en {duration_text(total)}")
m1, m2, m3 = st.columns(3, gap = "medium")
m1.metric("Necesitas ahorrar al mes", money(plan["needed"]))
m2.metric("Hoy ahorras al mes", money(plan["average"]))
m3.metric("Te falta al mes", money(plan["gap"]))

status = plan["status"]
if status == "no_data":
    box("Todavía no hay meses anteriores con movimientos para calcular tu ritmo de ahorro. Registra ingresos y gastos y vuelve a esta página.", "info")

elif status == "already":
    box(f"Con tu ritmo actual ya llegas: ahorras más de lo que necesitas cada mes. No hace falta recortar nada.", "ok")

elif status == "with_cuts":
    box(f"Llegas a tu meta en {duration_text(total)} si recortas lo que ves abajo.", "ok")

elif status == "more_months":
    possible = plan["average"] + (plan["gap"] - plan["remaining"])
    new_total = total + int(plan["extra"])
    box(f"Aun recortando al máximo ahorrarías {money(possible)} al mes y no alcanza para {duration_text(total)}. Necesitarías <b>{duration_text(int(plan['extra']))} más</b> (en total, {duration_text(new_total)}).", "warn")

elif status == "impossible":
    box("Con tus gastos actuales no queda dinero para ahorrar, ni siquiera recortando. Prueba con una meta menor o aumenta el máximo de recorte.", "error")

if plan["gap"] > 0 and plan["cuts"] and status != "no_data":
    with_spend = [r for r in plan["cuts"] if r ["spent"] > 0]
    without_spend = [r["category"] for r in plan["cuts"] if r["spent"] <= 0]
    st.markdown("#### Qué recortar")
    if with_spend:
        rows = [{"Categoría": r["category"],
                  "Gastas al mes": money(r["spent"]),
                  "Puedes recortar hasta": money(r["maximum"]),
                  "Recorte propuesto": money(r["cut"]),
                  "Nuevo presupuesto": money(r["new"])} for r in with_spend]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    else:
        st.caption("Ninguna de las categorías elegidas tiene gastos que se puedan recortas.")
    if without_spend:
        st.caption("Sin gasto que recortar en: " + ", ".join(without_spend) + ".")

if plan["base_months"]:
    n = plan["base_months"]
    unidad = "mes" if n == 1 else "meses"
    st.caption(f"Se calcula con el promedio de los últimos {n} {unidad} con datos.")
    if n < 3:
        st.caption("Hay pocos meses de historial, asi que el resultado puede cambiar mucho cuando registres más movimientos. ")