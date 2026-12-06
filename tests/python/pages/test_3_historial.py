"""Tests de app/pages/3_historial.py (pagina Historial)."""


def ir_a_marzo(at):
    at.number_input(key="h_anio").set_value(2026)
    at.selectbox(key="h_mes").select("Marzo")
    return at.run()


def tabla(at, columna):
    """La primera tabla de la pagina que tenga esa columna (None si no hay)."""
    for d in at.dataframe:
        if columna in d.value.columns:
            return d.value
    return None


def test_carga_sin_errores(abrir):
    at = abrir("3_historial.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Historial"


def test_el_resumen_incluye_el_mes_elegido(abrir):
    at = ir_a_marzo(abrir("3_historial.py").run())
    resumen = tabla(at, "Ahorro")
    assert "03/2026" in list(resumen["Mes"])
    assert len(resumen) == 12


def test_el_resumen_respeta_cuantos_meses_pedir(abrir):
    at = abrir("3_historial.py").run()
    at.number_input(key="h_anio").set_value(2026)
    at.selectbox(key="h_mes").select("Marzo")
    at.selectbox(key="h_cuantos").select(6)
    at.run()
    assert len(tabla(at, "Ahorro")) == 6


def test_el_detalle_lista_los_gastos_de_marzo(abrir):
    at = ir_a_marzo(abrir("3_historial.py").run())
    gastos = tabla(at, "Categoría")
    assert len(gastos) == 4
    assert "Renta" in list(gastos["Descripción"])


def test_se_puede_filtrar_los_gastos_por_categoria(abrir):
    at = ir_a_marzo(abrir("3_historial.py").run())
    at.selectbox(key="h_cat").select("deseo").run()
    gastos = tabla(at, "Categoría")
    assert list(gastos["Descripción"]) == ["Restaurante"]


def test_el_detalle_lista_los_ingresos_de_marzo(abrir):
    at = ir_a_marzo(abrir("3_historial.py").run())
    ingresos = tabla(at, "Tipo")          # la primera con "Tipo" es la de gastos, asi que buscamos la de 3 filas de ingresos
    todas = [d.value for d in at.dataframe if "Tipo" in d.value.columns and "Categoría" not in d.value.columns and "Detalle" not in d.value.columns]
    assert len(todas) == 1 and len(todas[0]) == 3


def test_el_ahorro_muestra_los_movimientos_del_mes(abrir):
    at = ir_a_marzo(abrir("3_historial.py").run())
    mov = tabla(at, "Detalle")
    assert {"Transferencia", "Ajuste", "Porcentajes"} <= set(mov["Tipo"])


def test_un_mes_sin_datos_lo_dice(abrir, texto_de):
    at = abrir("3_historial.py").run()
    at.number_input(key="h_anio").set_value(2030).run()
    texto = texto_de(at.info)
    assert "No hay movimientos en estos meses" in texto
    assert "No hay gastos para este mes" in texto
    assert "No hay ingresos para este mes" in texto