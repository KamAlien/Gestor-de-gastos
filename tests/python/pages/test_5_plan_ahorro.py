"""Tests de app/pages/5_plan_ahorro.py (pagina Plan de ahorro)."""
import datetime as dt

def test_carga_sin_errores(abrir):
    at = abrir("5_plan_ahorro.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Plan de Ahorro"


def test_calcula_con_los_valores_por_defecto(abrir):
    at = abrir("5_plan_ahorro.py").run()
    assert "Tu plan" in at.subheader[0].value
    assert len(at.metric) == 3


def test_pide_una_meta_mayor_que_cero(abrir, texto_de):
    at = abrir("5_plan_ahorro.py").run()
    at.number_input(key="plan_meta").set_value(0.0).run()
    assert "mayor que cero" in texto_de(at.markdown)
    assert len(at.metric) == 0


def test_pide_una_duracion(abrir, texto_de):
    at = abrir("5_plan_ahorro.py").run()
    at.number_input(key="plan_meses").set_value(0).run()
    assert "al menos un mes" in texto_de(at.markdown)


def test_acepta_anios_y_meses_juntos(abrir):
    at = abrir("5_plan_ahorro.py").run()
    at.number_input(key="plan_anios").set_value(1).run()
    at.number_input(key="plan_meses").set_value(3).run()
    assert not at.exception
    assert "1 año y 3 meses" in at.subheader[0].value


def test_sin_categorias_para_recortar_lo_avisa(abrir, texto_de):
    at = abrir("5_plan_ahorro.py").run()
    for i in range(len(at.session_state["plan_orden"])):
        at.button(key="plan_del_0").click().run()
    assert "al menos una categoría" in texto_de(at.markdown)


def test_avisa_si_hay_pocos_meses_de_historial(abrir, datos, texto_de):
    hoy = dt.date.today()
    anio, mes = (hoy.year, hoy.month - 1) if hoy.month > 1 else (hoy.year - 1, 12)
    datos.registrar_ingresos(anio, mes, 1, "Salario", 1000, "salario")
    datos.registrar_gasto(anio, mes, 2, "Renta", 300, "necesidad", "alquiler")
    at = abrir("5_plan_ahorro.py").run()
    assert "pocos meses de historial" in texto_de(at.caption)