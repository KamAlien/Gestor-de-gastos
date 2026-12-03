"""Resumen del mes: lo que entró, lo que salió, la regla 50/30/20 y los avisos.
Nada de esto se guarda: Prolog lo calcula cada vez que se abre la página."""
import datetime as dt
import pandas as pd
import altair as alt
import streamlit as st
import puente_prolog as pl
from config.screen.categorias_ui import chip, color
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
         "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
INK, MUT, PALE, SLATE = "#0E1B2B", "#5A6B7B", "#D5DDE4", "#7C8FA3"


# ------------------------------------------------------------------ utilidades
def dinero(n):
    return f"${n:,.0f}"


def mes_anterior(a, m):
    return (a - 1, 12) if m == 1 else (a, m - 1)


def enlace(ruta, texto):
    """page_link que no rompe la página si la ruta no existe en tu menú."""
    try:
        st.page_link(ruta, label=texto)
    except Exception:
        pass


def pill(texto, bueno=None):
    bg, fg = {True: ("#DDF4EA", "#0A6B49"), False: ("#FCE6E4", "#A12720"), None: ("#E8EDF1", "#3F4F5F")}[bueno]
    return (f'<span style="display:inline-block;padding:3px 10px;border-radius:999px;background:{bg};'
            f'color:{fg};font-size:12px;font-weight:600;white-space:nowrap">{texto}</span>')


st.markdown("<style>[class*='st-key-card_kpi_']{min-height:172px}</style>", unsafe_allow_html=True)


def kpi(titulo, valor, pills):
    with tarjeta(titulo, key=f"kpi_{titulo.replace(' ', '_').lower()}"):
        st.markdown(f'<div style="font-family:\'Space Grotesk\',sans-serif;font-size:34px;font-weight:700;'
                    f'color:{INK};line-height:1.1;margin-top:-6px">{valor}</div>'
                    f'<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">{"".join(pills)}</div>',
                    unsafe_allow_html=True)


def barra(pct, col, alto=12):
    pct = max(0, min(100, pct))
    return (f'<div style="background:#E8EDF1;border-radius:999px;height:{alto}px;overflow:hidden">'
            f'<div style="width:{pct}%;height:100%;background:{col};border-radius:999px"></div></div>')


def aviso(texto, tipo):
    bg, fg = {"warn": ("#FCEBDD", "#7A3608"), "ok": ("#DDF4EA", "#0A6B49"), "error": ("#FCE6E4", "#A12720")}[tipo]
    st.markdown(f'<div style="background:{bg};color:{fg};padding:12px 14px;border-radius:10px;'
                f'font-size:14px;line-height:1.5;margin-bottom:8px">{texto}</div>', unsafe_allow_html=True)


# --------------------------------------------------------------- elegir el mes
hoy = dt.date.today()
opciones, a, m = [], hoy.year, hoy.month
for _ in range(12):
    opciones.append((a, m))
    a, m = mes_anterior(a, m)

top_izq, top_der = st.columns([2, 1], vertical_alignment="bottom")
elegido = top_der.selectbox("Mes", opciones, format_func=lambda am: f"{MESES[am[1] - 1]} {am[0]}", key="r_mes")
anio, mes = elegido
ant_a, ant_m = mes_anterior(anio, mes)
nom_ant = MESES[ant_m - 1].lower()

info = pl.informe_mes(anio, mes)
prev = pl.informe_mes(ant_a, ant_m)
usuario = pl.obtener_usuario()
nombre = usuario[0] if usuario else ""

top_izq.title(f"{MESES[mes - 1]} {anio}")
saludo = f"Hola, {nombre}. " if nombre else ""
top_izq.caption(f"{saludo}Llevas {dinero(info['gastos'])} gastados y {dinero(info['ahorro'])} ahorrados este mes.")

ingresos, gastos, ahorro = info["ingresos"], info["gastos"], info["ahorro"]
if ingresos == 0 and gastos == 0:
    st.info("Todavía no hay movimientos en este mes. Registra algo en las páginas de Registro.")
    st.stop()

# ------------------------------------------------------------------ 4 números
cuentas = pl.cuentas_ahorro(anio, mes)
acumulado = sum(c["saldo"] for c in cuentas)

d_ing = ingresos - prev["ingresos"]
pill_ing = pill(f"{'+' if d_ing > 0 else ''}{dinero(d_ing)} vs {nom_ant}" if d_ing else f"= {nom_ant}", True if d_ing > 0 else (False if d_ing < 0 else None))
if prev["gastos"]:
    d_gas = (gastos - prev["gastos"]) * 100 / prev["gastos"]
    pill_gas = pill(f"{d_gas:+.1f}% vs {nom_ant}".replace("-", "−"), d_gas <= 0)
else:
    pill_gas = pill("sin mes anterior")
pct_ahorro = ahorro * 100 / ingresos if ingresos else 0

k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi("Ingresos", dinero(ingresos), [pill_ing, pill(f"{pl.numero_ingresos(anio, mes)} ingresos")])
with k2:
    kpi("Gastos", dinero(gastos), [pill_gas, pill(f"{pl.numero_gastos(anio, mes)} movimientos")])
with k3:
    kpi("Ahorro del mes", dinero(ahorro), [pill(f"{pct_ahorro:.0f}% del ingreso", pct_ahorro >= 0)])
with k4:
    kpi("Ahorro acumulado", dinero(acumulado), [pill(f"{len(cuentas)} cuentas")])

# ------------------------------------------ a dónde fue + ingresos y gastos
c_izq, c_der = st.columns([5, 7])

metas = {c: p for c, p in pl.metas_categorias().items() if p}
por_cat = dict(info["por_categoria"])
sin_asignar = max(ingresos - gastos - max(ahorro, 0), 0)
partes = [(c, v) for c, v in por_cat.items() if v] + [("ahorro", max(ahorro, 0)), ("Sin asignar", sin_asignar)]
partes = [(c, v) for c, v in partes if v > 0]
colores = {c: (PALE if c == "Sin asignar" else color(c)) for c, _ in partes}

with c_izq:
    with tarjeta("A dónde fue tu ingreso", f"{MESES[mes - 1]} {anio}, frente a la regla 50/30/20.", key="donut"):
        df = pd.DataFrame([{"concepto": c, "monto": v} for c, v in partes])
        arco = (alt.Chart(df).mark_arc(innerRadius=62, outerRadius=96)
                .encode(theta=alt.Theta("monto:Q", stack=True),
                        color=alt.Color("concepto:N", legend=None,
                                        scale=alt.Scale(domain=[c for c, _ in partes], range=[colores[c] for c, _ in partes])),
                        tooltip=["concepto", alt.Tooltip("monto:Q", format=",.0f")]))
        centro = (alt.Chart(pd.DataFrame({"t": [dinero(ingresos)], "s": ["ingreso"]}))
                  .mark_text(fontSize=22, fontWeight="bold", color=INK, dy=-6).encode(text="t:N",
                                                                                     x=alt.value(105), y=alt.value(105)))
        sub = (alt.Chart(pd.DataFrame({"s": ["ingreso"]}))
               .mark_text(fontSize=12, color=MUT, dy=14).encode(text="s:N", x=alt.value(105), y=alt.value(105)))
        st.altair_chart((arco + centro + sub).properties(width=210, height=210)
                        .configure(background="transparent").configure_view(stroke=None), width="content")
        for c, v in partes:
            etiqueta = "Necesidades" if c == "necesidad" else ("Deseos" if c == "deseo" else c.capitalize())
            pct = v * 100 / ingresos if ingresos else 0
            meta = f" · meta {metas[c]}%" if c in metas else ""
            meta_txt = f'<div style="color:{MUT};font-size:12px">meta {metas[c]}%</div>' if c in metas else ""
            st.markdown(f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:14px;padding:5px 0">'
                        f'<div style="display:flex;align-items:center;gap:8px"><span style="width:10px;height:10px;border-radius:3px;'
                        f'background:{colores[c]};flex:none"></span><div>{etiqueta}{meta_txt}</div></div>'
                        f'<div style="text-align:right;white-space:nowrap"><strong>{dinero(v)}</strong>'
                        f'<div style="color:{MUT};font-size:12px">{pct:.0f}%</div></div></div>',
                        unsafe_allow_html=True)

with c_der:
    with tarjeta("Ingresos y gastos", "Últimos seis meses.", key="barras"):
        puntos, a, m = [], anio, mes
        for _ in range(6):
            d = pl.informe_mes(a, m)
            for nombre_c, valor in (("Ingresos", d["ingresos"]), ("Gastos", d["gastos"])):
                puntos.append({"mes": MESES[m - 1][:3], "orden": a * 12 + m, "concepto": nombre_c, "monto": valor})
            a, m = mes_anterior(a, m)
        dfb = pd.DataFrame(puntos).sort_values("orden")
        orden = list(dict.fromkeys(dfb["mes"]))
        barras = (alt.Chart(dfb).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                  .encode(x=alt.X("mes:N", sort=orden, title=None, axis=alt.Axis(labelAngle=0)),
                          xOffset="concepto:N", y=alt.Y("monto:Q", title=None),
                          color=alt.Color("concepto:N", legend=alt.Legend(title=None, orient="top", direction="horizontal"),
                                          scale=alt.Scale(domain=["Ingresos", "Gastos"], range=[INK, SLATE])),
                          tooltip=["mes", "concepto", alt.Tooltip("monto:Q", format=",.0f")])
                  .properties(height=300).configure(background="transparent").configure_view(stroke=None))
        st.altair_chart(barras, width="stretch")

# -------------------------------------------- regla 50/30/20 + últimos gastos
r_izq, r_der = st.columns([1, 2])

with r_izq:
    with tarjeta("Regla 50/30/20", "Lo gastado en cada grupo frente a su presupuesto.", key="regla"):
        total_metas = sum(metas.values()) or 1
        segmentos = "".join(
            f'<div style="flex:{p};background:{color(c)};color:#fff;font-size:12px;font-weight:700;padding:7px 10px">{p}%</div>'
            for c, p in metas.items())
        st.markdown(f'<div style="display:flex;border-radius:10px;overflow:hidden;gap:2px">{segmentos}</div>',
                    unsafe_allow_html=True)
        for c, p in metas.items():
            real = ahorro if c == "ahorro" else por_cat.get(c, 0)
            presup = ingresos * p / 100
            queda = presup - real
            pct_real = real * 100 / ingresos if ingresos else 0
            texto_queda = (f'<span style="color:{MUT}">Quedan {dinero(queda)}</span>' if queda >= 0 else
                           f'<span style="color:#A12720;font-weight:600">Te pasaste {dinero(-queda)}</span>')
            if c == "ahorro" and queda > 0:
                texto_queda = f'<span style="color:{MUT}">Faltan {dinero(queda)} para tu meta</span>'
            st.markdown(
                f'<div style="margin-top:10px"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px">'
                f'<span>{chip(c)} <span style="color:{MUT};font-size:13px">{pct_real:.0f}% del ingreso</span></span>'
                f'<span style="font-size:14px"><strong>{dinero(real)}</strong> de {dinero(presup)}</span></div>'
                f'<div style="margin:8px 0 4px">{barra(real * 100 / presup if presup else 0, color(c))}</div>'
                f'<div style="font-size:13px">{texto_queda}</div></div>', unsafe_allow_html=True)

with r_der:
    with tarjeta("Últimos gastos", key="ultimos"):
        enlace("pages/1_gastos.py", "Registrar gasto")
        filas = pl.ultimos_gastos(5)
        if not filas:
            st.info("Todavía no hay gastos.")
        else:
            ANCHOS = [1, 2.4, 1.8, 1.2]
            for cc, t in zip(st.columns(ANCHOS), ["Fecha", "Descripción", "Categoría", "Monto"]):
                cc.caption(t)
            for g in filas:
                cc = st.columns(ANCHOS, vertical_alignment="center")
                cc[0].write(f"{g['dia']} {MESES[g['mes'] - 1][:3].lower()}")
                cc[1].write(g["descripcion"])
                cc[2].markdown(chip(g["categoria"]), unsafe_allow_html=True)
                cc[3].write(dinero(g["monto"]))

    with tarjeta("Avisos", key="avisos"):
        hay = False
        pend = pl.gastos_pendientes(anio, mes)
        if pend:
            hay = True
            aviso(f"{pend} gasto{'s' if pend > 1 else ''} no se pudo clasificar solo. Elige su categoría en la página de Gastos.", "warn")
        for c, p in metas.items():
            if c != "ahorro" and ingresos and por_cat.get(c, 0) > ingresos * p / 100:
                hay = True
                aviso(f"Superaste tu presupuesto de {c} en {dinero(por_cat[c] - ingresos * p / 100)}.", "error")
        comp = pl.comparar(anio, mes).get("gastos")
        if comp:
            hay = True
            aviso(comp["mensaje"], "ok" if comp["diferencia"] <= 0 else "warn")
        if not hay:
            st.caption("Sin avisos por ahora.")

    with tarjeta("Cuentas de ahorro", key="cuentas"):
        enlace("pages/5_plan_de_ahorro.py", "Ver cuentas")
        if not cuentas:
            st.caption("Todavía no tienes cuentas de ahorro.")
        for cu in cuentas:
            c1, c2 = st.columns([2, 1])
            c1.write(cu["nombre"])
            c2.markdown(f"<div style='text-align:right'>{dinero(cu['saldo'])}</div>", unsafe_allow_html=True)
