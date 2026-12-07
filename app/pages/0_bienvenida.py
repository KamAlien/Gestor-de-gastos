from pathlib import Path
from config.screen.palette import CATEGORY_COLORS, SCREEN_COLORS
from config.screen.styles import apply_screen_style
import streamlit as st

apply_screen_style()

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
IMG_GASTOS = ASSETS_DIR / "gasto.jpg"
IMG_INGRESOS = ASSETS_DIR / "ingresos.jpg"
IMG_BANCO = ASSETS_DIR / "cuentas_de_ahorro.jpg"

st.markdown(
    f"""
    <style>
    /* Patrón de fórmulas matemáticas en CSS con opacidad perfecta */
    .block-card {{
        position: relative;
        background-color: #F8FAFC;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 300' width='300' height='300'%3E%3Ctext x='15' y='35' font-family='serif' font-size='13' fill='%231E3A8A' fill-opacity='0.22'%3E∫ (8t - 3 - t%C2%B2) dt%3C/text%3E%3Ctext x='150' y='30' font-family='serif' font-size='12' fill='%231E3A8A' fill-opacity='0.22'%3Elim (x%E2%86%920) sin(2x)/x%3C/text%3E%3Cpath d='M20 70 Q 50 40, 80 70 T 140 70' fill='none' stroke='%231E3A8A' stroke-opacity='0.18' stroke-width='1.5'/%3E%3Ctext x='155' y='75' font-family='serif' font-size='11' fill='%231E3A8A' fill-opacity='0.22'%3Ey = log 1/x%3C/text%3E%3Ccircle cx='230' cy='65' r='20' fill='none' stroke='%231E3A8A' stroke-opacity='0.18' stroke-width='1.5'/%3E%3Ctext x='25' y='140' font-family='serif' font-size='11' fill='%231E3A8A' fill-opacity='0.22'%3Ed(u)/dx = du/dx %C2%B7 dy/du%3C/text%3E%3Ctext x='170' y='135' font-family='serif' font-size='12' fill='%231E3A8A' fill-opacity='0.22'%3EE = mc%C2%B2%3C/text%3E%3Cpath d='M40 180 L70 150 L100 180 Z M70 150 L70 210' fill='none' stroke='%231E3A8A' stroke-opacity='0.18' stroke-width='1.5'/%3E%3Ctext x='120' y='195' font-family='serif' font-size='11' fill='%231E3A8A' fill-opacity='0.22'%3E3 cos(3x) log(arctan(ax))%3C/text%3E%3Ctext x='140' y='250' font-family='serif' font-size='14' fill='%231E3A8A' fill-opacity='0.22'%3E%E2%88%91%3C/text%3E%3C/svg%3E");
        background-repeat: repeat;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #3B82F6;
        border-radius: 14px;
        padding: 2.2rem 2.4rem;
        margin-bottom: 3.5rem; /* Separación amplia e idéntica en TODOS los cuadros */
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.03);
    }}
    .welcome-hero {{
        position: relative;
        background-color: {SCREEN_COLORS["card_bg"]};
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 300' width='300' height='300'%3E%3Ctext x='15' y='35' font-family='serif' font-size='13' fill='%231E3A8A' fill-opacity='0.22'%3E∫ (8t - 3 - t%C2%B2) dt%3C/text%3E%3Ctext x='150' y='30' font-family='serif' font-size='12' fill='%231E3A8A' fill-opacity='0.22'%3Elim (x%E2%86%920) sin(2x)/x%3C/text%3E%3C/svg%3E");
        border: 1px solid #93C5FD;
        border-left: 7px solid {SCREEN_COLORS["sidebar_bg"]};
        border-radius: 16px;
        padding: 2.2rem 2.4rem;
        margin-bottom: 3.5rem;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.06);
    }}
    .hero-tag {{
        display: inline-block;
        background-color: #DBEAFE;
        color: {SCREEN_COLORS["accent"]};
        font-weight: 700;
        font-size: 0.98rem;
        padding: 0.35rem 0.9rem;
        border-radius: 999px;
        margin-bottom: 0.8rem;
    }}
    .hero-title {{
        font-size: 2.5rem;
        font-weight: 800;
        color: #1E3A8A;
        margin: 0 0 0.8rem 0;
        line-height: 1.18;
    }}
    .hero-lead {{
        font-size: 1.2rem;
        color: #1E293B;
        line-height: 1.9;
        margin: 0;
    }}
    .block-card h3 {{
        margin-top: 0;
        margin-bottom: 1rem;
        color: #1E3A8A;
        font-size: 1.58rem;
    }}
    .block-card p {{
        color: #1E293B;
        font-size: 1.14rem;
        line-height: 1.9;
        margin-bottom: 1rem;
    }}
    .block-card li {{
        color: #1E293B;
        font-size: 1.14rem;
        line-height: 1.9;
        margin-bottom: 0.8rem;
    }}
    .block-card ul {{
        margin-top: 0.6rem;
        margin-bottom: 0.5rem;
        padding-left: 1.4rem;
    }}
    .cat-badge {{
        display: inline-block;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 0.98rem;
        padding: 0.24rem 0.8rem;
        border-radius: 999px;
        margin-right: 0.35rem;
    }}
    .img-frame {{
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 14px;
        padding: 0.7rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.04);
    }}

    div.stButton > button p,
    div.stButton > button{{
    font-size: 1.15rem !important;
    padding: 0.6rem 1rem !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- BIENVENIDA ---
st.markdown(
    f"""
    <div class="welcome-hero">
        <div class="hero-tag">GESTOR DE GASTOS 50 / 30 / 20</div>
        <h1 class="hero-title">¡Bienvenido al proyecto de Gestor de Gastos!</h1>
        <p class="hero-lead">
            Este gestor está pensado para ayudarte a llevar tus finanzas personales de manera clara, ordenada y
            adaptable a tu día a día. Aquí podrás registrar lo que ganas y lo que gastas cada mes, organizar tus
            movimientos según tus preferencias, revisar cómo evoluciona tu dinero frente a meses anteriores,
            administrar tus cuentas de ahorro y construir un plan para cumplir tus metas.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- QUÉ ES Y QUÉ OBJETIVO TIENE ---
st.markdown(
    """
    <div class="block-card">
        <h3>¿De qué trata el proyecto y cuál es su objetivo?</h3>
        <p>
            El <strong>Gestor 50/30/20</strong> tiene como objetivo darte una visión clara y práctica de tu
            economía mes a mes para que puedas tomar decisiones con calma. Parte de la idea de buscar un
            equilibrio saludable entre lo que necesitas para vivir, lo que disfrutas por gusto y lo que logras
            apartar para ahorrar.
        </p>
        <p style="margin-bottom: 0;">
            Además de ofrecerte una base sencilla desde el primer momento, te permite adaptar la herramienta a tu
            propia forma de organizar tu dinero: puedes apoyarte en las categorías y porcentajes sugeridos o
            personalizarlos a medida que cambien tus necesidades.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- 1. DINERO QUE ENTRA (INGRESOS) - Texto izquierda, Don Cangrejo derecha ---
col_in_txt, col_in_img = st.columns([1.85, 0.7], vertical_alignment="center")
with col_in_txt:
  st.markdown(
      """
        <div class="block-card">
            <h3>Dinero que entra: ingresos y tipos fijos</h3>
            <p>
                Cuando registras el dinero que entra a tu economía, cuentas con dos tipos fijos que no cambian:
            </p>
            <ul>
                <li><strong>Salario:</strong> tu ingreso principal o mensual habitual.</li>
                <li><strong>Dinero extra:</strong> cualquier ingreso adicional o puntual que recibas en el mes.</li>
            </ul>
        </div>
        """,
      unsafe_allow_html=True,
  )
with col_in_img:
  if IMG_INGRESOS.exists():
    st.markdown('<div class="img-frame">', unsafe_allow_html=True)
    st.image(str(IMG_INGRESOS), width='stretch')
    st.markdown("</div>", unsafe_allow_html=True)

# --- 2. DINERO QUE SALE (GASTOS) - Dinero volando izquierda, Texto derecha ---
col_out_img, col_out_txt = st.columns([0.7, 1.85], vertical_alignment="center")
with col_out_img:
  if IMG_GASTOS.exists():
    st.markdown('<div class="img-frame">', unsafe_allow_html=True)
    st.image(str(IMG_GASTOS), width='stretch')
    st.markdown("</div>", unsafe_allow_html=True)
with col_out_txt:
  st.markdown(
      f"""
        <div class="block-card">
            <h3>Dinero que sale: gastos, categorías y clasificación automática</h3>
            <p>
                En los gastos puedes trabajar con las categorías por defecto —
                <span class="cat-badge" style="background-color: {CATEGORY_COLORS["necesidad"]};">Necesidades</span>
                <span class="cat-badge" style="background-color: {CATEGORY_COLORS["deseo"]};">Deseos</span>
                y
                <span class="cat-badge" style="background-color: {CATEGORY_COLORS["ahorro"]};">Ahorro</span>—
                y también crear, actualizar o eliminar las categorías que tú desees.
            </p>
            <ul>
                <li>
                    <strong>Tú decides cómo asignar la categoría:</strong> al registrar un gasto, puedes ponerle tú
                    mismo la categoría o dejar que la clasificación automática la elija por ti.
                </li>
                <li>
                    <strong>Cuando el sistema no está seguro:</strong> si activas la clasificación automática y el
                    programa no sabe qué categoría asignarle, te pregunta cuál quieres ponerle y si deseas guardar
                    esa regla para próximos gastos parecidos.
                </li>
            </ul>
        </div>
        """,
      unsafe_allow_html=True,
  )

# --- 3. CUENTAS DE AHORRO Y CUENTA GLOBAL - Texto izquierda, Banco derecha ---
col_bk_txt, col_bk_img = st.columns([1.85, 0.7], vertical_alignment="center")
with col_bk_txt:
  st.markdown(
      """
        <div class="block-card">
            <h3>Cuentas de ahorro y cuenta global</h3>
            <p>
                El dinero que logras ahorrar en un mes puede repartirse entre las cuentas de ahorro que tú elijas:
            </p>
            <ul>
                <li>
                    <strong>Crea y administra tus cuentas:</strong> puedes crear, actualizar y eliminar cuentas de
                    ahorro y asignarles el porcentaje del ahorro mensual que deseas enviar a cada una.
                </li>
                <li>
                    <strong>Siempre existe la cuenta global:</strong> junto a tus cuentas, siempre habrá una cuenta
                    global por defecto. Si creas varias cuentas y sus porcentajes suman menos del 100% del ahorro
                    mensual, el porcentaje que sobra va automáticamente a la cuenta global.
                </li>
                <li>
                    <strong>Actualización automática y protegida:</strong> la cuenta global no se crea, no se elimina ni
                    se actualiza a mano, porque el sistema la ajusta por defecto cada vez que cambian tus cuentas.
                </li>
            </ul>
        </div>
        """,
      unsafe_allow_html=True,
  )
with col_bk_img:
  if IMG_BANCO.exists():
    st.markdown('<div class="img-frame">', unsafe_allow_html=True)
    st.image(str(IMG_BANCO), width='stretch')
    st.markdown("</div>", unsafe_allow_html=True)

# --- 4. COMPARACIONES, INFORMES Y PLAN DE AHORRO ---
st.markdown(
    """
    <div class="block-card">
        <h3>Comparativas, informes y plan de ahorro</h3>
        <ul>
            <li>
                <strong>Comparativas e informes con gráficas:</strong> podrás comparar tus ingresos, gastos y
                ahorros con los de meses anteriores y recibir un informe detallado con gráficas para ver tu
                evolución con claridad.
            </li>
            <li>
                <strong>Plan de ahorro a tu medida:</strong> puedes decirle al sistema una meta y un plazo —por
                ejemplo, <em>ahorrar $400 en 4 meses</em>— y te preparará una planificación de ingresos y gastos
                para que la sigas. Si no te gusta o no se ajusta a ti, puedes rechazarla y pedirle que te haga una
                nueva.
            </li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- BOTONES DE INICIO ---
st.markdown("### ¿Por dónde te gustaría empezar?")
f1, f2, f3 = st.columns(3, gap= "large")

with f1:
    if st.button("Ir a Gastos", width='stretch'):
        st.switch_page("pages/1_gastos.py")
    if st.button("Ir a Ingresos", width='stretch'):
        st.switch_page("pages/2_ingresos.py")
    if st.button(" Ver Historial", width='stretch'):
        st.switch_page("pages/3_historial.py")

with f2:
    if st.button(" Ver Informe", width='stretch'):
        st.switch_page("pages/4_informe.py")
    if st.button("Abrir Plan de ahorro", width='stretch'):
        st.switch_page("pages/5_plan_ahorro.py")
    if st.button("Ver Reglas"):
        st.switch_page("pages/6_Reglas.py")

with f3:
    if st.button("Ir Categorias"):
        st.switch_page("pages/7_categoria.py")
    if st.button("Ir Cuentas de Ahorro"):
        st.switch_page("pages/8_cuentas_ahorro.py")
    if st.button("Ver Perfil"):
        st.switch_page("pages/9_perfil.py")