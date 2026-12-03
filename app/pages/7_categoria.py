import streamlit as st
import puente_prolog as pl
from config.screen.categorias_ui import chip, color
from config.screen.tarjetas import aplicar_tarjetas, tarjeta

aplicar_tarjetas()

PROTEGIDAS = {"ahorro"}
OCULTAS = {"pendientes"}
MUT = "#5A6B7B"

st.session_state.setdefault("pct_version", 0)
st.session_state.setdefault("renombrando", None)

def pct(valor):
    return f"{valor:g}"

def caja(texto, nivel):
    bg, fg = {"ok": ("#DDF4EA", "#0A5C3F"), "warn": ("#FCEBDD", "#7A3608"),
              "error": ("#FCE6E4", "#7F1D17"), "info": ("#E5E9FC", "#1B2E8C")}[nivel]
    st.markdown(f'<div style="background:{bg};color:{fg};border-radius:10px;padding:12px 14px;font-size:14px;'
                f'line-height:1.5;margin-bottom:8px">{texto}</div>', unsafe_allow_html=True)

st.title("Categorías")
st.caption("Define cómo se reparte tu ingreso entre necesidades, deseos, y ahorro")

zona_aviso = st.empty()
categorias = [c for c in pl.categorias_detalle() if c["nombre"] not in OCULTAS]
total = sum(c["porcentaje"] for c in categorias)

with tarjeta("Tu reparto", "Los porcentajes de todas las categorías deben sumar 100%.", key="cat_reparto"):
    partes = [c for c in categorias if c["porcentaje"] > 0]
    barra = "".join(
        f'<div style="flex:{c["porcentaje"]};background:{color(c["nombre"])};color:#fff;font-size:12px;font-weight:700;'
        f'padding:8px 10px;white-space:nowrap;overflow:hidden">{c["nombre"]} {pct(c["porcentaje"])}%</div>' for c in partes)
    st.markdown(f'<div style="display:flex;border-radius:10px;overflow:hidden;min-height:34px">{barra}</div>',
                unsafe_allow_html=True)
    en_cero = [c["nombre"] for c in categorias if c["porcentaje"] == 0]
    resto = f" · {', '.join(en_cero)} {'está' if len(en_cero) == 1 else 'están'} en 0%." if en_cero else ""
    st.markdown(f'<p style="margin:0;font-size:13px;color:{MUT}">Total: {pct(total)}%{resto}</p>', unsafe_allow_html=True)

izq, der = st.columns([2, 1], gap="small")

with izq:
    with tarjeta("Tus categorías", key="cat_tablas"):
        ANCHOS = [1.6, 2.6, 1.1, 2.2]
        for c, t in zip(st.columns(ANCHOS), ["Categoría", "Descripción", "Porcentaje", ""]):
            c.caption(t)
        for cat in categorias:
            n = cat["nombre"]
            c = st.columns(ANCHOS, vertical_alignment="center")
            c[0].markdown(chip(n), unsafe_allow_html=True)
            c[1].write(cat["descripcion"])
            c[2].write(f"{pct(cat['porcentaje'])}%")
            if n in PROTEGIDAS:
                c[3].caption("Protegida: no se renombra ni se elimina")
            else:
                b1, b2 = c[3].columns(2)
                if b1.button("Renombrar", key=f"ren_{n}", type="secondary"):
                    st.session_state["renombrando"] = n
                    st.rerun()
                if cat["porcentaje"] == 0 and b2.button("Eliminar", key=f"del_{n}", type="secondary"):
                    if pl.eliminar_categoria(n):
                        st.session_state["aviso"] = ("success", f"Categoría «{n}» eliminada.")
                    else:
                        st.session_state["aviso"] = ("error", f"**No se eliminó «{n}». Está en uso en gastos, reglas o cuentas de ahorro.")
                        st.rerun()

with der:
    viejo = st.session_state.get("renombrando")
    actual = next((c for c in categorias if c["nombre"] == viejo), None)
    if actual:
        with tarjeta(f"Renombrar «{viejo}»", "Nada se pierde: todo lo que usaba el nombre viejo pasa al neuvo.", key="cat_renombrar"):
            nuevo = st.text_input("Nombre nuevo", value=viejo, key=f"rn_{viejo}")
            desc = st.text_input("Descripción", value = actual["descripcion"], key=f"rd_{viejo}")
            u = pl.usos_categoria(viejo)
            g, cu = u["gastos"], u["cuentas"]
            caja(f"Sl renombrar <strong>{viejo}</strong> se actualizan <strong>{g} gasto{'' if g == 1 else  's'}</strong> <strong>{cu} cuenta{'' if cu == 1 else 's'} de ahorro</strong> con su historial.", "warn")
            b1, b2 = st.columns(2)
            if b1.button("Renombrar", key="rn_ok", type = "primary", width="stretch"):
                if not nuevo.strip():
                    st.error("El nombre no puede estar vacío.")
                elif pl.renombrar_categoria(viejo, nuevo.strip(), desc.strip()):
                    st.session_state["aviso"] = ("success", f"«{viejo}» ahora se llama «{nuevo.strip()}».")
                    st.session_state["renombrando"] = None
                    st.rerun()
                else:
                    st.error("**No se renombró.** Prolog rechazó el cambio: revisa que el nombre nuevo no exista ya.")

            if b2.button("Cancelar", key="rn_no", width="stretch"):
                st.session_state["renombrando"] = None
                st.rerun()

    else:
        with tarjeta("Ten en cuenta", key="cat_nota"):
            caja("<strong>pendiente</strong> no es una categoría: es el aviso de que a un gasto le falta elegir una. "
                 "Para eliminar una categoría debe estar en 0% y no usarse en gastos, reglas ni cuentas de ahorro.", "info")
c3, c4 = st.columns(2, gap="medium")

with c3:
    with tarjeta("Cambiar porcentajes", "Cambia al menos 2 categorías, el total debe quedar en 100%.", key = "Cat_porcentajes"):
        v = st.session_state["pct_version"]
        nuevos = {}
        cols = st.columns(2)
        for i, cat in enumerate(categorias):
            nuevos[cat["nombre"]] = cols[i % 2].number_input(f"{cat['nombre']} (%)", min_value=0.0, max_value=100.0, value=float(cat["porcentaje"]), step = 1.0, key=f"pct_{cat['nombre']}_{v}")
        suma = sum(nuevos.values())
        cambios = {n: p for n, p in nuevos.items() if abs(p - next(c["porcentaje"] for c in categorias if c["nombre"] == n)) > 1e-9}
        if abs(suma - 100) < 1e-9:
            caja("<strong>Total: 100%.</strong> Listo para guardar.", "ok")
        else:
            caja(f"<strong>Total: {pct(suma)}%.</strong> Debe sumar 100%.", "warn")
        listo = abs(suma - 100) < 1e-9 and len(cambios) >= 2
        if st.button("Guardar porcentajes", key="pct_guardar", type="primary", disabled= not listo, width="stretch"):
            if pl.cambiar_porcentajes(cambios):
                st.session_state["aviso"] = ("success", "Porcentajes guardados.")
                st.session_state["pct_version"] += 1
            else:
                st.session_stare["aviso"] = ("error", "**No se guardaron.** Prolog rechazó el reparto.")
                st.rerun()
        if abs(suma - 100) < 1e-9 and len(cambios) < 2:
            st.caption("Cambia al menos 2 categorías para poder guardar.")

with c4:
    with tarjeta("Nueva categoría", "Empieza en 0%. «pendiente» y «ahorro» no se pueden usar como nombre.", key="cat_nueva"):
        with st.form("form_categoria", border=False, clear_on_submit=True):
            nombre = st.text_input("Nombre", placeholder = "ej. mascotas")
            descripcion = st.text_input("Descripcion", placeholder="Para qué sirve", width="stretch")
            crear = st.form_submit_button("Crear categoría", type = "primary", width="stretch")
            if crear:
                if not nombre.strip():
                    st.session_state["aviso"] = ("error", "**No se creó.** El nombre no puede estar vacío.")
                elif pl.crear_categoria(nombre.strip().lower(), descripcion.strip()):
                    st.session_state["aviso"] = ("success", f"Categoría «{nombre.strip().lower()}» creada en 0%. Dale un porcentaje abajo.")
                else:
                    st.session_state["aviso"] = ("error", "No se creó.** Prolog rechazó los datos: el nombre ya existe o no es válido.")
                    st.rerun()
aviso = st.session_state.pop("aviso", None)
if aviso:
    getattr(zona_aviso, aviso[0])(aviso[1])