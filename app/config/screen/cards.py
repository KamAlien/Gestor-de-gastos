"""Cards like the ones in the sketch: white background, thin border, rounded corners, title and subtitle.

Usage in any page (once, at the top):
    from config.screen.cards import apply_cards
    apply_cards()

Then:
    from config.screen.cards import card
    with card("Nuevo gasto", "Texto de ayuda", key="new_expense"):
        ...content...
"""
from contextlib import contextmanager
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&display=swap');

/* the card: any st.container whose key starts with card_ */
[class*="st-key-card_"] {
    background: #FFFFFF;
    border: 1px solid #DDE4EA !important;
    border-radius: 16px !important;
    padding: 22px !important;
    gap: 1rem;
}
/* a form inside a card does not need its own border */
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


def apply_cards(background=False):
    """Inject the CSS. With background=True it also paints the blue-gray background from the sketch."""
    st.markdown(CSS, unsafe_allow_html=True)
    if background:
        st.markdown("<style>.stApp{background:#EDF1F4}</style>", unsafe_allow_html=True)


@contextmanager
def card(title, subtitle="", key=None):
    """Container that looks like a card. `key` must be unique in the page (no spaces or accents)."""
    with st.container(border=True, key=f"card_{key or 'unnamed'}"):
        header = f'<h2 class="card-title">{title}</h2>'
        if subtitle:
            header += f'<p class="card-sub">{subtitle}</p>'
        st.markdown(header, unsafe_allow_html=True)
        yield
