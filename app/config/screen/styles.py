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
        """,
      unsafe_allow_html=True,
  )