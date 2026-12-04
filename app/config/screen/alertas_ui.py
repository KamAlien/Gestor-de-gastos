"""Cajas de aviso como las del boceto. Muestra las alertas que calcula Prolog (prolog/alerts/).

Uso en cualquier página:
    from config.screen.alertas_ui import mostrar_alertas
    mostrar_alertas(anio, mes)                                   # todas
    mostrar_alertas(anio, mes, ["pending", "deficit"])          # solo esas
"""
import streamlit as st
import puente_prolog as pl

ESTILOS = {  # fondo, texto, icono
    "error": ("#FCE6E4", "#A12720", "⛔"),
    "warn": ("#FCEBDD", "#7A3608", "⚠️"),
    "ok": ("#DDF4EA", "#0A6B49", "✅"),
}


def caja(texto, nivel="warn"):
    bg, fg, icono = ESTILOS.get(nivel, ESTILOS["warn"])
    st.markdown(f'<div role="alert" style="background:{bg};color:{fg};padding:12px 14px;border-radius:10px;'
                f'font-size:14px;line-height:1.5;margin-bottom:8px">{icono}&nbsp; {texto}</div>',
                unsafe_allow_html=True)


def mostrar_alertas(anio, mes, tipos=None, vacio=None):
    """Dibuja las alertas del mes. Devuelve True si había alguna. `vacio`: texto si no hay ninguna."""
    avisos = pl.alertas(anio, mes, tipos)
    for a in avisos:
        caja(a["mensaje"], "error" if a["nivel"] == "error" else "warn")
    if not avisos and vacio:
        st.caption(vacio)
    return bool(avisos)
