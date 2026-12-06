import datetime as dt
import pandas as pd
import streamlit as st
import puente_prolog as pl
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

hoy = dt.date.today()

def dinero(n):
    return f"-${abs(n):,.2f}" if n < 0 else f"${n:,.2f}"

def caja(texto, nivel):
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[nivel]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{texto}</div>', unsafe_allow_html=True)

def duracion_texto(total):
    anios, meses = divmod(int(total), 12)
    partes = []
    if anios:
        partes.append(f"{anios} año" + ("s" if anios !=  1 else ""))
    if meses:
        partes.append(f"{meses} mes" + ("es" if meses != 1 else ""))
    return " y ".join(partes) or "0 meses"

categorias = pl.categorias_gasto()


def orden_inicial():
    """Categorías de gasto con presupuesto, de menor a mayor porcentaje (lo más prescindible primero).
    La primera se puede recortar hasta 50 %, las demás hasta 10 %."""
    detalle = {c["nombre"]: c["porcentaje"] for c in pl.categorias_detalle()}
    nombres = [n for n in categorias if detalle.get(n, 0) > 0]
    nombres.sort(key=lambda n: detalle[n])
    return [(n, 50 if i == 0 else 10) for i, n in enumerate(nombres)]


if "plan_orden" not in st.session_state:
    inicial = orden_inicial()
    st.session_state.plan_orden = [n for n, _ in inicial]
    for n, p in inicial:
        st.session_state.setdefault(f"plan_max_{n}", p)
st.session_state.plan_orden = [c for c in st.session_state.plan_orden if c in categorias]

def subir(i):
    o = st.session_state.plan_orden
    if i > 0:
        o[i - 1], o[i] = o[i], o[i - 1]

def bajar(i):
    o = st.session_state.plan_orden
    if i < len(o) - 1:
        o[i + 1], o[i] = o[i], o[i + 1]

def quitar(i):
    st.session_state.plan_orden.pop(i)

def agregar():
    c = st.session_state.plan_nueva
    if c and c not in st.session_state.plan_orden:
        st.session_state.plan_orden.append(c)
        st.session_state.setdefault(f"plan_max_{c}", 20)
    st.session_state.plan_nueva = None

st.title("Plan de Ahorro")
st.caption("Dime cuánto quieres ahorrar y en cuánto tiempo; yo busco de dónde recortar.")

with tarjeta("Tu meta", "Puedes poner años, meses o ambos", key = "plan_meta_card"):
    c1, c2, c3 = st.columns(3, gap = "medium")
    meta = c1.number_input("Cuánto quieres ahorrar ($)", min_value = 0.0, value = 1000.0, step = 100.0, key = "plan_meta")
    anios = c2.number_input("Años", min_value=0, max_value=50, value=0, step=1, key = "plan_anios")
    meses = c3.number_input("Meses", min_value=0, max_value=600, value = 3, step = 1, key = "plan_meses")

with tarjeta("Que puedo recortar", "Se recorta de arriba hacia abajo, hasta el máximo de cada una", key = "plan_orden_card"):
    orden = st.session_state.plan_orden
    if not orden:
        st.caption("Agrega al menos una categoria para poder recortar.")
    for i, cat in enumerate(orden):
        col_n, col_p, col_a, col_b, col_q = st.columns([3, 2, 1, 1, 1], vertical_alignment="center")
        col_n.markdown(f"**{i + 1}.** {cat}")
        col_p.number_input("Recortar hasta (%)", min_value = 0, max_value = 100, step = 5, key = f"plan_max_{cat}", label_visibility="collapsed")
        col_a.button("↑", key=f"plan_up{i}", on_click=subir, args = (i,), disabled= (i == 0))
        col_b.button("↓", key = f"plan_down_{i}", on_click=bajar, args=(i,), disabled=(i == len(orden) - 1))
        col_q.button("✕", key = f"plan_del_{i}", on_click=quitar, args = (i,))
    libres = [c for c in categorias if c not in orden]
    if libres:
        st.selectbox("Agregar categoría", libres, index=None, placeholder="Elige una para agregarla", key = "plan_nueva", on_change=agregar)
    st.caption("El % es lo maximo que se recortará de lo que sueles gastar al mes en esa categoría.")

total = pl.duracion_en_meses(int(anios), int(meses))
orden = st.session_state.plan_orden
prioridades = [(c, st.session_state.get(f"plan_max_{c}", 0)) for c in orden]

if total is None:
    caja("Pon al menos un mes o un año de duracion.", "warn")
    st.stop()
if meta <= 0:
    caja("La meta tiene que ser mayor que cero.", "warn")
    st.stop()
if not orden:
    caja("Agrega al menos una categoría de la que se pueda recortar.", "warn")
    st.stop()
if not pl.plan_valido(meta, total, prioridades):
    caja("Revisa los datos: la duración maxima es de 50 años y los porcentajes van de 0 a 100.", "error")
    st.stop()

plan = pl.plan_ahorro(hoy.year, hoy.month, meta, total, prioridades)
if plan is None:
    caja("No se pudo calcular el plan.", "error")
    st.stop()

st.subheader(f"Tu plan: {dinero(meta)} en {duracion_texto(total)}")
m1, m2, m3 = st.columns(3, gap = "medium")
m1.metric("Necesitas ahorrar al mes", dinero(plan["necesario"]))
m2.metric("Hoy ahorras al mes", dinero(plan["promedio"]))
m3.metric("Te falta al mes", dinero(plan["brecha"]))

estado = plan["estado"]
if estado == "no_data":
    caja("Todavia no hay meses anteriores con movimientos para calcular tu ritmo de ahorro. Registra ingresos y gastos y vuelve a esta página.", "info")

elif estado == "already":
    caja(f"Con tu ritmo actual ya llegas: ahorras más de lo que necesitas cada mes. No hace falta recortar nada.", "ok")

elif estado == "with_cuts":
    caja(f"Llegas a tu meta en {duracion_texto(total)} si recortas lo que ves abajo.", "ok")

elif estado == "more_months":
    posible = plan["promedio"] + (plan["brecha"] - plan["falta"])
    nuevo_total = total + int(plan["extra"])
    caja(f"Aun recortando al máximo ahorrarías {dinero(posible)} al mes y no alcanza para {duracion_texto(total)}. Necesitarías <b>{duracion_texto(int(plan['extra']))} más</b> (en total, {duracion_texto(nuevo_total)}).", "warn")

elif estado == "impossible":
    caja("Con tus gastos actuales no queda dinero para ahorrar, ni siquiera recortando. Prueba con una meta menor o aumenta el máximo de recorte.", "error")

if plan["brecha"] > 0 and plan["recortes"] and estado != "no_data":
    con_gasto = [r for r in plan["recortes"] if r ["gasto"] > 0]
    sin_gasto = [r["categoria"] for r in plan["recortes"] if r["gasto"] <= 0]
    st.markdown("#### Qué recortar")
    if con_gasto:
        filas = [{"Categoría": r["categoria"],
                  "Gastas al mes": dinero(r["gasto"]),
                  "Puedes recortar hasta": dinero(r["maximo"]),
                  "Recorte propuesto": dinero(r["recorte"]),
                  "Nuevo presupuesto": dinero(r["nuevo"])} for r in plan["recortes"]]
        st.dataframe(pd.DataFrame(filas), hide_index=True, use_container_width=True)
    else:
        st.caption("Ninguna de las categorías elegidas tiene gastos que se puedan recortas.")
    if sin_gasto:
        st.caption("Sin gasto que recortar en: " + ", ".join(sin_gasto) + ".")

if plan["meses_base"]:
    n = plan["meses_base"]
    unidad = "mes" if n == 1 else "meses"
    st.caption(f"Se calcula con el promedio de los últimos {n} {unidad} con datos.")
    if n < 3:
        st.caption("Hay pocos meses de historial, asi que el resultado puede cambiar mucho cuando registres más movimientos. ")