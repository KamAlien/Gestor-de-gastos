"""Pagina de gastos: anotar gastos y ver resumen del mes."""
import calendar
import datetime as dt
import streamlit as st
import puente_prolog as pl
from config.screen.categorias_ui import chip
from config.screen.tarjetas import aplicar_tarjetas, tarjeta
from config.screen.alertas_ui import mostrar_alertas
aplicar_tarjetas()

AUTO = "Automatica (el sistema decide)"
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
hoy = dt.date.today()

INICIAL = dict(g_anio=hoy.year, g_mes=hoy.month, g_dia=hoy.day, g_desc="", g_gen="", g_monto=0, g_cat=AUTO)

def limpiar():
    st.session_state.update(INICIAL)

if st.session_state.pop("vaciar_formulario", False):
    limpiar()

for clave, valor in INICIAL.items():
    st.session_state.setdefault(clave, valor)

def guardar(datos, categoria):
    ok = pl.registrar_gasto(datos["anio"], datos["mes"], datos["dia"], datos["descripcion"], datos["monto"], categoria, datos["general"])

    if ok:
        st.session_state["aviso"] = ("success", f"Gasto guardado: {datos['descripcion']} · ${datos['monto']} · {categoria}")
        st.session_state["vaciar_formulario"] = True
    else:
        st.session_state["aviso"] = ("error", "**No se guardo.** Prolog rechazo los datos: revisa la fecha, el monto y la categoria.")
    return ok

titulo, enlace = st.columns([3, 1], vertical_alignment="center")
with titulo:
    st.title("Gastos")
    st.caption("Registra un gasto y deja que el clasificador elija su categoria.")
enlace.page_link("pages/4_informe.py", label="Ver resumen del mes", icon="📊")

izq, der = st.columns([1, 2], gap="large")

with izq:
    pendiente = st.session_state.get("gasto_pendiente")
    zona_aviso = st.empty()

    with tarjeta("Nuevo gasto", "Si dejas la categoria en automatico, el clasificador la elige por la descripcion.", key="nuevo_gasto"):
        with st.form("form_gasto", border=False):
            a, m, d = st.columns(3)
            a.number_input("Año", min_value=2000, max_value=2100, step=1, key="g_anio")
            m.number_input("Mes", min_value=1, max_value=12, step=1, key="g_mes")
            d.number_input("Día", min_value=1, max_value=31, step=1, key="g_dia")
            st.text_input("Descripcion", placeholder="Ej: Aguacate", key="g_desc")
            c_monto, c_gen = st.columns([1, 2])
            c_monto.number_input("Monto", min_value=0, step=1, key="g_monto")
            c_gen.text_input("Tipo de gasto", placeholder="Ej: Mercado", key="g_gen", help = "Palabra general que ayuda a clasificar (mercado, salud, ocio ...).")
            st.selectbox("Categoria", [AUTO] + pl.categorias_gasto(), key="g_cat")
            b1, b2 = st.columns(2)
            enviar = b1.form_submit_button("Registrar gasto",  type ="primary", width="stretch")
            b2.form_submit_button("Limpiar", on_click=limpiar, width="stretch")

        if enviar:
            datos = dict(anio=int(st.session_state.g_anio), mes=int(st.session_state.g_mes), dia=int(st.session_state.g_dia), descripcion=st.session_state.g_desc.strip(), general=st.session_state.g_gen.strip(), monto=int(st.session_state.g_monto))
            ultimo = calendar.monthrange(datos["anio"], datos["mes"])[1]
            if datos["dia"] > ultimo:
                st.error(f"**No se guardo.** La fecha no existe: {MESES[datos['mes'] -1].lower()} de {datos['anio']} no tiene dia {datos['dia']}.")
            elif not datos["descripcion"]:
                st.error("**No se guardo.** La descripción no puede estar vacía.")
            elif not datos["general"]:
                st.error("**No se guardo.** El tipo de gasto no puede estar vacío.")
            elif datos["monto"] <= 0:
                st.error("**No se guardo.** El monto debe ser mayor que 0.")
            elif st.session_state.g_cat == AUTO:
                sugerida = pl.clasificar(datos["descripcion"], datos["general"])
                if sugerida == "pendiente":
                    st.session_state["gasto_pendiente"] = datos
                    st.rerun()
                else:
                    guardar(datos, sugerida)
                    st.rerun()
            else:
                guardar(datos, st.session_state.g_cat)
                st.rerun()

    if pendiente:
        with tarjeta("Falta elegir una categoria", "Cuando el clasificador no esta seguro, te pregunta.", key="pendiente"):
            st.write(f"No se puede clasificar **{pendiente['descripcion']}** (${pendiente['monto']}). ¿A cuál categoría pertenece?")
            recordar = st.checkbox("Recordar mi elección para la próxima vez", key = "pend_recordar")
            palabras = pl.palabras_de(pendiente["descripcion"])
            palabra = None
            if recordar:
                palabras = pl.palabras_de(pendiente["descripcion"])
                if palabras:
                    palabra = st.selectbox("¿Con que palabra la recuerdo?", palabras, index = None, placeholder="Elige una palabra", key="pend_palabra")
                else: 
                    st.caption("La descripcion no tiene ninguna palabra que sirva como regla.")
            bloqueado = recordar and bool(pl.palabras_de(pendiente["descripcion"])) and palabra is None
            opciones = pl.categorias_gasto()
            for ini in range(0, len(opciones), 2):
                fila = st.columns(2)
                for col, cat in zip(fila, opciones[ini:ini + 2]):
                    if col.button(cat, key=f"pend_{cat}", width="stretch", disabled = bloqueado):
                        if guardar(pendiente, cat) and recordar and palabra:
                            hoy = dt.date.today()
                            if pl.aprender_regla(palabra, cat, hoy.year, hoy.month, hoy.day):
                                st.session_state["aviso"] = ("success", f"Gasto guardado como {cat}. Aprendí que «{palabra}» es {cat}.")
                            else:
                                st.session_state["aviso"] = ("warning", f"Gasto guardado como {cat}, pero no puede recordar «{palabra}»: ya existe una regla con esa palabra.")
                        del st.session_state["gasto_pendiente"]
                        st.rerun()
            if st.button("Cancelar", key = "pend_cancel", width="stretch"):
                del st.session_state["gasto_pendiente"]
                st.rerun()

    aviso = st.session_state.pop("aviso", None)
    if aviso:
        getattr(zona_aviso, aviso[0])(aviso[1])

with der:
    with tarjeta("Gastos del mes", key="gastos_mes"):
        f1, f2, f3 = st.columns([1, 1, 1])
        f_anio = f1.number_input("Año", min_value = 2000, max_value=2100, value=hoy.year, step = 1, key="f_anio")
        f_mes = MESES.index(f2.selectbox("Mes", MESES, index= hoy.month -1, key="f_mes")) + 1
        f_cat = f3.selectbox("Categoria", ["Todas"] + pl.todas_las_categorias(), key="f_cat")
        gastos = pl.gastos_del_mes(int(f_anio), f_mes)
        if f_cat != "Todas":
            gastos = [g for g in gastos if g["categoria"] == f_cat]

        if not gastos:
            st.info("No hay gastos para este filtro.")
        else:
            ANCHOS = [1, 2.2, 1.6, 1.6, 1.2, 1.3]
            for c, t in zip(st.columns(ANCHOS), ["Fecha", "Descripcion", "General", "Categoria", "Monto", ""]):
                c.caption(t)
            for i, g in enumerate(gastos):
                c = st.columns(ANCHOS , vertical_alignment="center")
                c[0].write(f"{g['dia']} {MESES[g['mes'] - 1][:3].lower()}")
                c[1].write(g["descripcion"])
                c[2].write(g["general"])
                c[3].markdown(chip(g["categoria"]), unsafe_allow_html=True)
                c[4].write(f"${g['monto']:,}")
                if c[5].button("Eliminar", key=f"del_{i}_{g['dia']}_{g['descripcion']}", type="secondary"):
                    pl.eliminar_gasto(g)
                    st.rerun()
            total = sum(g["monto"] for g in gastos)
            st.divider()
            t1, t2 = st.columns(2)
            t1.caption(f"{len(gastos)} gastos mostrados")
            t2.markdown(f"<div style='text-align:right'>Total: <strong>${total:,}</strong></div>", unsafe_allow_html=True)

        with tarjeta("Alertas", "Avisos de este mes sobre tus gastos.", key="alertas_gastos"):
            mostrar_alertas(int(f_anio), f_mes, ["pending", "deficit", "over_budget"], vacio="Sin alertas por ahora.")
            