import base64
import streamlit as st
import puente_prolog as pl
from config.screen.styles import apply_screen_style

LOGO_SVG = """<svg width="34" height="34" viewBox="0 0 36 36" aria-hidden="true">
            <g fill="none" stroke-width="6" transform="rotate(-90 18 18)">
            <circle cx="18" cy="18" r="14" stroke="#2F4BDB" stroke-dasharray="42.5 87.96">
            </circle><circle cx="18" cy="18" r="14" stroke="#E8833A" stroke-dasharray="24.9 87.96" stroke-dashoffset="-44">
            </circle><circle cx="18" cy="18" r="14" stroke="#0E9F6E" stroke-dasharray="16.1 87.96" stroke-dashoffset="-70.4">
            </circle></g></svg>"""

st.set_page_config(page_title= "Gestor de gastos 50/30/20", page_icon=LOGO_SVG, layout="wide")
apply_screen_style()

st.logo("app/assets/logo.svg", icon_image="app/assets/logo.svg", size="large")
st.markdown("""
<style>
/* cabecera de la barra lateral: que crezca según el logo */
[data-testid="stSidebarHeader"] {
    height: auto !important;
    padding: 1.4rem 1rem 0.6rem 1rem !important;
}
/* el logo: altura grande y sin límite de ancho */
[data-testid="stSidebarHeader"] img,
img[data-testid="stLogo"],
[data-testid="stLogo"] {
    height: 3.6rem !important;
    max-width: 100% !important;
    width: auto !important;
}
</style>
""", unsafe_allow_html=True)

@st.cache_resource  # se ejecuta una vez por session del servidor no en cada clic
def arrancar():
    pl.iniciar() #consulta el .pl y carga los datos
    return True

arrancar()

pg = st.navigation({
    "INICO": [st.Page("pages/0_bienvenida.py", title="Bienvenida", default=True)],
    "Registro": [st.Page("pages/1_gastos.py", title="Gastos"),
                 st.Page("pages/2_ingresos.py", title="Ingresos")],
    "Analisis": [st.Page("pages/3_historial.py", title="Historial"),
                 st.Page("pages/4_informe.py", title="Informe")],
    "Configuracion": [st.Page("pages/7_categoria.py", title= "Categorias"),
                      st.Page("pages/5_plan_de_ahorro.py", title="Plan de ahorro"),
                      st.Page("pages/8_cuentas_ahorro.py", title = "Cuentas de Ahorros"),
                      st.Page("pages/6_Reglas.py", title="Reglas"),
                      st.Page("pages/9_perfil.py", title= "Perfil")],
})

usuario = pl.obtener_usuario()
st.caption(f"Hola, {usuario[0]}" if usuario else "Hola")
pg.run()