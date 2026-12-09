import streamlit as st
import datetime as dt
import puente_prolog as pl
from config.screen.category_ui import chip
from config.screen.cards import apply_cards, card

apply_cards()

MUTED = "#5A6B7B"
PER_PAGE = 12
ORIGIN_LABELS = {"base": "base", "learned": "aprendida"}
st.session_state.setdefault("rules_limit", PER_PAGE)

def box(text, level):
    """Colored box with a message (level: ok, warn, error or info)."""
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[level]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{text}</div>', unsafe_allow_html=True)


def pill(text, good=False):
    """Small rounded label; green if good."""
    bg, fg = ("#DDF4EA", "#0A6B49") if good else ("#E8EDF1", "#3F4F5F")
    return (f'<span style="display:inline-block;padding:2px 8px;border-radius:999px;background:{bg};color:{fg};'
            f'font-size:12px;font-weight:600;white-space:nowrap">{text}</span>')

st.title("Reglas")
st.caption("Enseña al clasificador qué categoría poner según las palabras del gasto.")

notice_area = st.empty()
rules = pl.classifier_rules()
categories = pl.expense_categories()
learned_count = sum(1 for r in rules if r["origin"] == "learned")

left, right = st.columns([2,1], gap = "large")

with left:
    with card("Reglas del clasificador", "Si la descripción del gasto contiene la palabra, se le pone esa categoría.", key="rules_table"):
        f1, f2, f3 = st.columns([2, 1, 1])
        search = f1.text_input("Buscar palabra", placeholder="ej. pizza", key = "r_search").strip().lower()
        f_cat = f2.selectbox("Categoría", ["Todas"] + categories, key="r_cat")
        f_origin = f3.selectbox("Origen", ["Todos"] + list(ORIGIN_LABELS.values()), key="r_origin")

        visible = [r for r in rules 
                    if (not search or search in r["word"])
                    and (f_cat == "Todas" or r["category"] == f_cat)
                    and (f_origin == "Todos" or ORIGIN_LABELS[r["origin"]] == f_origin)]
        shown = visible[:st.session_state["rules_limit"]]

        WIDTHS = [1.6, 1.4, 2.2, 1.4]
        for c, t in zip(st.columns(WIDTHS), ["Palabra", "Categoría", "Origen", ""]):
            c.caption(t)
        for r in shown:
            c = st.columns(WIDTHS, vertical_alignment="center")
            c[0].write(r["word"])
            c[1].markdown(chip(r["category"]), unsafe_allow_html=True)
            if r["origin"] == "learned":
                c[2].markdown(pill(f"aprendida · {r['date']}", True), unsafe_allow_html=True)
                if c[3].button("Olvidar", key=f"forget_{r['word']}_{r['category']}"):
                    if pl.forget_rule(r["word"], r["category"]):
                        st.session_state["notice"] = ("success", f"Olvidé la regla «{r['word']}».")
                    else:
                        st.session_state["notice"] = ("error", "**No se olvidó.** Prolog rechazó el cambio.")
                    st.rerun()
            else: 
                c[2].markdown(pill("base"), unsafe_allow_html=True)
                c[3].caption("No se borra")
        if not visible:
            st.caption("Ninguna regla coincide con el filtro.")
        st.markdown(f'<p style="margin:0;font-size:13px;color:{MUTED}">Mostrando {len(shown)} de {len(visible)} reglas · {learned_count} aprendida{ "" if learned_count == 1 else "s"}.</p>', unsafe_allow_html=True)

        if len(visible) > len(shown):
            if st.button("Ver más", key= "r_more"):
                st.session_state["rules_limit"] += PER_PAGE
                st.rerun()

with right:
    with card("Nueva regla", "Solo las que crees tú se pueden olvidar después.", key="rules_new"):
        with st.form("rule_form", border=False, clear_on_submit=True):
            word = st.text_input("Palabra", placeholder="una sola palabra, ej. tamal")
            category = st.selectbox("Categoría", categories)
            save = st.form_submit_button("Guardar regla", type = "primary", width="stretch")
        box("La palabra no puede repetirse: si ya existe una regla con ella, no se crea.", "info")
        if save:
            w = word.strip()
            today = dt.date.today()
            if not w or len(w.split()) > 1:
                st.session_state["notice"] = ("error", "**No se guardó.** Escribe una sola palabra.")
            elif pl.learn_rule(w, category, today.year, today.month, today.day):
                st.session_state["notice"] = ("success", f"Aprendí que «{w.lower()}» es {category}.")
            else:
                st.session_state["notice"] = ("error", f"**No se guardó «{w}».**Ya existe una regla con esa palabra o no es válida (mínimo 2 letras).")
            st.rerun()

    with card("Probar el clasificador", "Mira qué categoría le pondría un gasto, sin guardarlo.", key="rules_try"):
        description = st.text_input("Descripción del gasto", placeholder="ej. Me comí una pizza", key="t_desc")
        general = st.text_input("Descripción general (opcional)", key= "t_general")
        if st.button("Probar", key="t_try", width="stretch"):
            if not description.strip():
                box("Escribe la descripción de un gasto.", "warn")
            else:
                cat = pl.classify(description.strip(), general.strip())
                if cat == "pendiente":
                    box("<strong>pendiente</strong>: el clasificador no está seguro y te preguntaría.", "warn")
                else:
                    st.markdown(f'<div style="margin-bottom:8px">Le pondría: {chip(cat)}</div>', unsafe_allow_html=True)

with st.container():
    with card("Cómo decide", key="rules_note"):
        box("""
        Prioridad:
        <ol>
            <li>Excepciones por contexto.</li>
            <li>Palabras en la descripción.</li>
            <li>Descripción general.</li>
            <li><strong>Pendiente</strong>.</li>
        </ol>
        Si dos reglas se contradicen, se te pregunta.
        """, "info")

notice = st.session_state.pop("notice", None)
if notice:
    getattr(notice_area, notice[0])(notice[1])
