"""Pagina de historial: tus gastos por año, por mes y por dia."""
import calendar
import datetime as dt
import altair as alt
import pandas as pd
import streamlit as st
import puente_prolog as pl
from config.screen.categorias_ui import chip, color
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
CORTOS = [m[:3] for m in MESES]
DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
INICIALES = ["L", "M", "X", "J", "V", "S", "D"]
VISTAS = ["Año", "Mes", "Día"]
AZUL, NARANJA, VERDE, OSCURO = "#2F4BDB", "#E8833A", "#0E9F6E", "#0F1C2E"
# nivel de gasto de un dia -> (fondo, texto)
NIVELES = [("#F1F5F9", "#64748B"), ("#DDE4FA", "#1E2F8A"), ("#B8C4F4", "#1E2F8A"), ("#7A8DEA", "#FFFFFF"), (AZUL, "#FFFFFF")]

hoy = dt.date.today()


def dinero(n):
    return f"-${abs(n):,.0f}" if n < 0 else f"${n:,.0f}"


# ---------------------------------------------------------------- estado
st.session_state.setdefault("h_anio", hoy.year)

cabecera, filtro = st.columns([5, 1], vertical_alignment="top")
with cabecera:
    st.title("Historial")
    st.caption("Revisa tus gastos por año, por mes y por día.")
anio = int(filtro.selectbox("Año", list(range(2020, hoy.year + 2)), key="h_anio"))

resumen = pl.resumen_por_mes(anio, 12, 12)                       # los 12 meses del año
con_datos = [r["mes"] for r in resumen if r["gastos"] or r["ingresos"]]
st.session_state.setdefault("h_mes", con_datos[-1] if con_datos else hoy.month)
mes = int(st.session_state["h_mes"])

vista = st.segmented_control("Vista", VISTAS, default="Mes", key="h_vista", label_visibility="collapsed") or "Mes"

por_dia = pl.gasto_por_dia(anio, mes)
if st.session_state.get("h_dia_de") != (anio, mes):               # al cambiar de mes, se elige el ultimo dia con gastos
    st.session_state["h_dia_de"] = (anio, mes)
    st.session_state["h_dia"] = max(por_dia) if por_dia else None
dia = st.session_state.get("h_dia")


def elegir_mes(n):
    st.session_state["h_mes"] = n


def elegir_dia(d):
    st.session_state["h_dia"] = d


# ---------------------------------------------------------------- piezas
def selector_de_meses():
    """Una fila de 12 botones; el mes elegido va oscuro."""
    with st.container(key="h_meses"):
        for n, col in enumerate(st.columns(12, gap="small"), start=1):
            col.button(CORTOS[n - 1], key=f"h_mes_{n}", on_click=elegir_mes, args=(n,), width="stretch",
                       type="primary" if n == mes else "secondary", disabled=(n not in con_datos and n != mes))


def tarjeta_del_anio():
    with tarjeta(f"{anio} de un vistazo", "Lo gastado cada mes. El mes elegido va en naranja.", key="h_anio_card"):
        df = pd.DataFrame({"Mes": CORTOS, "Gastos": [r["gastos"] for r in resumen],
                           "Elegido": [n == mes for n in range(1, 13)]})
        base = alt.Chart(df).encode(x=alt.X("Mes:N", sort=CORTOS, title=None, axis=alt.Axis(labelAngle=0)))
        barras = base.mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=24).encode(
            y=alt.Y("Gastos:Q", title=None),
            color=alt.condition(alt.datum.Elegido, alt.value(NARANJA), alt.value(AZUL)),
            tooltip=["Mes", alt.Tooltip("Gastos:Q", format="$,.0f")])
        linea = base.transform_filter(alt.datum.Gastos > 0).mark_line(color=VERDE, strokeWidth=2.5, point=alt.OverlayMarkDef(color=VERDE, fill="white", size=45)).encode(y="Gastos:Q")
        valores = base.transform_filter(alt.datum.Gastos > 0).mark_text(dy=-12, fontSize=11, color="#0F172A").encode(y="Gastos:Q", text=alt.Text("Gastos:Q", format=",.0f"))
        st.altair_chart((barras + linea + valores).properties(height=300), width="stretch")
        if con_datos:
            st.caption(f"Meses con datos: {MESES[con_datos[0] - 1].lower()} a {MESES[con_datos[-1] - 1].lower()}. Pulsa un mes para ver sus días.")
        else:
            st.caption("Todavía no hay movimientos en este año.")
        selector_de_meses()


CSS_GENERAL = """
<style>
.st-key-h_calendario button { min-height: 50px; padding: 2px; line-height: 1.15; border-radius: 10px !important;
    border: 1px solid transparent !important; box-shadow: none; }
.st-key-h_calendario button p { font-size: 13px; margin: 0; white-space: pre-line; text-align: center; }
.st-key-h_calendario [data-testid="stVerticalBlock"], .st-key-h_calendario [data-testid="stHorizontalBlock"] { gap: 6px; }
.st-key-h_meses button { min-height: 32px; padding: 0; border-radius: 8px !important; }
.st-key-h_meses button p { font-size: 11px; white-space: nowrap; overflow: visible; }
.st-key-h_meses [data-testid="stHorizontalBlock"] { gap: 4px; }
.hist-tabla th, .hist-tabla td { border: none !important; padding: 8px 8px; }
.hist-tabla tbody tr, .hist-tabla tfoot tr { border-bottom: 1px solid #EEF2F6; }
</style>
"""
st.markdown(CSS_GENERAL, unsafe_allow_html=True)


def css_del_calendario(nivel_de):
    """Pinta cada casilla segun cuanto se gasto ese dia."""
    reglas = []
    for d, nivel in nivel_de.items():
        fondo, texto = NIVELES[nivel]
        borde = f"box-shadow: 0 0 0 3px {OSCURO};" if d == dia else ""
        reglas.append(f".st-key-h_dia_{d} button {{ background: {fondo} !important; color: {texto} !important; {borde} }}"
                      f".st-key-h_dia_{d} button p {{ color: {texto} !important; }}")
    st.markdown("<style>" + "".join(reglas) + "</style>", unsafe_allow_html=True)


def tarjeta_del_calendario(con_selector_de_meses=False):
    with tarjeta(f"{MESES[mes - 1]} {anio}", "Cada casilla es un día; el color indica cuánto gastaste. Pulsa un día para ver el detalle.", key="h_calendario_card"):
        if con_selector_de_meses:
            selector_de_meses()
        st.markdown(f'<span style="background:#EDF1F4;color:#334155;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:600">'
                    f'{len(por_dia)} días con datos</span>', unsafe_allow_html=True)
        with st.container(key="h_calendario"):
            for col, inicial in zip(st.columns(7, gap="small"), INICIALES):
                col.markdown(f"<div style='text-align:center;font-size:12px;color:#64748B;font-weight:600'>{inicial}</div>", unsafe_allow_html=True)
            for semana in calendar.Calendar(firstweekday=0).monthdayscalendar(anio, mes):
                for col, d in zip(st.columns(7, gap="small"), semana):
                    if d == 0:
                        continue
                    monto = por_dia.get(d, 0)
                    texto = f"{d}\n${monto:,.0f}" if monto else f"{d}"
                    col.button(texto, key=f"h_dia_{d}", on_click=elegir_dia, args=(d,), width="stretch")
        leyenda = "".join(f'<span style="display:inline-block;width:18px;height:14px;border-radius:4px;background:{f};margin:0 3px"></span>' for f, _ in NIVELES[1:])
        st.markdown(f'<div style="font-size:12px;color:#64748B;margin-top:6px">Menos {leyenda} Más gasto</div>', unsafe_allow_html=True)


def tarjeta_del_dia():
    if dia is None:
        with tarjeta("Detalle del día", "Elige un día del calendario.", key="h_dia_card"):
            st.info("Este mes no tiene gastos.")
        return
    fecha = dt.date(anio, mes, dia)
    gastos = [g for g in pl.gastos_del_mes(anio, mes) if g["dia"] == dia]
    with tarjeta(f"{DIAS_SEMANA[fecha.weekday()].capitalize()} {dia} de {MESES[mes - 1].lower()}", "Qué gastaste ese día, por categoría.", key="h_dia_card"):
        if not gastos:
            st.info("No hay gastos ese día.")
            return
        filas = "".join(f"<tr><td>{g['descripcion']}</td><td>{g['general']}</td><td>{chip(g['categoria'])}</td>"
                        f"<td style='text-align:right'>{dinero(g['monto'])}</td></tr>" for g in gastos)
        total = sum(g["monto"] for g in gastos)
        st.markdown(f"""
        <table class="hist-tabla" style="width:100%;border-collapse:collapse;font-size:14px">
          <thead><tr style="color:#64748B;font-size:13px;text-align:left">
            <th style="padding:6px 8px">Descripción</th><th>General</th><th>Categoría</th><th style="text-align:right">Monto</th></tr></thead>
          <tbody>{filas}</tbody>
          <tfoot><tr style="border-top:1px solid #E2E8F0"><td colspan="3" style="padding:10px 8px;color:#64748B">Total del día</td>
            <td style="text-align:right;font-weight:700">{dinero(total)}</td></tr></tfoot>
        </table>""", unsafe_allow_html=True)


def barras_de_categorias(por_categoria):
    total = sum(por_categoria.values())
    html = ""
    for cat, monto in sorted(por_categoria.items(), key=lambda x: -x[1]):
        if monto <= 0:
            continue
        pct = 100 * monto / total
        html += (f'<div style="margin:14px 0 4px;display:flex;justify-content:space-between;align-items:center">{chip(cat)}'
                 f'<span><b>{dinero(monto)}</b> <span style="color:#64748B">{pct:.0f}%</span></span></div>'
                 f'<div style="background:#E8ECF4;border-radius:999px;height:10px"><div style="width:{pct:.1f}%;background:{color(cat)};'
                 f'border-radius:999px;height:10px"></div></div>')
    return total, html


def tarjeta_de_categorias(titulo, por_categoria, key):
    total, html = barras_de_categorias(por_categoria)
    with tarjeta(titulo, f"Total gastado: {dinero(total)}", key=key):
        if html:
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.info("No hay gastos para mostrar.")


def tarjeta_de_la_tabla():
    with tarjeta("Mes a mes", f"Ingresos, gastos y ahorro de {anio}.", key="h_tabla_card"):
        if not con_datos:
            st.info("Todavía no hay movimientos en este año.")
            return
        df = pd.DataFrame([{"Mes": MESES[r["mes"] - 1], "Ingresos": dinero(r["ingresos"]), "Gastos": dinero(r["gastos"]), "Ahorro": dinero(r["ahorro"])}
                           for r in resumen if r["ingresos"] or r["gastos"]])
        st.dataframe(df.iloc[::-1], hide_index=True, width="stretch")


# ---------------------------------------------------------------- las tres vistas
if vista != "Año":
    mayor = max(por_dia.values()) if por_dia else 0
    css_del_calendario({d: (0 if por_dia.get(d, 0) <= 0 else min(4, 1 + int(3.999 * por_dia[d] / mayor)))
                        for d in range(1, calendar.monthrange(anio, mes)[1] + 1)})

if vista == "Año":
    izq, der = st.columns(2, gap="large")
    with izq:
        tarjeta_del_anio()
    with der:
        tarjeta_de_la_tabla()
    del_anio = {}
    for r in resumen:
        if r["gastos"]:
            for cat, monto in pl.informe_mes(anio, r["mes"])["por_categoria"].items():
                del_anio[cat] = del_anio.get(cat, 0) + monto
    tarjeta_de_categorias(f"Por categoría en {anio}", del_anio, "h_cat_anio")

elif vista == "Mes":
    izq, der = st.columns(2, gap="large")
    with izq:
        tarjeta_del_anio()
    with der:
        tarjeta_del_calendario()
    izq, der = st.columns(2, gap="large")
    with izq:
        tarjeta_del_dia()
    with der:
        tarjeta_de_categorias(f"Por categoría en {MESES[mes - 1].lower()}", pl.informe_mes(anio, mes)["por_categoria"], "h_cat_mes")

else:
    izq, der = st.columns(2, gap="large")
    with izq:
        tarjeta_del_calendario(con_selector_de_meses=True)
    with der:
        tarjeta_del_dia()
