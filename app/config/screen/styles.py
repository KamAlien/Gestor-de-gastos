import streamlit as st
from config.screen.palette import SCREEN_COLORS


def apply_screen_style() -> None:
  """Inject the global CSS of the app (sidebar, fields, buttons)."""
  c = SCREEN_COLORS
  st.markdown(
      f"""
        <style>
        /* Top header in the same light gray tone */
        header[data-testid="stHeader"] {{
            background-color: {c["bg_main"]} !important;
            color: {c["text_main"]} !important;
        }}

        /* General background and main containers in light gray */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"] {{
            background-color: {c["bg_main"]} !important;
            color: {c["text_main"]} !important;
        }}

        /* Dark blue sidebar */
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

        /* Bigger font in the sidebar navigation menu */
        [data-testid="stSidebarNav"] a,
        [data-testid="stSidebarNav"] span,
        [data-testid="stSidebarNav"] p {{
            font-size: 1.2rem !important;
        }}

        section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"]{{
        display: flex;
        flex-direction: column;
        }}

        /* Fields (text, number, selector) with visible border and rounded corners */
        [data-testid="stTextInputRootElement"],
        [data-testid="stNumberInputContainer"],
        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stSelectbox"] div:has(> input) {{
            border: 1.5px solid #8FA3B5 !important;
            border-radius: 10px !important;
            background-color: #FFFFFF !important;
        }}
        /* when a field is clicked, the border takes the accent color */
        [data-testid="stTextInputRootElement"]:focus-within,
        [data-testid="stNumberInputContainer"]:focus-within,
        [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
        [data-testid="stSelectbox"] div:has(> input):focus-within {{
            border-color: {c["accent"]} !important;
        }}

        /* Secondary buttons (Limpiar, Eliminar, categories...) with visible border */
        [data-testid^="stBaseButton-secondary"] {{
            border: 1.5px solid #8FA3B5 !important;
        }}
        [data-testid^="stBaseButton-secondary"]:hover {{
            border-color: {c["accent"]} !important;
            color: {c["accent"]} !important;
        }}

        /* The card border (st.container(border=True)) is configured in
           .streamlit/config.toml with borderColor and baseRadius. */
        </style>
        """,
      unsafe_allow_html=True,
  )
