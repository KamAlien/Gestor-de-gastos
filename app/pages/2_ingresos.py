"""Página de ingresos: anotar lo que entra (salario, ingresos extra) y ver los del mes."""
import calendar
import datetime as dt
import altair as alt
import pandas as pd
import streamlit as st
import puente_prolog as pl
from config.screen.categorias_ui import chip, color
from config.screen.alertas_ui import mostrar_alertas
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
         "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
INK, MUT = "#0E1B2B", "#5A6B7B"
hoy = dt.date.today()
INICIAL = dict(i_anio=hoy.year, i_mes=hoy.month, i_dia=hoy.day, i_desc="", i_monto=0)


def limpiar():
    st.session_state.update(INICIAL)
    st.session_state["i_tipo"] = pl.tipo_ingreso()[0]


for clave, valor in INICIAL.items():
    st.session_state.setdefault(clave, valor)

TIPOS = pl.tipo_ingreso()
st.session_state.setdefault("i_tipo", TIPOS[0])


def mes_anterior(a, m):
    return (a - 1, 12) if m == 1 else (a, m - 1)


def nombre_tipo(t):
    return t.replace("_", " ").capitalize()


titulo, enlace = st.columns([3, 1])
titulo.title("Ingresos")
titulo.caption("Anota lo que entra: salario e ingresos extra.")

try:
    enlace.page_link("pages/4_informe.py", label="Ver resumen del mes", icon="📊")
except Exception:
    pass

izq, der = st.columns([1, 2], gap="large")

# ------------------------------------------------------------- columna izquierda
with izq:
    zona_aviso = st.empty()
    with tarjeta("Nuevo ingreso", "El monto debe ser un número entero mayor o igual a 0.", key="nuevo_ingreso"):
        with st.form("form_ingreso", border=False):
            a, m, d = st.columns(3)
            a.number_input("Año", min_value=2000, max_value=2100, step=1, key="i_anio")
            m.number_input("Mes", min_value=1, max_value=12, step=1, key="i_mes")
            d.number_input("Día", min_value=1, max_value=31, step=1, key="i_dia")
            st.text_input("Descripción", placeholder="Ej: Salario", key="i_desc")
            c_monto, c_tipo = st.columns(2)
            c_monto.number_input("Monto", min_value=0, step=1, key="i_monto")
            c_tipo.selectbox("Tipo de ingreso", TIPOS, format_func=nombre_tipo, key="i_tipo")
            b1, b2 = st.columns(2)
            enviar = b1.form_submit_button("Registrar ingreso", type="primary", width="stretch")
            b2.form_submit_button("Limpiar", on_click=limpiar, width="stretch")
        if enviar:
            ss = st.session_state
            datos = (int(ss.i_anio), int(ss.i_mes), int(ss.i_dia), ss.i_desc.strip(), int(ss.i_monto), ss.i_tipo)
            ultimo = calendar.monthrange(datos[0], datos[1])[1]
            if datos[2] > ultimo:
                st.error(f"**No se guardó.** La fecha no existe: {MESES[datos[1] - 1].lower()} de {datos[0]} no tiene día {datos[2]}.")
            elif not datos[3]:
                st.error("**No se guardó.** La descripción no puede estar vacía.")
            elif datos[4] <= 0:
                st.error("**No se guardó.** El monto debe ser mayor que 0.")
            elif pl.registrar_ingresos(*datos):
                st.session_state["aviso"] = ("success", f"Ingreso guardado: {datos[3]} · ${datos[4]:,} · {nombre_tipo(datos[5])}")
                st.rerun()
            else:
                st.session_state["aviso"] = ("error", "**No se guardó.** Prolog rechazó los datos: revisa la fecha, el monto y el tipo.")
                st.rerun()

    aviso = st.session_state.pop("aviso", None)
    if aviso:
        getattr(zona_aviso, aviso[0])(aviso[1])

    zona_donut = st.container()      # la gráfica de pastel va aquí (se llena abajo, cuando ya se sabe el mes del filtro)

# --------------------------------------------------------------- columna derecha
with der:
    with tarjeta("Ingresos del mes", key="ingresos_mes"):
        f1, f2 = st.columns(2)
        f_anio = int(f1.number_input("Año", min_value=2000, max_value=2100, value=hoy.year, step=1, key="if_anio"))
        f_mes = MESES.index(f2.selectbox("Mes", MESES, index=hoy.month - 1, key="if_mes")) + 1
        ingresos = pl.ingresos_del_mes(f_anio, f_mes)
        if not ingresos:
            st.info("No hay ingresos en este mes.")
        else:
            ANCHOS = [1, 2.2, 1.8, 1.4, 1.3]
            for c, t in zip(st.columns(ANCHOS), ["Fecha", "Descripción", "Tipo", "Monto", ""]):
                c.caption(t)
            for n, i in enumerate(ingresos):
                c = st.columns(ANCHOS, vertical_alignment="center")
                c[0].write(f"{i['dia']} {MESES[i['mes'] - 1][:3].lower()}")
                c[1].write(i["descripcion"])
                c[2].markdown(chip(i["tipo"]), unsafe_allow_html=True)
                c[3].write(f"${i['monto']:,}")
                if c[4].button("Eliminar", key=f"deli_{n}_{i['dia']}_{i['descripcion']}"):
                    pl.eliminar_ingreso(i)
                    st.rerun()
            st.divider()
            t1, t2 = st.columns(2)
            t1.caption("Total del mes")
            t2.markdown(f"<div style='text-align:right'><strong>${sum(i['monto'] for i in ingresos):,}</strong></div>",
                        unsafe_allow_html=True)
    # tarjeta de alertas debajo de la tabla; usa el mes que elegiste en el filtro
    with tarjeta("Alertas", "Avisos de este mes sobre tus ingresos.", key="alertas_ingresos"):
        mostrar_alertas(f_anio, f_mes, ["no_income", "deficit"], vacio="Sin alertas por ahora.")

    with tarjeta("Ingresos por mes", "Últimos seis meses.", key="ing_barras"):
        puntos, a, m = [], f_anio, f_mes
        for _ in range(6):
            puntos.append({"mes": MESES[m - 1][:3], "orden": a * 12 + m, "monto": pl.total_ingresos(a, m)})
            a, m = mes_anterior(a, m)
        dfb = pd.DataFrame(puntos).sort_values("orden")
        barras = (alt.Chart(dfb).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#0F5C75")
                  .encode(x=alt.X("mes:N", sort=list(dfb["mes"]), title=None, axis=alt.Axis(labelAngle=0)),
                          y=alt.Y("monto:Q", title=None),
                          tooltip=["mes", alt.Tooltip("monto:Q", format=",.0f")])
                  .properties(height=230).configure(background="transparent").configure_view(stroke=None))
        st.altair_chart(barras, width="stretch")

# ---- fuera de 'with der': la gráfica de pastel se dibuja en la columna izquierda
with izq:
    with zona_donut:
        with tarjeta("De dónde viene", f"{MESES[f_mes - 1]} {f_anio}", key="ing_donut"):
            por_tipo = {}
            for i in ingresos:
                por_tipo[i["tipo"]] = por_tipo.get(i["tipo"], 0) + i["monto"]
            total = sum(por_tipo.values())
            if not total:
                st.caption("Sin datos este mes.")
            else:
                df = pd.DataFrame([{"tipo": nombre_tipo(t), "monto": v} for t, v in por_tipo.items()])
                dom = list(df["tipo"])
                arco = (alt.Chart(df).mark_arc(innerRadius=50, outerRadius=80)
                        .encode(theta="monto:Q",
                                color=alt.Color("tipo:N", legend=None,
                                                scale=alt.Scale(domain=dom, range=[color(t) for t in por_tipo])),
                                tooltip=["tipo", alt.Tooltip("monto:Q", format=",.0f")]))
                centro = (alt.Chart(pd.DataFrame({"t": [f"${total:,}"]}))
                          .mark_text(fontSize=18, fontWeight="bold", color=INK)
                          .encode(text="t:N", x=alt.value(90), y=alt.value(90)))
                st.altair_chart((arco + centro).properties(width=180, height=180)
                                .configure(background="transparent").configure_view(stroke=None), width="content")
                for t, v in por_tipo.items():
                    st.markdown(f'<div style="display:flex;justify-content:space-between;font-size:14px;padding:4px 0">'
                                f'<div style="display:flex;align-items:center;gap:8px"><span style="width:10px;height:10px;'
                                f'border-radius:3px;background:{color(t)};flex:none"></span>{nombre_tipo(t)}</div>'
                                f'<div style="white-space:nowrap"><strong>${v:,}</strong> '
                                f'<span style="color:{MUT};font-size:12px">{v * 100 / total:.0f}%</span></div></div>',
                                unsafe_allow_html=True)
