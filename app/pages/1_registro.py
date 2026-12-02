"""Pagina Registro: anotar gasstos e ingresos."""
import datetime as dt
import streamlit as st
import puente_prolog as pl
from config.screen.styles import apply_screen_style
st.set_page_config(
    page_title="Registro - Gestor 50/30/20", page_icon="💰", layout="wide"
)
apply_screen_style()

AUTO = "Automatica (el sistema decide)"

st.title("Registro")
st.caption("Anota tus gastos e ingresos. Prolog valida cada dato antes de guardarlo.")

tab_gasto, tab_ingresos = st.tabs(["🛒 Gasto", "💵 Ingreso"])

def guardar_gasto(fecha, description, general, monto, categoria):
    ok = pl.registrar_gasto(fecha.year, fecha.month, fecha.day, description, monto, categoria, general)
    if ok:
        st.success("Gasto guardado: {description} · ${monto} · {categoria} ")
    else:
        st.error("Prolog rechazó el gasto. Revisa la fecha, el monto y la categoría.")
    return ok

with tab_gasto:
    pendiente = st.session_state.get("gasto_pendiente")

    if pendiente:
        st.warning(f"No estoy seguro de la categoria de «{pendiente['descripcion']}». ¿Cuál es?")
        cat = st.radio("Categoria", pl.categorias_gasto(), horizontal=True, key="cat_pend")
        c1, c2 = st.columns(2)
        if c1.button("Guardar con esta categoria", type="primary"):
            guardar_gasto(pendiente["fecha"], pendiente["descripcion"], pendiente["general"], pendiente["monto"], cat)
            del st.session_state["gasto_pendiente"]
        if c2.button("Cnacelar"):
            del st.session_state["gasto_pendiente"]
            st.rerun()

        else:
            with st.form("form_gasto", clear_on_submit=True):
                fecha = st.date_input("Fecha", value= dt.date.today(), format= "DD/MM/YYYY", key="g_fecha")
                descripcion = st.text_input("Descripcion", placeholder= "Ej: Supermercado", key="g_desc")
                general = st.text_input("Descripcion general", placeholder="Ej: Mercado", key="g_gen", help= "La palabra general que auida a clasificar el gasto.")
                monto = st.number_input("Monto", min_value=0, step=1, value=0, key= "g_monto")
                categoria = st.selectbox("Categoria", [AUTO] + pl.categorias_gasto(), key="g_cat")
                enviar = st.form_submit_button("Guardar gasto", type = "primary")

                if enviar:
                    if not descripcion.strip():
                        st.error("La descripcion no puede estar vacia")
                    elif monto <= 0:
                        st.error("El monto debe de ser mayor que 0.")
                    elif categoria == AUTO:
                        sugerida = pl.clasificar(descripcion.strip(), general.strip())
                        if sugerida == "pendiente":
                            st.session_state["gasto_pendiente"] = dict(fecha=fecha,
                                                                       descripcion=descripcion.strip(),
                                                                       general = general.strip(),
                                                                       monto=int(monto))
                            st.rerun()
                        else:
                            guardar_gasto(fecha, descripcion.strip(), general.strip(), int(monto), sugerida)
                    else:
                        guardar_gasto(fecha, descripcion.strip(), general.strip(), int(monto), categoria)

NOMBRES = {"salario": "Salario", "ingreso_extra": "Dinero extra"}

with tab_ingresos:
    with st.form("form_ingreso", clear_on_submit=True):
        fecha_i = st.date_input("Fecha", value = dt.date.today(), format = "DD/MM/YYYY", key="i-fecha")
        desc_i = st.text_input("Descripcion", placeholder="Ej: Sueldo de noviembre", key="i_desc")
        monto_i = st.number_input("Monto", min_value=0, step=1, value=0, key="i_tipo")
        tipo = st.selectbox("Tipo", pl.tipos_ingresos(), format_func=lambda t: NOMBRES.get(t, t), key="i_tipo")
        enviar_i = st.form_submit_button("Guardar ingreso", type="primary")

        if enviar_i:
            if not desc_i.strip():
                st.error("La descripcion no puede estar vacia.")
            elif monto_i < 0:
                st.error("El monto debe de ser mayor o igual que 0")
            elif pl.registrar_ingreso(fecha_i.year, fecha_i.month, fecha_i.day, desc_i.strip(), int(monto_i), tipo):
                st.success(f"Ingreso guardado: {desc_i} · ${int(monto_i)} · {NOMBRES.get(tipo, tipo)}")
            else:
                st.error("Prolog rechazo el ingreso. Revisa la fecha y el monto")