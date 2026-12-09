"""Savings accounts page: your money split into accounts, with balance and history."""
import datetime as dt
import altair as alt
import pandas as pd 
import streamlit as st
import puente_prolog as pl
from config.screen.cards import apply_cards, card
from config.screen.alerts_ui import show_alerts

apply_cards()

MUTED = "#5A6B7B"
COLORS = ["#0E9F6E", "#2F4BDB", "#E8833A", "#7C8FA3", "#0F5C75", "#4B2E9A"]
MOVEMENT_LABEL = {"transfer": "Transferencia", "adjustment": "Ajuste", "percentages": "Porcentajes"}
SHORT_MONTHS = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

today = dt.date.today()

def money(n):
    """Format an amount as $1,234 (negative: -$1,234)."""
    n = round(n)
    return f"-${abs(n):,}" if n < 0 else f"${n:,}"


def pct(v):
    """12.0 -> '12' (percentage without useless decimals)."""
    return f"{v:g}"


def box(text, level):
    """Colored box with a message (level: ok, warn, error or info)."""
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[level]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{text}</div>', unsafe_allow_html=True)



def date_text(d):
    """(2026, 3, 5) -> '5 mar 2026'."""
    MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    return f"{d[2]} {MES[d[1] - 1]} {d[0]}"


st.title("Cuentas de ahorro")
st.caption("Tu dinero dividido en cuentas, con su saldo y su historial.")

notice_area = st.empty()
accounts = pl.savings_accounts_detail(today.year, today.month)
global_account = next((c for c in accounts if c["is_global"]), None)

total = sum(c["balance"] for c in accounts)

PER_ROW = 3
for start in range(0, len(accounts), PER_ROW):
    fila = st.columns(PER_ROW, gap="small")
    for j, (col, acc) in enumerate(zip(fila, accounts[start:start+ PER_ROW])):
        with col:
            sub = "Se ajusta sola con lo que sobra" if acc["is_global"] else acc["description"]
            with card(acc["name"], sub, key = f"account_{start+j}"):
                number_color = "#C0392B" if acc["balance"] < 0 else "#0E1B2B"
                st.markdown(f'<div style="font-family:\'Space Grotesk\',Inter,sans-serif;font-size:30px;font-weight:700;'
                            f'line-height:1.1;color:{number_color}">{money(acc["balance"])}</div>', unsafe_allow_html=True)
                account_color = COLORS[(start + j) % len(COLORS)]
                width = min(max(acc["percentage"], 0), 100)
                st.markdown(f'<div style="font-size:14px;margin-bottom:6px">{pct(acc["percentage"])}% del ahorro</div>'
                            f'<div style="height:10px;border-radius:999px;background:#E6ECF1;overflow:hidden">'
                            f'<div style="width:{width}%;height:10px;border-radius:999px;background:{account_color}"></div></div>',
                            unsafe_allow_html=True)
                if acc["is_global"]:
                    st.caption("No se puede renombrar ni eliminar")
                elif st.button("Eliminar", key = f"del_{acc['category']}_{acc['subname']}"):
                    if pl.delete_savings_account(today.year, today.month, today.day, acc["category"], acc["subname"]):
                        st.session_state["notice"] = ("success", f"Cuenta «{acc['name']}» eliminada.")
                    else:
                        st.session_state["notice"] = ("error", f"**No se eliminó «{acc['name']}».** Solo se puede con saldo en 0.")
                    st.rerun()

with card("Alertas", "Avisos sobre tu ahorro: si el ahorro del mes queda por debajo de su meta o si una cuenta tiene saldo negativo.", key="savings_alerts"):
    show_alerts(today.year, today.month, ["low_savings", "negative_account"], empty = "Sin alertas por ahora.")

left, right = st.columns(2, gap = "medium")

with left:
    with card("Cómo han crecido", f"Saldo al cierre de cada mes. Total hoy: {money(total)}.", key = "savings_chart"):
        rows = pl.balance_history(today.year, today.month, 6)
        if rows:
            df = pd.DataFrame(rows)
            order = list(dict.fromkeys(df["month"]))
            names = list(dict.fromkeys(df["account"]))
            lines = (alt.Chart(df).mark_line(point=True, strokeWidth=3)
                      .encode(x=alt.X("month:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
                              y=alt.Y("balance:Q", title=None),
                              color=alt.Color("account:N", title=None,
                              scale=alt.Scale(domain=names, range=[COLORS[i % len(COLORS)] for i in range(len(names))])),
                              tooltip=["month", "account", alt.Tooltip("balance:Q", format=",.0f")]))
            st.altair_chart(lines.configure(background="transparent").configure_view(stroke=None), width="stretch")
        else:     
            st.caption("Todavía no hay cuentas.")
with right:
    with card("Transferir entre cuentas", "No puedes pasar más de lo que tiene la cuenta de origen.", key = "savings_transfer"):
        labels = {f"{c['name']} ({money(c['balance'])})": (c["category"], c["subname"]) for c in accounts}
        label_options = list(labels)
        with st.form("transfer_form", border=False, clear_on_submit=True):
            a, b = st.columns(2)
            source = a.selectbox("Desde", label_options, key="tr_source")
            target = b.selectbox("Hacia", label_options, index=min(1, len(label_options) - 1), key = "tr_target")
            c1, c2 = st.columns(2)
            amount = c1.number_input("Monto", min_value=0.0, step = 10.0, key="tr_amount")
            date = c2.date_input("Fecha", value = today, key = "tr_date")
            submit = st.form_submit_button("Transferir", type = "primary", width="stretch")

        if submit:
            if source == target:
                st.session_state["notice"] = ("error", "**No se transfirió.** Elige 2 cuentas distintas.")
            elif amount <= 0:
                st.session_state["notice"] = ("error", "**No se transfirió.** El monto debe de ser mayor que 0.")
            elif pl.transfer_funds(date.year, date.month, date.day, labels[source], labels[target], amount):
                st.session_state["notice"] = ("success", f"Transferencia de {money(amount)} registrada.")
            else:
                st.session_state["notice"] = ("error", "**No se transfirió.** Prolog rechazó los datos: revisa el saldo de la cuenta de origen y la fecha.")
            st.rerun()

left2, right2 = st.columns(2, gap = "large")

with left2:
    with card("Nueva cuenta de ahorro", key = "savings_new"):
        with st.form("account_form", border=False, clear_on_submit=True):
            a, b = st.columns([1,2], gap = "small")
            category = a.selectbox("Categoría", pl.expense_categories(), key= "na_category")
            name = b.text_input("Nombre de la cuenta", placeholder="ej. ropa", key = "na_name")
            description = st.text_input("Descripción", placeholder="Para qué es", key = "na_desc")
            c1, c2 = st.columns(2)
            percentage = c1.number_input("Porcentaje del ahorro", min_value=0.0, max_value = 100.0, step = 1.0, key="na_pct")
            start_date = c2.date_input("Desde", value = today, key = "na_date")
            create = st.form_submit_button("Crear cuenta", type = "primary", width="stretch")
        if global_account:
            box(f"Máximo <strong>{pct(global_account['percentage'])}%</strong>: lo que hoy tiene la cuenta global. La global se reajusta sola.", "info")
        if create:
            if not name.strip():
                st.session_state["notice"] = ("error", "**No se creó.** El nombre no puede estar vacío.")
            elif pl.create_savings_account(start_date.year, start_date.month, start_date.day, category, name.strip(), description.strip(), percentage):
                st.session_state["notice"] = ("success", f"Cuenta «{category} · {name.strip()}» creada.")
            else:
                st.session_state["notice"] = ("error", "**No se creó.** Prolog rechazó los datos: el nombre ya existe o el porcentaje no cabe.")
            st.rerun()

with right2:
    with card("Ajuste manual", "Para corregir un saldo (por ejemplo, dinero retirado en efectivo).", key = "savings_adjust"):
        with st.form("adjust_form", border= False, clear_on_submit=True):
            a, b = st.columns(2)
            adjust_amount = a.number_input("Monto (+ o -)", step = 10.0, key = "adj_amount")
            adjust_date = b.date_input("Fecha", value = today, key="adj_date")
            adjust = st.form_submit_button("Registrar ajuste", type = "primary", width = "stretch")
        if adjust:
            if adjust_amount == 0:
                st.session_state["notice"] = ("error", "**No se registró.** El monto no puede ser 0.")
            elif pl.adjust_savings(adjust_date.year, adjust_date.month, adjust_date.day, adjust_amount):
                st.session_state["notice"] = ("success", f"Ajuste de {money(adjust_amount)} registrado.")
            else:
                st.session_state["notice"] = ("error", "**No se registró.** Prolog rechazó los datos.")
            st.rerun()

with card("Movimientos", "Transferencias, ajustes y cambios de porcentaje, del más nuevo al más viejo.", key = "savings_movements"):
    WIDTHS = [1.3, 1.4, 4, 1.3, 1.2]
    for c, t in zip(st.columns(WIDTHS), ["Fecha", "Tipo", "Detalle", "Monto", ""]):
        c.caption(t)
    movements = pl.savings_movements()
    for i, mov in enumerate(movements):
        c = st.columns(WIDTHS, vertical_alignment="center")
        c[0].write(date_text(mov["date"]))
        c[1].write(MOVEMENT_LABEL[mov["type"]])
        c[2].write(mov["detail"])
        c[3].write("-" if mov["amount"] is None else money(mov["amount"]))
        if mov["type"] == "adjustment" and c[4].button("Eliminar", key = f"mov_del_{i}"):
            if pl.delete_savings_adjustment(*mov["date"], mov["amount"]):
                st.session_state["notice"] = ("success", "Ajuste eliminado.")
            else:
                st.session_state["notice"] = ("error", "**No se eliminó el ajuste.**")
            st.rerun()
    if not movements:
        st.caption("Todavía no hay movimientos.")
notice = st.session_state.pop("notice", None)
if notice:
    getattr(notice_area, notice[0])(notice[1])
