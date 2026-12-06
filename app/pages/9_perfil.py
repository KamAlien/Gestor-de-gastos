import streamlit as st
import puente_prolog as pl
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

MUT = "#5A6B7B"

def caja(texto, nivel):
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[nivel]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{texto}</div>', unsafe_allow_html=True)


def pastilla(texto, bueno):
    bg, fg = ("#DDF4EA", "#0A6B49") if bueno else ("#FCEBDD", "#7A3608")
    return (f'<span style="display:inline-block;padding:2px 8px;border-radius:999px;background:{bg};color:{fg};'
            f'font-size:12px;font-weight:600;white-space:nowrap">{texto}</span>')


def avatar(nombre):
    iniciales = "".join(p[0] for p in nombre.split()[:2]).upper() or "?"
    return ('<div style="width:96px;height:96px;border-radius:50%;padding:4px;'
            'background:linear-gradient(135deg,#2F4BDB,#E8833A,#0E9F6E);display:flex">'
            '<div style="flex:1;border-radius:50%;background:linear-gradient(#DCE3FB,#FCEBDD);display:flex;'
            'align-items:center;justify-content:center;font-family:\'Space Grotesk\',Inter,sans-serif;'
            f'font-size:34px;font-weight:700;color:#0E1B2B">{iniciales}</div></div>')

st.title("Perfil y datos")
st.caption("Tus datos personales y el estado de lo que se guarda")

zona_aviso = st.empty()
usuario = pl.obtener_usuario()
nombre_guardado, edad_guardada, correo_guardado = usuario if usuario else ("", 18, "")

izq, der = st.columns([1, 2], gap="large")
with izq:
    with tarjeta("Tu perfil", key = "perfil_datos"):
        st.markdown(avatar(nombre_guardado), unsafe_allow_html=True)
        with st.form("form_perfil", border = False):
            nombre = st.text_input("Nombre", value = nombre_guardado, key = "pf_nombre")
            c1, c2 = st.columns([1, 2])
            edad = c1.number_input("Edad", min_value= 1, max_value=120, value = max(edad_guardada, 1), step = 1, key = "pf_edad")
            correo = c2.text_input("Correo", value = correo_guardado, key = "pf_correo")
            guardar = st.form_submit_button("Guardar perfil", type = "primary", width="stretch")
        caja("La edad debe ser un número entero mayor que 0, y el correo debe ser un texto.", "info")
        if guardar:
            if not nombre.strip():
                st.session_state["aviso"] = ("error", "**No se guardó.** El nombre no puede estar vacío.")
            elif pl.guardar_usuario(nombre.strip(), int(edad), correo.strip()):
                st.session_state["aviso"] = ("success", "Perfil guardado.")
            else:
                st.session_state["aviso"] = ("error", "**No se guardó.** Prolog rechazó los datos: revisa el nombre, la edad y el correo.")
            st.rerun()

with der:
    with tarjeta("Tud datos", "Todo vive en la carpeta data/ de este equipo.", key = "perfil_archivos"):
        ANCHOS = [2.4, 2.4, 1, 1.6]
        for c, t in zip(st.columns(ANCHOS), ["Archivo", "Que guarda", "Filas", "Estado"]):
            c.caption(t)
        for f in pl.estado_datos():
            c = st.columns(ANCHOS, vertical_alignment= "center")
            c[0].markdown(f"`data/{f['archivo']}`")
            c[1].write(f["que"])
            c[2].write(str(f["filas"]))
            c[3].markdown(pastilla("guardado", True) if f["guardado"] else pastilla("sin archivo", False), unsafe_allow_html=True)
            b1, b2 = st.columns(2)
        if b1.button("Guardar todo ahora", key = "pf_guardar_todo", type = "primary", width="stretch"):
            if pl.guardar_todo():
                st.session_state["aviso"] = ("success", "Todo guardado en la carpeta data/.")
            else:
                st.session_state["aviso"] = ("error", "**No se pudo guardar todo.**")
            if b2.button("Recargar desde los archivos", key="pf_recargar", width="stretch"):
                if pl.recargar_todo():
                    st.session_state["aviso"] = ("success", "Datos recargados desde los archivos.")
                else:
                    st.session_state["aviso"] = ("error", "**No se pudo recargar.**")
                st.rerun()
            st.markdown(f'<p style="margin:0;font-size:13px;line-height:1.5;color:{MUT}">Cada cambio ya se guarda solo. '
                'Estos botones son por si quieres forzarlo o volver a leer los archivos.</p>', unsafe_allow_html=True)
aviso = st.session_state.pop("aviso", None)
if aviso:
    getattr(zona_aviso, aviso[0])(aviso[1])