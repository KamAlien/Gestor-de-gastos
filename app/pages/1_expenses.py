"""Expenses page: record expenses and see the month's list."""
import calendar
import datetime as dt
import streamlit as st
import puente_prolog as pl
from config.screen.category_ui import chip
from config.screen.cards import apply_cards, card
from config.screen.alerts_ui import show_alerts
apply_cards()

AUTO = "Automatica (el sistema decide)"
MONTHS = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
today = dt.date.today()

INITIAL = dict(e_year=today.year, e_month=today.month, e_day=today.day, e_desc="", e_general="", e_amount=0, e_cat=AUTO)

def clear_form():
    """Put the expense form back to its initial values."""
    st.session_state.update(INITIAL)

if st.session_state.pop("clear_form", False):
    clear_form()

for key, value in INITIAL.items():
    st.session_state.setdefault(key, value)

def save(data, category):
    """Ask Prolog to register the expense and leave a notice for the user."""
    ok = pl.register_expense(data["year"], data["month"], data["day"], data["description"], data["amount"], category, data["general_description"])

    if ok:
        st.session_state["notice"] = ("success", f"Gasto guardado: {data['description']} · ${data['amount']} · {category}")
        st.session_state["clear_form"] = True
    else:
        st.session_state["notice"] = ("error", "**No se guardo.** Prolog rechazó los datos: revisa la fecha, el monto y la categoría.")
    return ok

title_col, link_col = st.columns([3, 1], vertical_alignment="center")
with title_col:
    st.title("Gastos")
    st.caption("Registra un gasto y deja que el clasificador elija su categoría.")
link_col.page_link("pages/4_report.py", label="Ver resumen del mes", icon="📊")

left, right = st.columns([1, 2], gap="large")

with left:
    pending = st.session_state.get("pending_expense")
    notice_area = st.empty()

    with card("Nuevo gasto", "Si dejas la categoría en automático, el clasificador la elige por la descripción.", key="new_expense"):
        with st.form("expense_form", border=False):
            y, m, d = st.columns(3)
            y.number_input("Año", min_value=2000, max_value=2100, step=1, key="e_year")
            m.number_input("Mes", min_value=1, max_value=12, step=1, key="e_month")
            d.number_input("Día", min_value=1, max_value=31, step=1, key="e_day")
            st.text_input("Descripción", placeholder="Ej: Aguacate", key="e_desc")
            amount_col, general_col = st.columns([1, 2])
            amount_col.number_input("Monto", min_value=0, step=1, key="e_amount")
            general_col.text_input("Tipo de gasto", placeholder="Ej: Mercado", key="e_general",
                                   help = "Palabra general que ayuda a clasificar (mercado, salud, ocio ...).")
            st.selectbox("Categoría", [AUTO] + pl.expense_categories(), key="e_cat")
            b1, b2 = st.columns(2)
            submit = b1.form_submit_button("Registrar gasto",  type ="primary", width="stretch")
            b2.form_submit_button("Limpiar", on_click=clear_form, width="stretch")

        if submit:
            data = dict(
                year=int(st.session_state.e_year),
                month=int(st.session_state.e_month),
                day=int(st.session_state.e_day),
                description=st.session_state.e_desc.strip(),
                general_description=st.session_state.e_general.strip(),
                amount=int(st.session_state.e_amount))
            last_day = calendar.monthrange(data["year"], data["month"])[1]
            if data["day"] > last_day:
                st.error(f"**No se guardo.** La fecha no existe: {MONTHS[data['month'] -1].lower()} de {data['year']} no tiene día {data['day']}.")
            elif not data["description"]:
                st.error("**No se guardo.** La descripción no puede estar vacía.")
            elif not data["general_description"]:
                st.error("**No se guardo.** El tipo de gasto no puede estar vacío.")
            elif data["amount"] <= 0:
                st.error("**No se guardo.** El monto debe ser mayor que 0.")
            elif st.session_state.e_cat == AUTO:
                suggested = pl.classify(data["description"], data["general_description"])
                if suggested == "pendiente":
                    st.session_state["pending_expense"] = data
                    st.rerun()
                else:
                    save(data, suggested)
                    st.rerun()
            else:
                save(data, st.session_state.e_cat)
                st.rerun()

    if pending:
        with card("Falta elegir una categoría", "Cuando el clasificador no esta seguro, te pregunta.", key="pending"):
            st.write(f"No se puede clasificar **{pending['description']}** (${pending['amount']}). ¿A cuál categoría pertenece?")
            remember = st.checkbox("Recordar mi elección para la próxima vez", key = "pend_remember")
            words = pl.rule_words(pending["description"])
            word = None
            if remember:
                if words:
                    word = st.selectbox("¿Con que palabra la recuerdo?", words, index = None,
                                        placeholder="Elige una palabra", key="pend_word")
                else: 
                    st.caption("La descripción no tiene ninguna palabra que sirva como regla.")
            blocked = remember and bool(words) and word is None
            options = pl.expense_categories()
            for start in range(0, len(options), 2):
                row = st.columns(2)
                for col, cat in zip(row, options[start:start + 2]):
                    if col.button(cat, key=f"pend_{cat}", width="stretch", disabled = blocked):
                        if save(pending, cat) and remember and word:
                            now = dt.date.today()
                            if pl.learn_rule(word, cat, now.year, now.month, now.day):
                                st.session_state["notice"] = ("success", f"Gasto guardado como {cat}. Aprendí que «{word}» es {cat}.")
                            else:
                                st.session_state["notice"] = ("warning", f"Gasto guardado como {cat}, pero no puede recordar «{word}»: ya existe una regla con esa palabra.")
                        del st.session_state["pending_expense"]
                        st.rerun()
            if st.button("Cancelar", key = "pend_cancel", width="stretch"):
                del st.session_state["pending_expense"]
                st.rerun()

    notice = st.session_state.pop("notice", None)
    if notice:
        getattr(notice_area, notice[0])(notice[1])

with right:
    with card("Gastos del mes", key="month_expenses"):
        f1, f2, f3 = st.columns([1, 1, 1])
        f_year = f1.number_input("Año", min_value = 2000, max_value=2100, value=today.year, step = 1, key="f_year")
        f_month = MONTHS.index(f2.selectbox("Mes", MONTHS, index= today.month -1, key="f_month")) + 1
        f_cat = f3.selectbox("Categoría", ["Todas"] + pl.all_categories(), key="f_cat")
        expenses = pl.monthly_expenses(int(f_year), f_month)
        if f_cat != "Todas":
            expenses = [e for e in expenses if e["category"] == f_cat]

        if not expenses:
            st.info("No hay gastos para este filtro.")
        else:
            WIDTHS = [1, 2.2, 1.6, 1.6, 1.2, 1.3]
            for c, t in zip(st.columns(WIDTHS), ["Fecha", "Descripcion", "General", "Categoria", "Monto", ""]):
                c.caption(t)
            for i, e in enumerate(expenses):
                c = st.columns(WIDTHS , vertical_alignment="center")
                c[0].write(f"{e['day']} {MONTHS[e['month'] - 1][:3].lower()}")
                c[1].write(e["description"])
                c[2].write(e["general_description"])
                c[3].markdown(chip(e["category"]), unsafe_allow_html=True)
                c[4].write(f"${e['amount']:,}")
                if c[5].button("Eliminar", key=f"del_{i}_{e['day']}_{e['description']}", type="secondary"):
                    pl.delete_expense(e)
                    st.rerun()
            total = sum(e["amount"] for e in expenses)
            st.divider()
            t1, t2 = st.columns(2)
            t1.caption(f"{len(expenses)} gastos mostrados")
            t2.markdown(f"<div style='text-align:right'>Total: <strong>${total:,}</strong></div>", unsafe_allow_html=True)

        with card("Alertas", "Avisos de este mes sobre tus gastos.", key="alertas_gastos"):
            show_alerts(int(f_year), f_month, ["pending", "deficit", "over_budget"], empty="Sin alertas por ahora.")
            