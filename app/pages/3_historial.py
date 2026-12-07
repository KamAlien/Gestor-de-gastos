"""Pagina de historial: como han ido los meses y que paso en cada uno."""
import datetime as dt
import pandas as pd
import streamlit as st
import puente_prolog as pl
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
hoy = dt.date.today()


def dinero(n):
    return f"-${abs(n):,.2f}" if n < 0 else f"${n:,.2f}"


st.title("Historial")
st.caption("Mira cómo han ido tus meses y qué pasó en cada uno. Aquí solo se consulta; para cambiar algo usa Gastos o Ingresos.")

with tarjeta("Mes a revisar", "El resumen termina en este mes y el detalle es de este mes.", key="hist_filtro"):
    c1, c2, c3 = st.columns(3, gap="medium")
    anio = int(c1.number_input("Año", min_value=2000, max_value=2100, value=hoy.year, step=1, key="h_anio"))
    mes = MESES.index(c2.selectbox("Mes", MESES, index=hoy.month - 1, key="h_mes")) + 1
    cuantos = c3.selectbox("Meses en el resumen", [6, 12, 24], index=1, key="h_cuantos")

# ---------------------------------------------------------------- resumen por mes
resumen = pl.resumen_por_mes(anio, mes, cuantos)
tabla = pd.DataFrame([{"Mes": f"{r['mes']:02d}/{r['anio']}", "Ingresos": r["ingresos"], "Gastos": r["gastos"], "Ahorro": r["ahorro"]} for r in resumen])

with tarjeta("Resumen por mes", key="hist_resumen"):
    if not any(r["ingresos"] or r["gastos"] for r in resumen):
        st.info("No hay movimientos en estos meses.")
    else:
        st.line_chart(tabla.set_index("Mes")[["Ingresos", "Gastos"]])
        mostrar = tabla.copy()
        for col in ("Ingresos", "Gastos", "Ahorro"):
            mostrar[col] = mostrar[col].map(dinero)
        st.dataframe(mostrar.iloc[::-1], hide_index=True, width="stretch")      # el mes mas nuevo arriba

# ---------------------------------------------------------------- detalle del mes
st.subheader(f"Detalle de {MESES[mes - 1].lower()} de {anio}")
t_gastos, t_ingresos, t_ahorro = st.tabs(["Gastos", "Ingresos", "Ahorro"])

with t_gastos:
    categoria = st.selectbox("Categoría", ["Todas"] + pl.todas_las_categorias(), key="h_cat")
    gastos = pl.gastos_del_mes(anio, mes)
    if categoria != "Todas":
        gastos = [g for g in gastos if g["categoria"] == categoria]
    if not gastos:
        st.info("No hay gastos para este mes y categoría.")
    else:
        st.dataframe(pd.DataFrame([{"Día": g["dia"], "Descripción": g["descripcion"], "Tipo": g["general"],
                                    "Categoría": g["categoria"], "Monto": dinero(g["monto"])} for g in gastos]),
                     hide_index=True, width="stretch")
        st.caption(f"{len(gastos)} gastos · total {dinero(sum(g['monto'] for g in gastos))}")

with t_ingresos:
    ingresos = pl.ingresos_del_mes(anio, mes)
    if not ingresos:
        st.info("No hay ingresos para este mes.")
    else:
        st.dataframe(pd.DataFrame([{"Día": i["dia"], "Descripción": i["descripcion"], "Tipo": i["tipo"],
                                    "Monto": dinero(i["monto"])} for i in ingresos]),
                     hide_index=True, width="stretch")
        st.caption(f"{len(ingresos)} ingresos · total {dinero(sum(i['monto'] for i in ingresos))}")

with t_ahorro:
    st.markdown("**Saldo de las cuentas al terminar el mes**")
    cuentas = pl.cuentas_ahorro_detalle(anio, mes)
    if not cuentas:
        st.info("Todavía no hay cuentas de ahorro.")
    else:
        st.dataframe(pd.DataFrame([{"Cuenta": c["nombre"], "Saldo": dinero(c["saldo"])} for c in cuentas]),
                     hide_index=True, width="stretch")
    st.markdown("**Movimientos del mes**")
    movimientos = [m for m in pl.movimientos_ahorro() if m["fecha"][0] == anio and m["fecha"][1] == mes]
    if not movimientos:
        st.info("No hubo movimientos de ahorro este mes.")
    else:
        st.dataframe(pd.DataFrame([{"Día": m["fecha"][2], "Tipo": m["tipo"], "Detalle": m["detalle"],
                                    "Monto": dinero(m["monto"]) if m["monto"] is not None else "—"} for m in movimientos]),
                     hide_index=True, width="stretch")