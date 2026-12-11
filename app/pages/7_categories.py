"""Categories page: how the income is split between needs, wants and savings (and your own categories)."""
import streamlit as st
import puente_prolog as pl
from config.screen.category_ui import chip, color
from config.screen.cards import apply_cards, card

apply_cards()

PROTECTED = {"ahorro"}
HIDDEN = {"pendientes"}
MUTED = "#5A6B7B"

st.session_state.setdefault("pct_version", 0)
st.session_state.setdefault("renaming", None)

def pct(value):
    """12.0 -> '12' (percentage without useless decimals)."""
    return f"{value:g}"

def box(text, level):
    """Colored box with a message (level: ok, warn, error or info)."""
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[level]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{text}</div>', unsafe_allow_html=True)

st.title("Categorías")
st.caption("Define cómo se reparte tu ingreso entre necesidades, deseos, y ahorro")

notice_area = st.empty()
categories = [c for c in pl.category_details() if c["name"] not in HIDDEN]
total = sum(c["percentage"] for c in categories)

with card("Tu reparto", "Los porcentajes de todas las categorías deben sumar 100%.", key="cat_split"):
    parts = [c for c in categories if c["percentage"] > 0]
    bar = "".join(
        f'<div style="flex:{c["percentage"]};background:{color(c["name"])};color:#fff;font-size:12px;font-weight:700;'
        f'padding:8px 10px;white-space:nowrap;overflow:hidden">{c["name"]} {pct(c["percentage"])}%</div>' for c in parts)
    st.markdown(f'<div style="display:flex;border-radius:10px;overflow:hidden;min-height:34px">{bar}</div>',
                unsafe_allow_html=True)
    at_zero = [c["name"] for c in categories if c["percentage"] == 0]
    rest = f" · {', '.join(at_zero)} {'está' if len(at_zero) == 1 else 'están'} en 0%." if at_zero else ""
    st.markdown(f'<p style="margin:0;font-size:13px;color:{MUTED}">Total: {pct(total)}%{rest}</p>', unsafe_allow_html=True)

left, right = st.columns([2, 1], gap="small")

with left:
    with card("Tus categorías", key="cat_tables"):
        WIDTHS = [1.6, 2.6, 1.1, 2.2]
        for c, t in zip(st.columns(WIDTHS), ["Categoría", "Descripción", "Porcentaje", ""]):
            c.caption(t)
        for cat in categories:
            n = cat["name"]
            c = st.columns(WIDTHS, vertical_alignment="center")
            c[0].markdown(chip(n), unsafe_allow_html=True)
            c[1].write(cat["description"])
            c[2].write(f"{pct(cat['percentage'])}%")
            if n in PROTECTED:
                c[3].caption("Protegida: no se renombra ni se elimina")
            else:
                b1, b2 = c[3].columns(2)
                if b1.button("Renombrar", key=f"ren_{n}", type="secondary"):
                    st.session_state["renaming"] = n
                    st.rerun()
                if cat["percentage"] == 0 and b2.button("Eliminar", key=f"del_{n}", type="secondary"):
                    if pl.delete_category(n):
                        st.session_state["notice"] = ("success", f"Categoría «{n}» eliminada.")
                    else:
                        st.session_state["notice"] = ("error", f"**No se eliminó «{n}». Está en uso en gastos, reglas o cuentas de ahorro.")
                    st.rerun()

with right:
    old = st.session_state.get("renaming")
    current = next((c for c in categories if c["name"] == old), None)
    if current:
        with card(f"Renombrar «{old}»", "Nada se pierde: todo lo que usaba el nombre viejo pasa al nuevo.", key="cat_rename"):
            new = st.text_input("Nombre nuevo", value=old, key=f"rn_{old}")
            description = st.text_input("Descripción", value = current["description"], key=f"rd_{old}")
            usage = pl.category_usage(old)
            g, cu = usage["expenses"], usage["accounts"]
            box(f"Al renombrar <strong>{old}</strong> se actualizan <strong>{g} gasto{'' if g == 1 else 's'}</strong> y <strong>{cu} cuenta{'' if cu == 1 else 's'} de ahorro</strong> con su historial.", "warn")
            b1, b2 = st.columns(2)
            if b1.button("Renombrar", key="rn_ok", type = "primary", width="stretch"):
                if not new.strip():
                    st.error("El nombre no puede estar vacío.")
                elif pl.rename_category(old, new.strip(), description.strip()):
                    st.session_state["notice"] = ("success", f"«{old}» ahora se llama «{new.strip()}».")
                    st.session_state["renaming"] = None
                    st.rerun()
                else:
                    st.error("**No se renombró.** Prolog rechazó el cambio: revisa que el nombre nuevo no exista ya.")

            if b2.button("Cancelar", key="rn_cancel", width="stretch"):
                st.session_state["renaming"] = None
                st.rerun()

    else:
        with card("Ten en cuenta", key="cat_nota"):
            box("<strong>pendiente</strong> no es una categoría: es el aviso de que a un gasto le falta elegir una. "
                 "Para eliminar una categoría debe estar en 0% y no usarse en gastos, reglas ni cuentas de ahorro.", "info")
            
c3, c4 = st.columns(2, gap="medium")

with c3:
    with card("Cambiar porcentajes", "Cambia al menos 2 categorías, el total debe quedar en 100%.", key = "cat_percentages"):
        version = st.session_state["pct_version"]
        new_values = {}
        cols = st.columns(2)
        for i, cat in enumerate(categories):
            new_values[cat["name"]] = cols[i % 2].number_input(f"{cat['name']} (%)", min_value=0.0, max_value=100.0, value=float(cat["percentage"]), step = 1.0, key=f"pct_{cat['name']}_{version}")
        total_new = sum(new_values.values())
        changes = {n: p for n, p in new_values.items() if abs(p - next(c["percentage"] for c in categories if c["name"] == n)) > 1e-9}
        if abs(total_new - 100) < 1e-9:
            box("<strong>Total: 100%.</strong> Listo para guardar.", "ok")
        else:
            box(f"<strong>Total: {pct(total_new)}%.</strong> Debe sumar 100%.", "warn")
        ready = abs(total_new - 100) < 1e-9 and len(changes) >= 2
        if st.button("Guardar porcentajes", key="pct_save", type="primary", disabled= not ready, width="stretch"):
            if pl.change_percentages(changes):
                st.session_state["notice"] = ("success", "Porcentajes guardados.")
                st.session_state["pct_version"] += 1
            else:
                st.session_state["notice"] = ("error", "**No se guardaron.** Prolog rechazó el reparto.")
            st.rerun()
        if abs(total_new - 100) < 1e-9 and len(changes) < 2:
            st.caption("Cambia al menos 2 categorías para poder guardar.")

with c4:
    with card("Nueva categoría", "Empieza en 0%. «pendiente» y «ahorro» no se pueden usar como nombre.", key="cat_new"):
        with st.form("category_form", border=False, clear_on_submit=True):
            name = st.text_input("Nombre", placeholder = "ej. mascotas")
            description = st.text_input("Descripción", placeholder="Para qué sirve", width="stretch")
            create = st.form_submit_button("Crear categoría", type = "primary", width="stretch")
            if create:
                if not name.strip():
                    st.session_state["notice"] = ("error", "**No se creó.** El nombre no puede estar vacío.")
                elif not description.strip():
                    st.session_state["notice"] = ("error", "**No se creó.** La descripción no puede estar vacía.")
                elif pl.create_category(name.strip().lower(), description.strip()):
                    st.session_state["notice"] = ("success", f"Categoría «{name.strip().lower()}» creada en 0%. Dale un porcentaje abajo.")
                else:
                    st.session_state["notice"] = ("error", "No se creó.** Prolog rechazó los datos: el nombre ya existe o no es válido.")
                st.rerun()
notice = st.session_state.pop("notice", None)
if notice:
    getattr(notice_area, notice[0])(notice[1])