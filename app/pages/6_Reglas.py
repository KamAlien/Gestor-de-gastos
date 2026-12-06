import streamlit as st
import datetime as dt
import puente_prolog as pl
from config.screen.categorias_ui import chip
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

MUT = "#5A6B7B"
POR_PAGINA = 12
st.session_state.setdefault("reglas_limite", POR_PAGINA)

def caja(texto, nivel):
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[nivel]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{texto}</div>', unsafe_allow_html=True)


def pastilla(texto, bueno=False):
    bg, fg = ("#DDF4EA", "#0A6B49") if bueno else ("#E8EDF1", "#3F4F5F")
    return (f'<span style="display:inline-block;padding:2px 8px;border-radius:999px;background:{bg};color:{fg};'
            f'font-size:12px;font-weight:600;white-space:nowrap">{texto}</span>')

st.title("Reglas")
st.caption("Enseña al clasificador qué categoría poner según las palabras del gasto.")

zona_aviso = st.empty()
reglas = pl.reglas_clasificador()
categorias = pl.categorias_gasto()
n_aprendidas = sum(1 for r in reglas if r["origen"] == "aprendida")

izq, der = st.columns([2,1], gap = "large")

with izq:
    with tarjeta("Reglas del clasificador", "Si la descripción del gasto contiene la palabra, se le pone esa categoría.", key="reglas_tabla"):
        f1, f2, f3 = st.columns([2, 1, 1])
        buscar = f1.text_input("Buscar palabra", placeholder="ej. pizza", key = "r_buscar").strip().lower()
        f_cat = f2.selectbox("Categoría", ["Todas"] + categorias, key="r_cat")
        f_ori = f3.selectbox("Origen", ["Todos", "base", "aprendida"], key = "r_ori")

        visibles = [r for r in reglas 
                    if (not buscar or buscar in r["palabra"])
                    and (f_cat == "Todas" or r["categoria"] == f_cat)
                    and (f_ori == "Todos" or r["origen"] == f_ori)]
        mostradas = visibles[:st.session_state["reglas_limite"]]

        ANCHOS = [1.6, 1.4, 2.2, 1.4]
        for c, t in zip(st.columns(ANCHOS), ["Palabra", "Categoría", "Origen", ""]):
            c.caption(t)
        for r in mostradas:
            c = st.columns(ANCHOS, vertical_alignment="center")
            c[0].write(r["palabra"])
            c[1].markdown(chip(r["categoria"]), unsafe_allow_html=True)
            if r["origen"] == "aprendida":
                c[2].markdown(pastilla(f"aprendida · {r['fecha']}", True), unsafe_allow_html=True)
                if c[3].button("Olvidar", key=f"olv_{r['palabra']}_{r['categoria']}"):
                    if pl.olvidar_regla(r["palabra"], r["categoria"]):
                        st.session_state["aviso"] = ("success", f"Olvidé la regla «{r['palabra']}».")
                    else:
                        st.session_state["aviso"] = ("error", "**No se olvidó.** Prolog rechazó el cambio.")
                    st.rerun()
            else: 
                c[2].markdown(pastilla("base"), unsafe_allow_html=True)
                c[3].caption("No se borra")
        if not visibles:
            st.caption("Ninguna regla coincide con el filtro.")
        st.markdown(f'<p style="margin:0;font-size:13px;color:{MUT}">Mostrando {len(mostradas)} de {len(visibles)} reglas · {n_aprendidas} aprendida{ "" if n_aprendidas == 1 else "s"}.</p>', unsafe_allow_html=True)

        if len(visibles) > len(mostradas):
            if st.button("Ver más", key= "r_mas"):
                st.session_state["reglas_limite"] += POR_PAGINA
                st.rerun()

with der:
    with tarjeta("Nueva regla", "Solo las que crees tú se pueden olvidar después.", key="reglas_nueva"):
        with st.form("form_regla", border=False, clear_on_submit=True):
            palabra = st.text_input("Palabra", placeholder="una sola palabra, ej. tamal")
            categoria = st.selectbox("Categoría", categorias)
            guardar = st.form_submit_button("Guardar regla", type = "primary", width="stretch")
        caja("La palabra no puede repetirse: si ya existe una regla con ella, no se crea.", "info")
        if guardar:
            p = palabra.strip()
            hoy = dt.date.today()
            if not p or len(p.split()) > 1:
                st.session_state["aviso"] = ("error", "**No se guardó.** Escribe una sola palabra.")
            elif pl.aprender_regla(p, categoria, hoy.year, hoy.month, hoy.day):
                st.session_state["aviso"] = ("success", f"Aprendí que «{p.lower()}» es {categoria}.")
            else:
                st.session_state["aviso"] = ("error", f"**No se guardó «{p}».**Ya existe una regla con esa palabra o no es válida (mínimo 2 letras).")
            st.rerun()

    with tarjeta("Probar el clasificador", "Mira qué categoría le pondría un gasto, sin guardarlo.", key="reglas_probar"):
        desc = st.text_input("Descripción del gasto", placeholder="ej. Me comí una pizza", key="t_desc")
        general = st.text_input("Descripción general (opcional)", key= "t_gen")
        if st.button("Probar", key="t_probar", width="stretch"):
            if not desc.strip():
                caja("Escribe la descripción de un gasto.", "warn")
            else:
                cat = pl.clasificar(desc.strip(), general.strip())
                if cat == "pendiente":
                    caja("<strong>pendiente</strong>: el clasificador no está seguro y te preguntaría.", "warn")
                else:
                    st.markdown(f'<div style="margin-bottom:8px">Le pondría: {chip(cat)}</div>', unsafe_allow_html=True)

with st.container():
    with tarjeta("Cómo decide", key="reglas_nota"):
        caja("""
        Prioridad:
        <ol>
            <li>Excepciones por contexto.</li>
            <li>Palabras en la descripción.</li>
            <li>Descripción general.</li>
            <li><strong>Pendiente</strong>.</li>
        </ol>
        Si dos reglas se contradicen, se te pregunta.
        """, "info")

aviso = st.session_state.pop("aviso", None)
if aviso:
    getattr(zona_aviso, aviso[0])(aviso[1])
