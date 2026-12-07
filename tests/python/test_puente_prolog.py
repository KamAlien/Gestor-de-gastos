"""Tests de app/puente_prolog.py. Dos partes:

  1. SIN Prolog:  se sustituye consultar_una / consultar_todas por un espia que guarda el goal que el
                  puente arma y devuelve lo que el test le diga. No toca datos ni arranca Prolog.
  2. CON Prolog:  el puente contra Prolog real (Janus), con datos de prueba sobre una copia temporal del
                  proyecto. Cada test pide el fixture `datos` (ver conftest.py).
"""
import pytest
import puente_prolog as pb

OK = {"truth": True}


class Espia:
    """Guarda los goals recibidos. `una` y `todas` pueden ser un valor fijo o una funcion(goal)."""
    def __init__(self, una=OK, todas=None):
        self.goals = []
        self.una = una
        self.todas = [] if todas is None else todas

    def consultar_una(self, goal):
        self.goals.append(goal)
        r = self.una(goal) if callable(self.una) else self.una
        return r

    def consultar_todas(self, goal):
        self.goals.append(goal)
        return self.todas(goal) if callable(self.todas) else self.todas


@pytest.fixture
def espiar(monkeypatch):
    def _espiar(una=OK, todas=None):
        e = Espia(una, todas)
        monkeypatch.setattr(pb, "consultar_una", e.consultar_una)
        monkeypatch.setattr(pb, "consultar_todas", e.consultar_todas)
        return e
    return _espiar


# ------------------------------------------------------------------ convertir Python -> Prolog
def test_atomo_simple():
    assert pb.atomo("necesidad") == "'necesidad'"


def test_atomo_con_comilla_simple():
    assert pb.atomo("it's") == "'it\\'s'"


def test_atomo_con_barra():
    assert pb.atomo("a\\b") == "'a\\\\b'"


def test_atomo_acepta_numeros():
    assert pb.atomo(5) == "'5'"


def test_cadena_simple():
    assert pb.cadena("Super mercado") == '"Super mercado"'


def test_cadena_con_comillas_dobles():
    assert pb.cadena('dijo "hola"') == '"dijo \\"hola\\""'


def test_cadena_conserva_tildes():
    assert pb.cadena("Café") == '"Café"'


def test_prioridades_en_formato_prolog():
    assert pb._prioridades_prolog([("deseo", 50), ("necesidad", 10)]) == "['deseo'-50.0,'necesidad'-10.0]"


def test_prioridades_vacias():
    assert pb._prioridades_prolog([]) == "[]"


# ------------------------------------------------------------------ palabras de una descripcion
def test_sin_tildes():
    assert pb._sin_tildes("canción áéíóú") == "cancion aeiou"


def test_palabras_quita_las_vacias():
    assert pb.palabras_de("Fui a comer aguacate") == ["comer", "aguacate"]


def test_palabras_sin_repetir():
    assert pb.palabras_de("pan pan pan") == ["pan"]


def test_palabras_ignora_numeros_y_cortas():
    assert pb.palabras_de("ab pan 123") == ["pan"]


def test_palabras_vacia_si_todo_es_vacio():
    assert pb.palabras_de("me fui de la") == []


def test_palabras_vacias_con_tilde():
    assert pb.palabras_de("Compré café") == ["café"]


def test_palabras_en_minusculas():
    assert pb.palabras_de("AGUACATE") == ["aguacate"]


def test_nombre_de_cuenta_global():
    assert pb._nombre_cuenta("global", "lo que sea") == "Cuenta global"


def test_nombre_de_cuenta_normal():
    assert pb._nombre_cuenta("deseo", "viajes") == "deseo · viajes"


# ------------------------------------------------------------------ numeros que devuelve (o cero si falla)
@pytest.mark.parametrize("funcion, goal", [
    (pb.total_ingresos, "total_ingresos(2026, 3, T)"),
    (pb.total_gastos, "total_gastos(2026, 3, T)"),
    (pb.ahorro_del_mes, "total_month_saving(2026, 3, T)"),
])
def test_totales_arman_el_goal_y_devuelven_el_valor(espiar, funcion, goal):
    e = espiar(una={"truth": True, "T": 1700})
    assert funcion(2026, 3) == 1700
    assert e.goals == [goal]


@pytest.mark.parametrize("funcion", [pb.total_ingresos, pb.total_gastos, pb.ahorro_del_mes])
def test_totales_dan_cero_si_prolog_falla(espiar, funcion):
    espiar(una=None)
    assert funcion(2026, 3) == 0


def test_gasto_por_categoria(espiar):
    e = espiar(una={"truth": True, "T": 300})
    assert pb.gasto_por_categoria("deseo", 2026, 3) == 300
    assert e.goals == ["total_gasto_por_categoria('deseo', 2026, 3, T)"]


def test_porcentajes(espiar):
    e = espiar(una={"truth": True, "P": 42})
    assert pb.porcentaje_categoria("deseo", 2026, 3) == 42
    assert pb.porcentaje_gasto_total(2026, 3) == 42
    assert pb.porcentaje_ahorro(2026, 3) == 42
    assert e.goals == ["porcentaje_gasto_por_categoria('deseo', 2026, 3, P)",
                       "porcentaje_gasto_total(2026, 3, P)", "porcentaje_ahorro(2026, 3, P)"]


def test_porcentajes_cero_si_falla(espiar):
    espiar(una=None)
    assert pb.porcentaje_categoria("deseo", 2026, 3) == 0
    assert pb.porcentaje_gasto_total(2026, 3) == 0
    assert pb.porcentaje_ahorro(2026, 3) == 0


def test_comparar_devuelve_diferencia_y_mensaje(espiar):
    espiar(una={"truth": True, "R": 50, "M": "Gastaste mas"})
    r = pb.comparar(2026, 3)
    assert r["gastos"] == {"diferencia": 50, "mensaje": "Gastaste mas"}
    assert set(r) == {"gastos", "ingresos", "ahorro"}


def test_comparar_none_si_prolog_falla(espiar):
    espiar(una=None)
    assert pb.comparar(2026, 3) == {"gastos": None, "ingresos": None, "ahorro": None}


def test_informe_junta_todo(espiar):
    def una(goal):
        return {"truth": True, "T": 10}
    espiar(una=una, todas=lambda g: [{"C": "necesidad"}, {"C": "deseo"}])
    r = pb.informe_mes(2026, 3)
    assert r == {"ingresos": 10, "gastos": 10, "ahorro": 10, "por_categoria": {"necesidad": 10, "deseo": 10}}


# ------------------------------------------------------------------ listas de categorias y tipos
def test_categorias_gasto(espiar):
    e = espiar(todas=[{"C": "necesidad"}, {"C": "deseo"}])
    assert pb.categorias_gasto() == ["necesidad", "deseo"]
    assert e.goals == ["expenses_type(C)"]


def test_tipo_ingreso(espiar):
    e = espiar(todas=[{"T": "salario"}])
    assert pb.tipo_ingreso() == ["salario"]
    assert e.goals == ["income_type(T)"]


def test_todas_las_categorias(espiar):
    espiar(todas=[{"C": "necesidad"}, {"C": "ahorro"}])
    assert pb.todas_las_categorias() == ["necesidad", "ahorro"]


def test_metas_categorias(espiar):
    espiar(todas=[{"C": "necesidad", "P": 50}, {"C": "deseo", "P": 30}])
    assert pb.metas_categorias() == {"necesidad": 50, "deseo": 30}


def test_categorias_detalle_no_repite_nombres(espiar):
    espiar(todas=[{"C": "deseo", "D": "Gustos", "P": 30}, {"C": "deseo", "D": "Gustos", "P": 30},
                  {"C": "necesidad", "D": "Basico", "P": 50}])
    assert pb.categorias_detalle() == [{"nombre": "deseo", "descripcion": "Gustos", "porcentaje": 30},
                                       {"nombre": "necesidad", "descripcion": "Basico", "porcentaje": 50}]


# ------------------------------------------------------------------ clasificador
def test_clasificar_arma_el_goal(espiar):
    e = espiar(una={"truth": True, "C": "necesidad"})
    assert pb.clasificar("Doctor", "hospital") == "necesidad"
    assert e.goals == ['suggest_category("Doctor", "hospital", C)']


def test_clasificar_da_pendiente_si_no_sabe(espiar):
    espiar(una=None)
    assert pb.clasificar("Aguacate", "mercado") == "pendiente"


# ------------------------------------------------------------------ acciones: arman el goal y dicen si Prolog acepto
GASTO = {"anio": 2026, "mes": 12, "dia": 5, "descripcion": "Cine", "monto": 40, "categoria": "deseo", "general": "Ocio"}
INGRESO = {"anio": 2026, "mes": 12, "dia": 5, "descripcion": "Salario", "monto": 1000, "tipo": "salario"}

ACCIONES = [
    ("registrar_gasto", lambda: pb.registrar_gasto(2026, 12, 5, "Cine", 40, "deseo", "Ocio"),
     'register_expenses(2026, 12, 5, "Cine", 40, \'deseo\', "Ocio")'),
    ("registrar_ingresos", lambda: pb.registrar_ingresos(2026, 12, 5, "Salario", 1000, "salario"),
     'register_incomes(2026, 12, 5, "Salario", 1000, \'salario\')'),
    ("eliminar_gasto", lambda: pb.eliminar_gasto(GASTO),
     'delete_expenses(2026, 12, 5, "Cine", 40, \'deseo\', "Ocio")'),
    ("eliminar_ingreso", lambda: pb.eliminar_ingreso(INGRESO),
     'delete_income(2026, 12, 5, "Salario", 1000, \'salario\')'),
    ("crear_categoria", lambda: pb.crear_categoria("mascotas", "Perros y gatos"),
     'register_categories(\'mascotas\', "Perros y gatos")'),
    ("renombrar_categoria", lambda: pb.renombrar_categoria("deseo", "Ambicion", "Gustos"),
     'update_categories(\'deseo\', \'Ambicion\', "Gustos")'),
    ("eliminar_categoria", lambda: pb.eliminar_categoria("mascotas"),
     "delete_categories('mascotas')"),
    ("cambiar_porcentajes", lambda: pb.cambiar_porcentajes({"necesidad": 50, "deseo": 30}),
     "change_percents_categories(['necesidad'-50, 'deseo'-30])"),
    ("aprender_regla", lambda: pb.aprender_regla("aguacate", "necesidad", 2026, 12, 5),
     "learn_rule(\"aguacate\", 'necesidad', 2026, 12, 5)"),
    ("olvidar_regla", lambda: pb.olvidar_regla("aguacate", "necesidad"),
     "forget_rule(\"aguacate\", 'necesidad')"),
    ("crear_cuenta_ahorro", lambda: pb.crear_cuenta_ahorro(2026, 12, 5, "deseo", "viajes", "Vacaciones", 10),
     "register_saving_account(2026, 12, 5, 'deseo', \"viajes\", \"Vacaciones\", 10)"),
    ("eliminar_cuenta_ahorro", lambda: pb.eliminar_cuenta_ahorro(2026, 12, 5, "deseo", "viajes"),
     "delete_saving_account(2026, 12, 5, 'deseo', \"viajes\")"),
    ("transferir_dinero", lambda: pb.transferir_dinero(2026, 12, 5, ("necesidad", "hospital"), ("deseo", "viajes"), 10),
     "create_transfer(2026, 12, 5, 'necesidad', \"hospital\", 'deseo', \"viajes\", 10)"),
    ("ajustar_ahorro", lambda: pb.ajustar_ahorro(2026, 12, 5, 100),
     "register_change_saving(2026, 12, 5, 100)"),
    ("eliminar_ajuste_ahorro", lambda: pb.eliminar_ajuste_ahorro(2026, 12, 5, 100),
     "delete_change(2026, 12, 5, 100)"),
]
IDS = [a[0] for a in ACCIONES]


@pytest.mark.parametrize("nombre, llamar, goal", ACCIONES, ids=IDS)
def test_accion_arma_el_goal(espiar, nombre, llamar, goal):
    e = espiar(una=OK)
    llamar()
    assert e.goals[-1] == goal


@pytest.mark.parametrize("nombre, llamar, goal", ACCIONES, ids=IDS)
def test_accion_dice_true_si_prolog_acepta(espiar, nombre, llamar, goal):
    espiar(una=OK)
    assert llamar() is True


@pytest.mark.parametrize("nombre, llamar, goal", ACCIONES, ids=IDS)
def test_accion_dice_false_si_prolog_rechaza(espiar, nombre, llamar, goal):
    espiar(una=None)
    assert llamar() is False


# ------------------------------------------------------------------ usuario
def test_obtener_usuario_devuelve_tupla(espiar):
    espiar(una={"truth": True, "N": "Kam", "A": 20, "E": "k@x.com"})
    assert pb.obtener_usuario() == ("Kam", 20, "k@x.com")


def test_obtener_usuario_none_si_no_hay(espiar):
    espiar(una=None)
    assert pb.obtener_usuario() is None


def test_guardar_usuario_crea_si_no_existe(espiar):
    def una(goal):
        return None if goal.startswith("user(") else OK
    e = espiar(una=una)
    assert pb.guardar_usuario("Kam", 20, "k@x.com") is True
    assert e.goals[-1] == 'create_user("Kam", 20, "k@x.com")'


def test_guardar_usuario_actualiza_si_existe(espiar):
    def una(goal):
        return {"truth": True, "N": "Kam", "A": 20, "E": "k@x.com"} if goal.startswith("user(") else OK
    e = espiar(una=una)
    assert pb.guardar_usuario("Kam", 21, "k@x.com") is True
    assert e.goals[-1] == 'update_user("Kam", 21, "k@x.com")'


# ------------------------------------------------------------------ gastos e ingresos del mes
def test_gastos_del_mes_mas_reciente_primero(espiar):
    espiar(todas=[{"D": 1, "Desc": "Renta", "A": 1000, "C": "necesidad", "G": "alquiler"},
                  {"D": 4, "Desc": "Doctor", "A": 100, "C": "necesidad", "G": "hospital"}])
    gastos = pb.gastos_del_mes(2026, 3)
    assert [g["dia"] for g in gastos] == [4, 1]
    assert gastos[0] == {"anio": 2026, "mes": 3, "dia": 4, "descripcion": "Doctor", "monto": 100,
                         "categoria": "necesidad", "general": "hospital"}


def test_ingresos_del_mes_mas_reciente_primero(espiar):
    espiar(todas=[{"D": 2, "Desc": "Salario", "A": 1000, "T": "salario"},
                  {"D": 4, "Desc": "Regalo", "A": 200, "T": "ingreso_extra"}])
    assert [i["dia"] for i in pb.ingresos_del_mes(2026, 3)] == [4, 2]


def test_contadores(espiar):
    espiar(todas=[{}, {}, {}])
    assert pb.numero_ingresos(2026, 3) == 3
    assert pb.numero_gastos(2026, 3) == 3
    assert pb.gastos_pendientes(2026, 3) == 3


def test_ultimos_gastos_toma_los_mas_nuevos_de_cualquier_mes(espiar):
    filas = [{"Y": 2026, "M": 2, "D": 28, "Desc": "a", "A": 1, "C": "x", "G": "g"},
             {"Y": 2026, "M": 3, "D": 4, "Desc": "b", "A": 2, "C": "x", "G": "g"},
             {"Y": 2026, "M": 3, "D": 1, "Desc": "c", "A": 3, "C": "x", "G": "g"}]
    espiar(todas=filas)
    assert [g["descripcion"] for g in pb.ultimos_gastos(2)] == ["b", "c"]


def test_usos_de_una_categoria(espiar):
    espiar(todas=lambda goal: [{}, {}] if goal.startswith("expenses") else [{}])
    assert pb.usos_categoria("deseo") == {"gastos": 2, "cuentas": 1}


# ------------------------------------------------------------------ alertas
def test_alertas_ordena_error_antes_que_aviso(espiar):
    espiar(todas=[{"N": "warn", "C": "low_savings", "M": "a"}, {"N": "error", "C": "negative_account(x)", "M": "b"}])
    assert [a["nivel"] for a in pb.alertas(2026, 3)] == ["error", "warn"]


def test_alertas_filtra_por_tipo(espiar):
    espiar(todas=[{"N": "warn", "C": "low_savings", "M": "a"}, {"N": "error", "C": "negative_account(x)", "M": "b"}])
    r = pb.alertas(2026, 3, tipos=["low_savings"])
    assert [a["codigo"] for a in r] == ["low_savings"]


# ------------------------------------------------------------------ reglas del clasificador
def test_reglas_primero_aprendidas_nuevas_y_luego_base(espiar):
    def todas(goal):
        if goal.startswith("learned_rule"):
            return [{"W": "viejo", "C": "deseo", "Y": 2026, "M": 1, "D": 2},
                    {"W": "nuevo", "C": "necesidad", "Y": 2026, "M": 12, "D": 5}]
        return [{"W": "renta", "C": "necesidad"}, {"W": "renta", "C": "necesidad"}]
    espiar(todas=todas)
    r = pb.reglas_clasificador()
    assert [x["palabra"] for x in r] == ["nuevo", "viejo", "renta"]
    assert r[0]["fecha"] == "05/12/2026" and r[0]["origen"] == "aprendida"
    assert r[2]["origen"] == "base" and r[2]["fecha"] == ""


# ------------------------------------------------------------------ cuentas de ahorro
def test_cuentas_detalle_pone_la_global_primero(espiar):
    def todas(goal):
        return [{"C": "deseo", "S": "viajes", "D": "Vacaciones", "P": 10},
                {"C": "global", "S": "Cuenta de Ahorro global", "D": "x", "P": 90}]
    espiar(una={"truth": True, "B": 25}, todas=todas)
    cuentas = pb.cuentas_ahorro_detalle(2026, 3)
    assert cuentas[0]["global"] is True and cuentas[0]["nombre"] == "Cuenta global"
    assert cuentas[1]["nombre"] == "deseo · viajes" and cuentas[1]["saldo"] == 25


def test_cuentas_ahorro_nombra_la_global(espiar):
    espiar(una={"truth": True, "B": 5}, todas=[{"C": "global", "S": "x"}, {"C": "deseo", "S": "viajes"}])
    assert [c["nombre"] for c in pb.cuentas_ahorro(2026, 3)] == ["Ahorro global", "Deseo · viajes"]
    assert pb.ahorro_acumulado(2026, 3) == 10


def test_historial_saldos_cruza_el_anio(monkeypatch):
    monkeypatch.setattr(pb, "cuentas_ahorro_detalle", lambda a, m: [{"nombre": "Cuenta global", "saldo": m}])
    filas = pb.historial_saldos(2026, 2, cuantos=3)
    assert [f["mes"] for f in filas] == ["12/2025", "01/2026", "02/2026"]
    assert [f["saldo"] for f in filas] == [12, 1, 2]


def test_movimientos_mas_nuevos_primero(espiar):
    def todas(goal):
        if goal.startswith("transfer_money"):
            return [{"Y": 2026, "M": 3, "D": 2, "CO": "necesidad", "SO": "hospital", "CD": "deseo", "SD": "viajes", "A": 10}]
        if goal.startswith("savings_adjustments"):
            return [{"Y": 2026, "M": 3, "D": 5, "A": 100}]
        return [{"Y": 2026, "M": 3, "D": 1, "C": "global", "S": "g", "P": 70},
                {"Y": 2026, "M": 3, "D": 1, "C": "deseo", "S": "viajes", "P": 10}]
    espiar(todas=todas)
    mov = pb.movimientos_ahorro()
    assert [m["tipo"] for m in mov] == ["Ajuste", "Transferencia", "Porcentajes"]
    assert mov[1]["detalle"] == "necesidad · hospital → deseo · viajes"
    assert mov[2]["monto"] is None and "Cuenta global 70%" in mov[2]["detalle"]


def test_estado_datos_dice_si_el_archivo_existe(espiar, monkeypatch, tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "user.pl").write_text("x")
    monkeypatch.setattr(pb, "RAIZ", tmp_path)
    espiar(todas=[{}, {}])
    estado = pb.estado_datos()
    assert len(estado) == len(pb.ARCHIVOS_DATOS)
    por_archivo = {e["archivo"]: e for e in estado}
    assert por_archivo["user.pl"]["guardado"] is True
    assert por_archivo["expenses.pl"]["guardado"] is False
    assert por_archivo["expenses.pl"]["filas"] == 2


def test_el_ajuste_conserva_el_tipo_del_monto(espiar):
    """Registrar y borrar deben escribir el monto igual (50 no es 50.0 en Prolog), o el borrado no encuentra el ajuste."""
    e = espiar(una=OK)
    pb.ajustar_ahorro(2026, 12, 5, 50.5)
    pb.eliminar_ajuste_ahorro(2026, 12, 5, 50.5)
    pb.ajustar_ahorro(2026, 12, 5, 50)
    pb.eliminar_ajuste_ahorro(2026, 12, 5, 50)
    assert e.goals == ["register_change_saving(2026, 12, 5, 50.5)", "delete_change(2026, 12, 5, 50.5)",
                       "register_change_saving(2026, 12, 5, 50)", "delete_change(2026, 12, 5, 50)"]


# ------------------------------------------------------------------ guardar y recargar
def test_guardar_y_recargar(espiar):
    e = espiar(una=OK)
    assert pb.guardar_todo() is True and pb.recargar_todo() is True
    assert e.goals == ["save_all_data", "load_all_data"]


# ------------------------------------------------------------------ plan de ahorro
def test_duracion_en_meses(espiar):
    e = espiar(una={"truth": True, "Total": 15})
    assert pb.duracion_en_meses(1, 3) == 15
    assert e.goals == ["plan_duration_months(1, 3, Total)"]


def test_duracion_en_meses_none_si_esta_vacia(espiar):
    espiar(una=None)
    assert pb.duracion_en_meses(0, 0) is None


def test_plan_valido_arma_el_goal(espiar):
    e = espiar(una=OK)
    assert pb.plan_valido(1000, 3, [("deseo", 50)]) is True
    assert e.goals == ["valid_savings_plan(1000.0, 3, ['deseo'-50.0])"]


def test_plan_valido_false_si_prolog_rechaza(espiar):
    espiar(una=None)
    assert pb.plan_valido(0, 3, [("deseo", 50)]) is False


def test_plan_ahorro_junta_resumen_y_recortes(espiar):
    def una(goal):
        if goal.startswith("savings_plan_window_size"):
            return {"truth": True, "Size": 3}
        return {"truth": True, "Needed": 333.3, "Average": 250, "Gap": 83.3, "Remaining": 0, "Status": "with_cuts", "Extra": 0}
    e = espiar(una=una, todas=[{"Cat": "deseo", "Spent": 250, "Cut": 83.3, "Available": 125}])
    plan = pb.plan_ahorro(2026, 12, 1000, 3, [("deseo", 50)])
    assert plan["estado"] == "with_cuts" and plan["meses_base"] == 3
    assert plan["recortes"] == [{"categoria": "deseo", "gasto": 250, "recorte": 83.3, "maximo": 125, "nuevo": 250 - 83.3}]
    assert e.goals[0].startswith("savings_plan(2026, 12, 1000.0, 3, ['deseo'-50.0], Needed")


def test_plan_ahorro_none_si_prolog_falla(espiar):
    espiar(una=None)
    assert pb.plan_ahorro(2026, 12, 1000, 3, [("deseo", 50)]) is None


# ====================================================================================================
# PARTE 2: CON PROLOG REAL (cada test pide el fixture `datos`)
# ====================================================================================================


# ------------------------------------------------------------------ totales del mes
def test_total_de_ingresos_de_marzo(datos):
    assert datos.total_ingresos(2026, 3) == 1700


def test_total_de_gastos_de_marzo(datos):
    assert datos.total_gastos(2026, 3) == 1800


def test_mes_sin_datos_da_cero(datos):
    assert datos.total_ingresos(2030, 1) == 0
    assert datos.total_gastos(2030, 1) == 0


def test_gasto_por_categoria_con_prolog(datos):
    assert datos.gasto_por_categoria("necesidad", 2026, 3) == 1300
    assert datos.gasto_por_categoria("deseo", 2026, 3) == 500


def test_informe_del_mes(datos):
    informe = datos.informe_mes(2026, 3)
    assert informe["ingresos"] == 1700 and informe["gastos"] == 1800
    assert informe["por_categoria"]["deseo"] == 500


# ------------------------------------------------------------------ listas
def test_gastos_del_mes_mas_reciente_primero_con_prolog(datos):
    gastos = datos.gastos_del_mes(2026, 3)
    assert [g["dia"] for g in gastos] == [4, 3, 2, 1]
    assert gastos[0]["descripcion"] == "Doctor"


def test_ingresos_del_mes(datos):
    assert [i["descripcion"] for i in datos.ingresos_del_mes(2026, 3)] == ["Regalo", "Venta", "Salario"]


def test_contadores_con_prolog(datos):
    assert datos.numero_gastos(2026, 3) == 4
    assert datos.numero_ingresos(2026, 3) == 3
    assert datos.gastos_pendientes(2026, 3) == 0


def test_ultimos_gastos_cruzan_meses(datos):
    ultimos = datos.ultimos_gastos(5)
    assert len(ultimos) == 5
    assert (ultimos[0]["mes"], ultimos[0]["dia"]) == (3, 4)
    assert (ultimos[-1]["mes"], ultimos[-1]["dia"]) == (2, 28)


def test_categorias_que_acepta_un_gasto(datos):
    categorias = datos.categorias_gasto()
    assert "necesidad" in categorias and "deseo" in categorias
    assert "ahorro" not in categorias


def test_todas_las_categorias_incluyen_ahorro(datos):
    assert "ahorro" in datos.todas_las_categorias()


def test_metas_suman_cien(datos):
    metas = datos.metas_categorias()
    assert metas["necesidad"] == 50 and metas["deseo"] == 30 and metas["ahorro"] == 20


# ------------------------------------------------------------------ registrar y eliminar gastos
def test_registrar_gasto_valido(datos):
    assert datos.registrar_gasto(2026, 3, 10, "Cine", 40, "deseo", "ocio") is True
    assert datos.numero_gastos(2026, 3) == 5
    assert datos.total_gastos(2026, 3) == 1840


@pytest.mark.parametrize("anio, mes, dia, desc, monto, cat", [
    (2026, 2, 30, "Cine", 40, "deseo"),           # 30 de febrero
    (2026, 13, 1, "Cine", 40, "deseo"),           # mes 13
    (2026, 3, 10, "", 40, "deseo"),               # sin descripcion
    (2026, 3, 10, "Cine", -5, "deseo"),           # monto negativo
    (2026, 3, 10, "Cine", 40, "no_existe"),       # categoria inexistente
], ids=["30_de_febrero", "mes_13", "sin_descripcion", "monto_negativo", "categoria_inexistente"])
def test_registrar_gasto_invalido_no_cambia_nada(datos, anio, mes, dia, desc, monto, cat):
    antes = datos.numero_gastos(2026, 3)
    assert datos.registrar_gasto(anio, mes, dia, desc, monto, cat, "x") is False
    assert datos.numero_gastos(2026, 3) == antes


def test_eliminar_gasto(datos):
    doctor = datos.gastos_del_mes(2026, 3)[0]
    assert datos.eliminar_gasto(doctor) is True
    assert datos.numero_gastos(2026, 3) == 3


def test_eliminar_gasto_que_no_existe(datos):
    falso = {"anio": 2026, "mes": 3, "dia": 20, "descripcion": "Nada", "monto": 1, "categoria": "deseo", "general": "x"}
    assert datos.eliminar_gasto(falso) is False


# ------------------------------------------------------------------ registrar y eliminar ingresos
def test_registrar_ingreso_valido(datos):
    assert datos.registrar_ingresos(2026, 3, 10, "Extra", 100, "ingreso_extra") is True
    assert datos.total_ingresos(2026, 3) == 1800


def test_registrar_ingreso_invalido(datos):
    assert datos.registrar_ingresos(2026, 3, 10, "Extra", 100, "loteria") is False
    assert datos.registrar_ingresos(2026, 2, 30, "Extra", 100, "salario") is False


def test_eliminar_ingreso(datos):
    regalo = datos.ingresos_del_mes(2026, 3)[0]
    assert datos.eliminar_ingreso(regalo) is True
    assert datos.numero_ingresos(2026, 3) == 2


# ------------------------------------------------------------------ usuario
def test_usuario_se_crea_y_se_actualiza(datos):
    assert datos.obtener_usuario() is None
    assert datos.guardar_usuario("Kam", 20, "kam@example.com") is True
    assert datos.obtener_usuario() == ("Kam", 20, "kam@example.com")
    assert datos.guardar_usuario("Kam", 21, "kam@example.com") is True
    assert datos.obtener_usuario()[1] == 21


# ------------------------------------------------------------------ categorias
def test_crear_y_eliminar_categoria(datos):
    assert datos.crear_categoria("mascotas", "Perros y gatos") is True
    assert "mascotas" in datos.todas_las_categorias()
    assert datos.usos_categoria("mascotas") == {"gastos": 0, "cuentas": 0}
    assert datos.eliminar_categoria("mascotas") is True
    assert "mascotas" not in datos.todas_las_categorias()


def test_no_se_crea_una_categoria_repetida(datos):
    assert datos.crear_categoria("deseo", "otra vez") is False


def test_renombrar_categoria(datos):
    assert datos.renombrar_categoria("deseo", "Ambicion", "Gustos") is True
    nombres = [c["nombre"] for c in datos.categorias_detalle()]
    assert "Ambicion" in nombres and "deseo" not in nombres


def test_usos_de_una_categoria_con_datos(datos):
    assert datos.usos_categoria("necesidad")["gastos"] == 4


def test_categorias_detalle(datos):
    detalle = {c["nombre"]: c for c in datos.categorias_detalle()}
    assert detalle["necesidad"]["porcentaje"] == 50
    assert set(detalle["deseo"]) == {"nombre", "descripcion", "porcentaje"}


# ------------------------------------------------------------------ clasificador y reglas
def test_clasificar_devuelve_una_categoria_que_existe(datos):
    assert datos.clasificar("Doctor", "hospital") in datos.todas_las_categorias()


def test_aprender_y_olvidar_una_regla(datos):
    try:
        assert datos.aprender_regla("aguacate", "necesidad", 2026, 12, 5) is True
        reglas = datos.reglas_clasificador()
        aprendidas = [r for r in reglas if r["origen"] == "aprendida"]
        assert [(r["palabra"], r["categoria"]) for r in aprendidas] == [("aguacate", "necesidad")]
        assert aprendidas[0]["fecha"] == "05/12/2026"
    finally:
        datos.olvidar_regla("aguacate", "necesidad")
    assert not [r for r in datos.reglas_clasificador() if r["origen"] == "aprendida"]


def test_no_se_aprende_una_regla_con_fecha_imposible(datos):
    assert datos.aprender_regla("aguacate", "necesidad", 1999, 12, 3) is False


# ------------------------------------------------------------------ cuentas de ahorro
def test_cuentas_detalle_la_global_va_primero(datos):
    cuentas = datos.cuentas_ahorro_detalle(2026, 3)
    assert cuentas[0]["global"] is True
    assert len(cuentas) == 3
    assert all(isinstance(c["saldo"], (int, float)) for c in cuentas)


def test_ahorro_acumulado_es_la_suma_de_las_cuentas(datos):
    cuentas = datos.cuentas_ahorro(2026, 3)
    assert datos.ahorro_acumulado(2026, 3) == sum(c["saldo"] for c in cuentas)


def test_historial_de_saldos_tiene_una_fila_por_cuenta_y_mes(datos):
    assert len(datos.historial_saldos(2026, 3, cuantos=4)) == 4 * 3


def test_movimientos_del_ahorro(datos):
    tipos = {m["tipo"] for m in datos.movimientos_ahorro()}
    assert tipos == {"Transferencia", "Ajuste", "Porcentajes"}


def test_ajuste_de_ahorro_se_registra_y_se_borra(datos):
    antes = len(datos.movimientos_ahorro())
    assert datos.ajustar_ahorro(2026, 3, 20, 50) is True
    assert len(datos.movimientos_ahorro()) == antes + 1
    assert datos.eliminar_ajuste_ahorro(2026, 3, 20, 50) is True
    assert len(datos.movimientos_ahorro()) == antes


def test_crear_y_eliminar_cuenta_de_ahorro(datos):
    assert datos.crear_cuenta_ahorro(2026, 3, 20, "deseo", "regalos", "Para cumples", 5) is True
    assert any(c["sub"] == "regalos" for c in datos.cuentas_ahorro_detalle(2026, 3))
    assert datos.eliminar_cuenta_ahorro(2026, 3, 21, "deseo", "regalos") is True


def test_no_se_elimina_la_cuenta_global(datos):
    assert datos.eliminar_cuenta_ahorro(2026, 3, 21, "global", "Cuenta de Ahorro global") is False


def test_transferencia_con_cuenta_que_no_existe_se_rechaza(datos):
    assert datos.transferir_dinero(2026, 3, 20, ("deseo", "no_existe"), ("deseo", "viajes"), 5) is False


# ------------------------------------------------------------------ alertas y datos
def test_alertas_es_una_lista_de_avisos(datos):
    avisos = datos.alertas(2026, 3)
    assert isinstance(avisos, list)
    assert all({"nivel", "codigo", "mensaje"} <= set(a) for a in avisos)


def test_estado_de_los_datos(datos):
    estado = datos.estado_datos()
    assert {e["archivo"] for e in estado} == {a[0] for a in datos.ARCHIVOS_DATOS}
    expenses = next(e for e in estado if e["archivo"] == "expenses.pl")
    assert expenses["filas"] == 5


# ------------------------------------------------------------------ plan de ahorro
def test_duracion_en_meses_con_prolog(datos):
    assert datos.duracion_en_meses(1, 3) == 15
    assert datos.duracion_en_meses(0, 6) == 6
    assert datos.duracion_en_meses(0, 0) is None


def test_plan_valido(datos):
    assert datos.plan_valido(1000, 3, [("deseo", 50), ("necesidad", 10)]) is True


@pytest.mark.parametrize("meta, meses, prioridades", [
    (0, 3, [("deseo", 50)]),
    (1000, 0, [("deseo", 50)]),
    (1000, 3, []),
    (1000, 3, [("ahorro", 50)]),
    (1000, 3, [("deseo", 150)]),
    (1000, 3, [("deseo", 50), ("deseo", 20)]),
], ids=["meta_cero", "cero_meses", "sin_prioridades", "recortar_ahorro", "porcentaje_150", "categoria_repetida"])
def test_plan_invalido(datos, meta, meses, prioridades):
    assert datos.plan_valido(meta, meses, prioridades) is False


def test_plan_sin_datos(datos):
    plan = datos.plan_ahorro(2030, 12, 1000, 3, [("deseo", 50)])
    assert plan["estado"] == "no_data"
    assert plan["meses_base"] == 0
    assert round(plan["necesario"], 2) == 333.33


def test_plan_con_dos_meses_de_datos(datos):
    # abril mira marzo y febrero (los dos tienen datos) y enero (no tiene)
    plan = datos.plan_ahorro(2026, 4, 1000, 3, [("deseo", 50), ("necesidad", 10)])
    assert plan["meses_base"] == 2
    assert [r["categoria"] for r in plan["recortes"]] == ["deseo", "necesidad"]
    assert set(plan) == {"necesario", "promedio", "brecha", "falta", "estado", "extra", "meses_base", "recortes"}

def test_resumen_por_mes(datos):
    resumen = datos.resumen_por_mes(2026, 3, 2)
    assert [(r["anio"], r["mes"]) for r in resumen] == [(2026, 2), (2026, 3)]     # el mas viejo primero
    marzo = resumen[-1]
    assert marzo["ingresos"] == datos.total_ingresos(2026, 3)
    assert marzo["gastos"] == datos.total_gastos(2026, 3)
    assert marzo["ahorro"] == datos.ahorro_del_mes(2026, 3)


def test_resumen_por_mes_cruza_el_anio(datos):
    resumen = datos.resumen_por_mes(2026, 1, 3)
    assert [(r["anio"], r["mes"]) for r in resumen] == [(2025, 11), (2025, 12), (2026, 1)]

def gasto_por_dia(anio, mes):
    """{dia: total gastado ese dia} (solo los dias con gastos)."""
    por_dia = {}
    for g in gastos_del_mes(anio, mes):
        por_dia[g["dia"]] = por_dia.get(g["dia"], 0) + g["monto"]
    return por_dia