"""Tests de app/pages/1_gastos.py (pagina Gastos)."""


def llenar(at, anio=2026, mes=3, dia=10, desc="zzzxqw", general="qwxz", monto=10, categoria=None):
    at.number_input(key="g_anio").set_value(anio)
    at.number_input(key="g_mes").set_value(mes)
    at.number_input(key="g_dia").set_value(dia)
    at.text_input(key="g_desc").set_value(desc)
    at.text_input(key="g_gen").set_value(general)
    at.number_input(key="g_monto").set_value(monto)
    if categoria:
        at.selectbox(key="g_cat").select(categoria)


def registrar(at):
    next(b for b in at.button if b.label == "Registrar gasto").click().run()


def test_carga_sin_errores(abrir):
    at = abrir("1_gastos.py").run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title[0].value == "Gastos"


def test_rechaza_una_descripcion_vacia(abrir, texto_de):
    at = abrir("1_gastos.py").run()
    llenar(at, desc="", monto=40, categoria="deseo")
    registrar(at)
    assert "no puede estar vac" in texto_de(at.error)


def test_rechaza_un_monto_en_cero(abrir, texto_de):
    at = abrir("1_gastos.py").run()
    llenar(at, desc="Cine", monto=0, categoria="deseo")
    registrar(at)
    assert "mayor que 0" in texto_de(at.error)


def test_rechaza_una_fecha_que_no_existe(abrir, texto_de):
    at = abrir("1_gastos.py").run()
    llenar(at, mes=2, dia=30, desc="Cine", monto=40, categoria="deseo")
    registrar(at)
    assert "La fecha no existe" in texto_de(at.error)


def test_guarda_un_gasto_con_categoria_elegida(abrir, datos, texto_de):
    antes = datos.numero_gastos(2026, 3)
    at = abrir("1_gastos.py").run()
    llenar(at, desc="Cine", general="ocio", monto=40, categoria="deseo")
    registrar(at)
    assert "Gasto guardado" in texto_de(at.success)
    assert datos.numero_gastos(2026, 3) == antes + 1


def test_despues_de_guardar_el_formulario_queda_vacio(abrir):
    at = abrir("1_gastos.py").run()
    llenar(at, desc="Cine", general="ocio", monto=40, categoria="deseo")
    registrar(at)
    assert at.text_input(key="g_desc").value == ""
    assert at.number_input(key="g_monto").value == 0


def test_un_gasto_que_no_se_clasifica_queda_pendiente(abrir, datos):
    at = abrir("1_gastos.py").run()
    llenar(at)
    registrar(at)
    assert "gasto_pendiente" in at.session_state
    assert datos.numero_gastos(2026, 3) == 4          # todavia no se guardo


def test_el_gasto_pendiente_se_guarda_al_elegir_categoria(abrir, datos):
    at = abrir("1_gastos.py").run()
    llenar(at)
    registrar(at)
    at.button(key="pend_deseo").click().run()
    assert "gasto_pendiente" not in at.session_state
    assert datos.numero_gastos(2026, 3) == 5

def test_se_puede_cancelar_un_gasto_pendiente(abrir, datos):
    at = abrir("1_gastos.py").run()
    llenar(at)
    registrar(at)
    at.button(key="pend_cancel").click().run()
    assert "gasto_pendiente" not in at.session_state
    assert datos.numero_gastos(2026, 3) == 4

def test_rechaza_un_tipo_de_gasto_vacio(abrir, datos, texto_de):
    antes = datos.numero_gastos(2026, 3)
    at = abrir("1_gastos.py").run()
    llenar(at, desc="Cine", general="", monto=40, categoria="deseo")
    registrar(at)
    assert "tipo de gasto" in texto_de(at.error).lower()
    assert datos.numero_gastos(2026, 3) == antes