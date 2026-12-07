"""Tests de app/pages/3_historial.py (pagina Historial).

Datos de prueba: febrero tiene un gasto (28, Renta $1000) y marzo tiene cuatro:
1 Renta $1000, 2 Super mercado $200, 3 Restaurante $500 (deseo), 4 Doctor $100.
"""


def abrir_en_marzo(abrir, vista=None):
    at = abrir("3_historial.py")
    at.session_state["h_anio"] = 2026
    at.session_state["h_mes"] = 3
    at.run()
    if vista:
        at.get("button_group")[0].set_value(vista).run()
    return at


def casillas(at):
    return [b for b in at.button if b.key.startswith("h_dia_")]


def test_carga_sin_errores(abrir):
    at = abrir("3_historial.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Historial"


def test_el_calendario_tiene_un_boton_por_dia_del_mes(abrir):
    at = abrir_en_marzo(abrir)
    assert len(casillas(at)) == 31


def test_al_abrir_un_mes_se_elige_el_ultimo_dia_con_gastos(abrir, texto_de):
    at = abrir_en_marzo(abrir)
    assert at.session_state["h_dia"] == 4
    texto = texto_de(at.markdown)
    assert "Miércoles 4 de marzo" in texto
    assert "Doctor" in texto


def test_pulsar_un_dia_muestra_sus_gastos(abrir, texto_de):
    at = abrir_en_marzo(abrir)
    at.button(key="h_dia_3").click().run()
    texto = texto_de(at.markdown)
    assert "Martes 3 de marzo" in texto
    assert "Restaurante" in texto
    assert "Doctor" not in texto
    assert "$500" in texto


def test_un_dia_sin_gastos_lo_dice(abrir, texto_de):
    at = abrir_en_marzo(abrir)
    at.button(key="h_dia_10").click().run()
    assert "No hay gastos ese día" in texto_de(at.info)


def test_las_categorias_del_mes_suman_el_total(abrir, texto_de):
    at = abrir_en_marzo(abrir)
    texto = texto_de(at.markdown)
    assert "Por categoría en marzo" in texto
    assert "Total gastado: $1,800" in texto
    assert "$1,300" in texto                       # necesidad: 1000 + 200 + 100
    assert "$500" in texto                         # deseo


def test_cambiar_de_mes_con_los_botones(abrir, texto_de):
    at = abrir_en_marzo(abrir)
    at.button(key="h_mes_2").click().run()
    assert at.session_state["h_mes"] == 2
    assert at.session_state["h_dia"] == 28
    assert "Total gastado: $1,000" in texto_de(at.markdown)


def test_los_meses_sin_datos_estan_desactivados(abrir):
    at = abrir_en_marzo(abrir)
    assert not at.button(key="h_mes_3").disabled
    assert not at.button(key="h_mes_2").disabled
    assert at.button(key="h_mes_6").disabled


def test_vista_anio_resume_los_meses_con_datos(abrir, texto_de):
    at = abrir_en_marzo(abrir, "Año")
    tabla = at.dataframe[0].value
    assert list(tabla["Mes"]) == ["Marzo", "Febrero"]           # el mas nuevo arriba
    assert "Por categoría en 2026" in texto_de(at.markdown)
    assert "Total gastado: $2,800" in texto_de(at.markdown)
    assert not casillas(at)                                      # sin calendario


def test_vista_dia_muestra_calendario_y_detalle_sin_la_grafica(abrir, texto_de):
    at = abrir_en_marzo(abrir, "Día")
    assert len(casillas(at)) == 31
    assert "Total del día" in texto_de(at.markdown)
    assert not at.dataframe


def test_un_anio_sin_datos_lo_avisa(abrir, texto_de):
    at = abrir_en_marzo(abrir)
    at.selectbox(key="h_anio").select(2025).run()
    assert not at.exception, [e.value for e in at.exception]
    assert "Todavía no hay movimientos en este año" in texto_de(at.caption)
    assert "Este mes no tiene gastos" in texto_de(at.info)
