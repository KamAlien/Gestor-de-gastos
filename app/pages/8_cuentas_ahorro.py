import datetime as dt
import altair as alt
import pandas as pd 
import streamlit as st
import puente_prolog as pl
from config.screen.tarjetas import aplicar_tarjetas, tarjeta
from config.screen.alertas_ui import mostrar_alertas

aplicar_tarjetas()

MUT = "#5A6B7B"
COLORES = ["#0E9F6E", "#2F4BDB", "#E8833A", "#7C8FA3", "#0F5C75", "#4B2E9A"]
hoy = dt.date.today()

def dinero(n):
    n = round(n)
    return f"-${abs(n):,}" if n < 0 else f"${n:,}"


def pct(v):
    return f"{v:g}"


def caja(texto, nivel):
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[nivel]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{texto}</div>', unsafe_allow_html=True)


def fecha_texto(f):
    MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    return f"{f[2]} {MES[f[1] - 1]} {f[0]}"


st.title("Cuentas de ahorro")
st.caption("Tu dinero dividido en cuentas, con su saldo y su historial.")

zona_aviso = st.empty()
cuentas = pl.cuentas_ahorro_detalle(hoy.year, hoy.month)
glob = next((c for c in cuentas if c["global"]), None)

total = sum(c["saldo"] for c in cuentas)

POR_FILA = 3
for ini in range(0, len(cuentas), POR_FILA):
    fila = st.columns(POR_FILA, gap="small")
    for j, (col, c) in enumerate(zip(fila, cuentas[ini:ini+ POR_FILA])):
        with col:
            sub = "Se ajusta sola con lo que sobra" if c["global"] else c["descripcion"]
            with tarjeta(c["nombre"], sub, key = f"cuenta_{ini+j}"):
                color = "#C0392B" if c["saldo"] < 0 else "#0E1B2B"
                st.markdown(f'<div style="font-family:\'Space Grotesk\',Inter,sans-serif;font-size:30px;font-weight:700;'
                            f'line-height:1.1;color:{color}">{dinero(c["saldo"])}</div>', unsafe_allow_html=True)
                color_cuenta = COLORES[(ini + j) % len(COLORES)]
                ancho = min(max(c["porcentaje"], 0), 100)
                st.markdown(f'<div style="font-size:14px;margin-bottom:6px">{pct(c["porcentaje"])}% del ahorro</div>'
                            f'<div style="height:10px;border-radius:999px;background:#E6ECF1;overflow:hidden">'
                            f'<div style="width:{ancho}%;height:10px;border-radius:999px;background:{color_cuenta}"></div></div>',
                            unsafe_allow_html=True)
                if c["global"]:
                    st.caption("No se puede renombrar ni eliminar")
                elif st.button("Eliminar", key = f"del_{c['cat']}_{c['sub']}"):
                    if pl.eliminar_cuenta_ahorro(hoy.year, hoy.month, hoy.day, c["cat"], c["sub"]):
                        st.session_state["aviso"] = ("success", f"Cuenta «{c['nombre']}» eliminada.")
                    else:
                        st.session_state["aviso"] = ("error", f"**No se eliminó «{c['nombre']}».** Solo se puede con saldo en 0.")
                    st.rerun()

with tarjeta("Alertas", "Avisos sobre tu ahorro: si el ahorro del mes queda por debajo de su meta o si una cuenta tiene saldo negtivo.", key="alertas_ahorro"):
    mostrar_alertas(hoy.year, hoy.month, ["low_savings", "negative_account"], vacio= "Sin alertas por ahora.")

izq, der = st.columns(2, gap = "medium")

with izq:
    with tarjeta("Cómo han crecido", f"Saldo al cierre de cada mes. Total hoy: {dinero(total)}.", key = "ahorro_grafica"):
        filas = pl.historial_saldos(hoy.year, hoy.month, 6)
        if filas:
            df = pd.DataFrame(filas)
            orden = list(dict.fromkeys(df["mes"]))
            nombres = list(dict.fromkeys(df["cuenta"]))
            lineas = (alt.Chart(df).mark_line(point=True, strokeWidth=3)
                      .encode(x=alt.X("mes:N", sort=orden, title=None, axis=alt.Axis(labelAngle=0)),
                              y=alt.Y("saldo:Q", title=None),
                              color=alt.Color("cuenta:N", title=None,
                              scale=alt.Scale(domain=nombres, range=[COLORES[i % len(COLORES)] for i in range(len(nombres))])),
                              tooltip=["mes", "cuenta", alt.Tooltip("saldo:Q", format=",.0f")]))
            st.altair_chart(lineas.configure(background="transparent").configure_view(stroke=None), width="stretch")
        else:     
            st.caption("Todavía no hay cuentas.")
with der:
    with tarjeta("Transferir entre cuentas", "No puedes pasar más de lo que tiene la cuenta de origen.", key = "ahorro_transferir"):
        etiquetas = {f"{c['nombre']} ({dinero(c['saldo'])})": (c["cat"], c["sub"]) for c in cuentas}
        nombres_op = list(etiquetas)
        with st.form("form_tranferencia", border=False, clear_on_submit=True):
            a, b = st.columns(2)
            origen = a.selectbox("Desde", nombres_op, key="tr_origen")
            destino = b.selectbox("Hacia", nombres_op, index=min(1, len(nombres_op) - 1), key = "tr_destino")
            c1, c2 = st.columns(2)
            monto = c1.number_input("Monto", min_value=0.0, step = 10.0, key="tr_monto")
            fecha = c2.date_input("Fecha", value = hoy, key = "tr_fecha")
            enviar = st.form_submit_button("Transferir", type = "primary", width="stretch")

        if enviar:
            if origen == destino:
                st.session_state["aviso"] = ("error", "**No se transfirió.** Elige 2 cuentas distintas.")
            elif monto <= 0:
                st.session_state["aviso"] = ("error", "**No se transfirió.** El monto debe de ser mayor que 0.")
            elif pl.transferir_dinero(fecha.year, fecha.month, fecha.day, etiquetas[origen], etiquetas[destino], monto):
                st.session_state["aviso"] = ("success", f"Transferencia de {dinero(monto)} registrada.")
            else:
                st.session_state["aviso"] = ("error", "**No se transfirió.** Prolog rechazó los datos: revisa el saldo de la cuenta de origen y la fecha.")
            st.rerun()

izq2, der2 = st.columns(2, gap = "large")

with izq2:
    with tarjeta("Nueva cuenta de ahorro", key = "ahorro_nueva"):
        with st.form("form_cuenta", border=False, clear_on_submit=True):
            a, b = st.columns([1,2], gap = "small")
            categoria = a.selectbox("Categoría", pl.categorias_gasto(), key= "nc_cat")
            nombre = b.text_input("Nombre de la cuenta", placeholder="ej. ropa", key = "nc_nombre")
            descripcion = st.text_input("Descripción", placeholder="Para qué es", key = "nc_desc")
            c1, c2 = st.columns(2)
            porcentaje = c1.number_input("Porcentaje del ahorro", min_value=0.0, max_value = 100.0, step = 1.0, key="nc_pct")
            fecha_c = c2.date_input("Desde", value = hoy, key = "nc_fecha")
            crear = st.form_submit_button("Crear cuenta", type = "primary", width="stretch")
        if glob:
            caja(f"Máximo <strong>{pct(glob['porcentaje'])}%</strong>: lo que hoy tiene la cuenta global. La global se reajusta sola.", "info")
        if crear:
            if not nombre.strip():
                st.session_state["aviso"] = ("error", "**No se creó.** El nombre no puede estar vacío.")
            elif pl.crear_cuenta_ahorro(fecha_c.year, fecha_c.month, fecha_c.day, categoria, nombre.strip(), descripcion.strip(), porcentaje):
                st.session_state["aviso"] = ("success", f"Cuenta «{categoria} · {nombre.strip()}» creada.")
            else:
                st.session_state["aviso"] = ("error", "**No se creó.** Prolog rechazó los datos: el nombre ya existe o el porcentaje no cabe.")
            st.rerun()

with der2:
    with tarjeta("Ajuste manual", "Para corregir un saldo (por ejemplo, dinero retirado en efectivo).", key = "ahorro_ajuste"):
        with st.form("form_ajuste", border= False, clear_on_submit=True):
            a, b = st.columns(2)
            monto_a = a.number_input("Monto (+ o -)", step = 10.0, key = "aj_monto")
            fecha_a = b.date_input("Fecha", value = hoy, key="aj_fecha")
            ajustar = st.form_submit_button("Registrar ajuste", type = "primary", width = "stretch")
        if ajustar:
            if monto_a == 0:
                st.session_state["aviso"] = ("error", "**No se registró.** El monto no puede ser 0.")
            elif pl.ajustar_ahorro(fecha_a.year, fecha_a.month, fecha_a.day, monto_a):
                st.session_state["aviso"] = ("success", f"Ajuste de {dinero(monto_a)} registrado.")
            else:
                st.session_state["aviso"] = ("error", "**No se registró.** Prolog rechazó los datos.")
            st.rerun()

with tarjeta("Movimientos", "Transferencias, ajustes y cambios de porcentaje, del más nuevo al más viejo.", key = "ahorro_movs"):
    ANCHOS = [1.3, 1.4, 4, 1.3, 1.2]
    for c, t in zip(st.columns(ANCHOS), ["Fecha", "Tipo", "Detalle", "Monto", ""]):
        c.caption(t)
    movs = pl.movimientos_ahorro()
    for i, m in enumerate(movs):
        c = st.columns(ANCHOS, vertical_alignment="center")
        c[0].write(fecha_texto(m["fecha"]))
        c[1].write(m["tipo"])
        c[2].write(m["detalle"])
        c[3].write("-" if m["monto"] is None else dinero(m["monto"]))
        if m["tipo"] == "Ajuste" and c[4].button("Eliminar", key = f"mov_del_{i}"):
            if pl.eliminar_ajuste_ahorro(*m["fecha"], m["monto"]):
                st.session_state["aviso"] = ("success", "Ajuste eliminado.")
            else:
                st.session_state["aviso"] = ("error", "**No se eliminó el ajuste.**")
            st.rerun()
    if not movs:
        st.caption("Todavía no hay movimientos.")
aviso = st.session_state.pop("aviso", None)
if aviso:
    getattr(zona_aviso, aviso[0])(aviso[1])
