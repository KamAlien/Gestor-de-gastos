import streamlit as st
from config.screen.palette import SCREEN_COLORS


def apply_screen_style() -> None:
  c = SCREEN_COLORS
  st.markdown(
      f"""
        <style>
        /* Cabecera superior en el mismo tono grisáceo claro */
        header[data-testid="stHeader"] {{
            background-color: {c["bg_main"]} !important;
            color: {c["text_main"]} !important;
        }}

        /* Fondo general y contenedores principales en grisáceo claro */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"] {{
            background-color: {c["bg_main"]} !important;
            color: {c["text_main"]} !important;
        }}

        /* Panel lateral azul oscuro */
        section[data-testid="stSidebar"] {{
            background-color: {c["sidebar_bg"]} !important;
            color: {c["sidebar_text"]} !important;
        }}

        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] div {{
            color: {c["sidebar_text"]};
        }}

        section[data-testid="stSidebar"] .stButton > button {{
            background-color: {c["sidebar_btn_bg"]};
            color: {c["sidebar_text"]};
            border: 1px solid {c["sidebar_btn_border"]};
        }}

        section[data-testid="stSidebar"] .stButton > button:hover {{
            background-color: {c["accent"]};
            border-color: {c["accent"]};
            color: #FFFFFF;
        }}

        div[data-testid="stSlider"] label p {{
          font-size: 1.2rem !important;
        }}
        div[data-testid="stSlider"] span{{
          font-size: 1.1rem !important;
        }}

        /* Aumentar el tamaño de la letra en el menú lateral de navegación */
        [data-testid="stSidebarNav"] a,
        [data-testid="stSidebarNav"] span,
        [data-testid="stSidebarNav"] p {{
            font-size: 1.2rem !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"]{{
        display: flex;
        flex-direction: column;
        }}

        /* Campos (texto, numero, selector) con borde visible y esquinas redondeadas */
        [data-testid="stTextInputRootElement"],
        [data-testid="stNumberInputContainer"],
        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stSelectbox"] div:has(> input) {{
            border: 1.5px solid #8FA3B5 !important;
            border-radius: 10px !important;
            background-color: #FFFFFF !important;
        }}
        /* al hacer clic en un campo, el borde toma el color de acento */
        [data-testid="stTextInputRootElement"]:focus-within,
        [data-testid="stNumberInputContainer"]:focus-within,
        [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
        [data-testid="stSelectbox"] div:has(> input):focus-within {{
            border-color: {c["accent"]} !important;
        }}

        /* Botones secundarios (Limpiar, Eliminar, categorias...) con borde visible */
        [data-testid^="stBaseButton-secondary"] {{
            border: 1.5px solid #8FA3B5 !important;
        }}
        [data-testid^="stBaseButton-secondary"]:hover {{
            border-color: {c["accent"]} !important;
            color: {c["accent"]} !important;
        }}

        /* El borde de las tarjetas (st.container(border=True)) se configura en
           .streamlit/config.toml con borderColor y baseRadius. */
        </style>
        """,
      unsafe_allow_html=True,
  )
