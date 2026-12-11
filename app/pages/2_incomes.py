"""Incomes page: record what comes in (salary, extra income) and see the month's list."""
import calendar
import datetime as dt
import altair as alt
import pandas as pd
import streamlit as st
import puente_prolog as pl
from config.screen.category_ui import chip, color
from config.screen.alerts_ui import show_alerts
from config.screen.cards import apply_cards, card

apply_cards()

MONTH = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
         "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
INK, MUTED = "#0E1B2B", "#5A6B7B"
today = dt.date.today()
INITIAL = dict(i_year=today.year, i_month=today.month, i_day=today.day, i_desc="", i_amount=0)


def clear_form():
    """Put the income form back to its initial values."""
    st.session_state.update(INITIAL)
    st.session_state["i_type"] = pl.income_type()[0]


for key, value in INITIAL.items():
    st.session_state.setdefault(key, value)

TYPES = pl.income_type()
st.session_state.setdefault("i_type", TYPES[0])


def previous_month(y, m):
    """(year, month) of the month before."""
    return (y - 1, 12) if m == 1 else (y, m - 1)


def type_name(t):
    """salario_extra -> 'Salario extra' (how a type is shown)."""
    return t.replace("_", " ").capitalize()


title_col, link_col = st.columns([3, 1])
title_col.title("Ingresos")
title_col.caption("Anota lo que entra: salario e ingresos extra.")

try:
    link_col.page_link("pages/4_report.py", label="Ver resumen del mes", icon="📊")
except Exception:
    pass

left, right = st.columns([1, 2], gap="large")

with left:
    notice_area = st.empty()
    with card("Nuevo ingreso", "El monto debe ser un número entero mayor o igual a 0.", key="new_income"):
        with st.form("income_form", border=False):
            y, m, d = st.columns(3)
            y.number_input("Año", min_value=2000, max_value=2100, step=1, key="i_year")
            m.number_input("Mes", min_value=1, max_value=12, step=1, key="i_month")
            d.number_input("Día", min_value=1, max_value=31, step=1, key="i_day")
            st.text_input("Descripción", placeholder="Ej: Salario", key="i_desc")
            amount_col, type_col = st.columns(2)
            amount_col.number_input("Monto", min_value=0, step=1, key="i_amount")
            type_col.selectbox("Tipo de ingreso", TYPES, format_func=type_name, key="i_type")
            b1, b2 = st.columns(2)
            submit = b1.form_submit_button("Registrar ingreso", type="primary", width="stretch")
            b2.form_submit_button("Limpiar", on_click=clear_form, width="stretch")
        if submit:
            ss = st.session_state
            data = (int(ss.i_year), int(ss.i_month), int(ss.i_day), ss.i_desc.strip(), int(ss.i_amount), ss.i_type)
            last_day = calendar.monthrange(data[0], data[1])[1]
            if data[2] > last_day:
                st.error(f"**No se guardó.** La fecha no existe: {MONTH[data[1] - 1].lower()} de {data[0]} no tiene día {data[2]}.")
            elif not data[3]:
                st.error("**No se guardó.** La descripción no puede estar vacía.")
            elif data[4] <= 0:
                st.error("**No se guardó.** El monto debe ser mayor que 0.")
            elif pl.register_incomes(*data):
                st.session_state["notice"] = ("success", f"Ingreso guardado: {data[3]} · ${data[4]:,} · {type_name(data[5])}")
                st.rerun()
            else:
                st.session_state["notice"] = ("error", "**No se guardó.** Prolog rechazó los datos: revisa la fecha, el monto y el tipo.")
                st.rerun()

    notice = st.session_state.pop("notice", None)
    if notice:
        getattr(notice_area, notice[0])(notice[1])

    donut_area = st.container()      

with right:
    with card("Ingresos del mes", key="month_incomes"):
        f1, f2 = st.columns(2)
        f_year = int(f1.number_input("Año", min_value=2000, max_value=2100, value=today.year, step=1, key="if_year"))
        f_month = MONTH.index(f2.selectbox("Mes", MONTH, index=today.month - 1, key="if_month")) + 1
        incomes = pl.monthly_incomes(f_year, f_month)
        if not incomes:
            st.info("No hay ingresos en este mes.")
        else:
            WIDTHS = [1, 2.2, 1.8, 1.4, 1.3]
            for c, t in zip(st.columns(WIDTHS), ["Fecha", "Descripción", "Tipo", "Monto", ""]):
                c.caption(t)
            for n, i in enumerate(incomes):
                c = st.columns(WIDTHS, vertical_alignment="center")
                c[0].write(f"{i['day']} {MONTH[i['month'] - 1][:3].lower()}")
                c[1].write(i["description"])
                c[2].markdown(chip(i["type"]), unsafe_allow_html=True)
                c[3].write(f"${i['amount']:,}")
                if c[4].button("Eliminar", key=f"deli_{n}_{i['day']}_{i['description']}"):
                    pl.delete_income(i)
                    st.rerun()
            st.divider()
            t1, t2 = st.columns(2)
            t1.caption("Total del mes")
            t2.markdown(f"<div style='text-align:right'><strong>${sum(i['amount'] for i in incomes):,}</strong></div>",
                        unsafe_allow_html=True)
    # card de alertas debajo de la tabla; usa el mes que elegiste en el filtro
    with card("Alertas", "Avisos de este mes sobre tus ingresos.", key="income_alerts"):
        show_alerts(f_year, f_month, ["no_income", "deficit"], empty="Sin alertas por ahora.")

    with card("Ingresos por mes", "Últimos seis meses.", key="income_bars"):
        points, y, m = [], f_year, f_month
        for _ in range(6):
            points.append({"month": MONTH[m - 1][:3], "order": y * 12 + m, "amount": pl.total_incomes(y, m)})
            y, m = previous_month(y, m)
        df_bars = pd.DataFrame(points).sort_values("order")
        barras = (alt.Chart(df_bars).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#0F5C75")
                  .encode(x=alt.X("month:N", sort=list(df_bars["month"]), title=None, axis=alt.Axis(labelAngle=0)),
                          y=alt.Y("amount:Q", title=None),
                          tooltip=["month", alt.Tooltip("amount:Q", format=",.0f")])
                  .properties(height=230).configure(background="transparent").configure_view(stroke=None))
        st.altair_chart(barras, width="stretch")

# ---- fuera de 'with der': la gráfica de pastel se dibuja en la columna leftuierda
with left:
    with donut_area:
        with card("De dónde viene", f"{MONTH[f_month - 1]} {f_year}", key="income_donut"):
            by_type = {}
            for i in incomes:
                by_type[i["type"]] = by_type.get(i["type"], 0) + i["amount"]
            total = sum(by_type.values())
            if not total:
                st.caption("Sin datos este mes.")
            else:
                df = pd.DataFrame([{"type": type_name(t), "amount": v} for t, v in by_type.items()])
                dom = list(df["type"])
                arc = (alt.Chart(df).mark_arc(innerRadius=50, outerRadius=80)
                        .encode(theta="amount:Q",
                                color=alt.Color("type:N", legend=None,
                                                scale=alt.Scale(domain=dom, range=[color(t) for t in by_type])),
                                tooltip=["type", alt.Tooltip("amount:Q", format=",.0f")]))
                center = (alt.Chart(pd.DataFrame({"t": [f"${total:,}"]}))
                          .mark_text(fontSize=18, fontWeight="bold", color=INK)
                          .encode(text="t:N", x=alt.value(90), y=alt.value(90)))
                st.altair_chart((arc + center).properties(width=180, height=180)
                                .configure(background="transparent").configure_view(stroke=None), width="content")
                for t, v in by_type.items():
                    st.markdown(f'<div style="display:flex;justify-content:space-between;font-size:14px;padding:4px 0">'
                                f'<div style="display:flex;align-items:center;gap:8px"><span style="width:10px;height:10px;'
                                f'border-radius:3px;background:{color(t)};flex:none"></span>{type_name(t)}</div>'
                                f'<div style="white-space:nowrap"><strong>${v:,}</strong> '
                                f'<span style="color:{MUTED};font-size:12px">{v * 100 / total:.0f}%</span></div></div>',
                                unsafe_allow_html=True)
