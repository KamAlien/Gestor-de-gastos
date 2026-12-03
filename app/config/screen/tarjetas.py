"""Tarjetas como las del boceto: fondo blanco, borde fino, esquinas redondeadas, título y subtítulo.

Uso en main.py (una sola vez, después de apply_screen_style()):
    from config.screen.tarjetas import aplicar_tarjetas
    aplicar_tarjetas()

Uso en cualquier página:
    from config.screen.tarjetas import tarjeta
    with tarjeta("Nuevo gasto", "Texto de ayuda", key="nuevo_gasto"):
        ...contenido...
"""
from contextlib import contextmanager
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&display=swap');

/* la tarjeta: cualquier st.container cuya key empiece por card_ */
[class*="st-key-card_"] {
    background: #FFFFFF;
    border: 1px solid #DDE4EA !important;
    border-radius: 16px !important;
    padding: 22px !important;
    gap: 1rem;
}
/* el formulario dentro de una tarjeta no necesita su propio borde */
[class*="st-key-card_"] [data-testid="stForm"] {
    border: none !important;
    padding: 0 !important;
}
.card-title {
    font-family: 'Space Grotesk', Inter, system-ui, sans-serif !important;
    font-size: 18px !important;
    font-weight: 600 !important;
    color: #0E1B2B;
    margin: 0 !important;
    padding: 0 !important;
    line-height: 1.3 !important;
}
.card-sub {
    margin: 4px 0 0 0 !important;
    font-size: 13px !important;
    line-height: 1.5 !important;
    color: #5A6B7B;
}
</style>
"""


def aplicar_tarjetas(fondo=False):
    """Inyecta el CSS. Con fondo=True pinta además el fondo gris azulado del boceto."""
    st.markdown(CSS, unsafe_allow_html=True)
    if fondo:
        st.markdown("<style>.stApp{background:#EDF1F4}</style>", unsafe_allow_html=True)


@contextmanager
def tarjeta(titulo, subtitulo="", key=None):
    """Contenedor con aspecto de tarjeta. `key` debe ser único en la página (sin espacios ni tildes)."""
    with st.container(border=True, key=f"card_{key or 'sin_nombre'}"):
        cabecera = f'<h2 class="card-title">{titulo}</h2>'
        if subtitulo:
            cabecera += f'<p class="card-sub">{subtitulo}</p>'
        st.markdown(cabecera, unsafe_allow_html=True)
        yield
