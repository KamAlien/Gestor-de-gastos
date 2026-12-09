import streamlit as st
import puente_prolog as pl
from config.screen.cards import apply_cards, card

apply_cards()

MUTED = "#5A6B7B"

def box(text, level):
    """Colored box with a message (level: ok, warn, error or info)."""
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[level]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{text}</div>', unsafe_allow_html=True)


def pill(text, good):
    """Small rounded label; green if good, orange if not."""
    bg, fg = ("#DDF4EA", "#0A6B49") if good else ("#FCEBDD", "#7A3608")
    return (f'<span style="display:inline-block;padding:2px 8px;border-radius:999px;background:{bg};color:{fg};'
            f'font-size:12px;font-weight:600;white-space:nowrap">{text}</span>')


def avatar(name):
    """HTML circle with the initials of the name."""
    initials = "".join(p[0] for p in name.split()[:2]).upper() or "?"
    return ('<div style="width:96px;height:96px;border-radius:50%;padding:4px;'
            'background:linear-gradient(135deg,#2F4BDB,#E8833A,#0E9F6E);display:flex">'
            '<div style="flex:1;border-radius:50%;background:linear-gradient(#DCE3FB,#FCEBDD);display:flex;'
            'align-items:center;justify-content:center;font-family:\'Space Grotesk\',Inter,sans-serif;'
            f'font-size:34px;font-weight:700;color:#0E1B2B">{initials}</div></div>')

st.title("Perfil y datos")
st.caption("Tus datos personales y el estado de lo que se guarda")

notice_area = st.empty()
user = pl.get_user()
saved_name, saved_age, saved_email = user if user else ("", 18, "")

left, right = st.columns([1, 2], gap="large")
with left:
    with card("Tu perfil", key = "profile_data"):
        st.markdown(avatar(saved_name), unsafe_allow_html=True)
        with st.form("profile_form", border = False):
            name = st.text_input("Nombre", value = saved_name, key = "pf_name")
            c1, c2 = st.columns([1, 2])
            age = c1.number_input("Edad", min_value= 1, max_value=120, value = max(saved_age, 1), step = 1, key = "pf_age")
            email = c2.text_input("Correo", value = saved_email, key = "pf_email")
            save = st.form_submit_button("Guardar perfil", type = "primary", width="stretch")
        box("La edad debe ser un número entero mayor que 0, y el correo debe ser un texto.", "info")
        if save:
            if not name.strip():
                st.session_state["notice"] = ("error", "**No se guardó.** El nombre no puede estar vacío.")
            elif pl.save_user(name.strip(), int(age), email.strip()):
                st.session_state["notice"] = ("success", "Perfil guardado.")
            else:
                st.session_state["notice"] = ("error", "**No se guardó.** Prolog rechazó los datos: revisa el nombre, la edad y el correo.")
            st.rerun()

with right:
    with card("Tus datos", "Todo vive en la carpeta data/ de este equipo.", key = "perfil_archivos"):
        WIDTHS = [2.4, 2.4, 1, 1.6]
        for c, t in zip(st.columns(WIDTHS), ["Archivo", "Que guarda", "Filas", "Estado"]):
            c.caption(t)
        for f in pl.data_status():
            c = st.columns(WIDTHS, vertical_alignment= "center")
            c[0].markdown(f"`data/{f['file']}`")
            c[1].write(f["what"])
            c[2].write(str(f["rows"]))
            c[3].markdown(pill("guardado", True) if f["saved"] else pill("sin archivo", False), unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        if b1.button("Guardar todo ahora", key = "pf_save_all", type = "primary", width="stretch"):
            if pl.save_everything():
                st.session_state["notice"] = ("success", "Todo guardado en la carpeta data/.")
            else:
                st.session_state["notice"] = ("error", "**No se pudo guardar todo.**")

        if b2.button("Recargar desde los archivos", key="pf_reload", width="stretch"):
            if pl.reload_everything():
                st.session_state["notice"] = ("success", "Datos recargados desde los archivos.")
            else:
                st.session_state["notice"] = ("error", "**No se pudo recargar.**")
            st.rerun()
        st.markdown(f'<p style="margin:0;font-size:13px;line-height:1.5;color:{MUTED}">Cada cambio ya se guarda solo. '
                    'Estos botones son por si quieres forzarlo o volver a leer los archivos.</p>', unsafe_allow_html=True)
notice = st.session_state.pop("notice", None)
if notice:
    getattr(notice_area, notice[0])(notice[1])