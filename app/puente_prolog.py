from pathlib import Path
import json
import janus_swi as janus

RAIZ = Path(__file__).resolve().parent.parent
Archivo_prolog = RAIZ /"prolog" / "main.pl"

_cargado = False

def iniciar():
    """Carga Prolog y los archivos de data/ una sola vez."""
    global _cargado
    if _cargado:
        return 
    janus.consult(str(Archivo_prolog))
    consultar_una("load_all_data")
    _cargado = True

def guardar_todo():
    return consultar_una("save_all_data") is not None

def recargar_todo():
    return consultar_una("load_all_data") is not None


def atomo(texto):
    """necesidad -> 'necesidad' (atomo entre comillas simples)"""
    return "'" + str(texto).replace("\\", "\\\\").replace("'", "\\") + "'"

def cadena(texto):
    """Super mercado -> "Super mercado" (cadena de Prolog)"""
    return json.dumps(str(texto), ensure_ascii=False)

def consultar_una(goal):
    """Devuelve dict con las variables si el goal tiene exito, None si falla"""
    r = janus.query_once(goal)
    return r if r.get("truth") else None

def consultar_todas(goal):
    """Devuelve la lista de todas las soluciones (cada una es un dict)."""
    return [dict(s) for s in janus.query(goal)]

def total_ingresos(anio, mes):
    r = consultar_una("total_ingresos(%d, %d, T)" %(anio, mes))
    return r["T"] if r else 0

def total_gastos(anio, mes):
    r = consultar_una("total_gastos(%d, %d, T)" %(anio, mes))
    return r["T"] if r else 0

def ahorro_del_mes(anio, mes):
    r = consultar_una("total_month_saving(%d, %d, T)" %(anio, mes))
    return r["T"] if r else 0

def gastos_por_categoria(categoria, anio, mes):
    r = consultar_una("totalgasto_por_categoria(%d, %d, T)" % (atomo(categoria), anio, mes))
    return r["T"] if r else 0

def informe_mes(anio, mes):
    """Todo lo que necesita la pantalla Resumen en un solo diccionario"""
    return {
        "ingresos": total_ingresos(anio, mes),
        "gastos": total_gastos(anio, mes),
        "ahorro": ahorro_del_mes(anio, mes),
        "necesidad": gastos_por_categoria("necesidad", anio, mes),   # Esto luego hay que cambiarlo porque son varias categorias
        "deseo": gastos_por_categoria("deseo", anio, mes),
            }


def comparar(anio, mes):
    """Diferencias con el mes anterior (+ mensaje de Prolog)."""
    salida = {}
    for clave, pred in (("gastos", "compare_expenses"), ("ingresos", "compare_income"), ("ahorro", "compare_savings")):
        r = consultar_una("%s, (%d, %d, R, M)" % (pred, anio, mes))
        salida[clave] = {"diferencia": r["R"], "mensaje": r["M"]} if r else None
    return salida

def categorias_gasto():
    """Categorías que Prolog acepta para un gasto (las mismas que valida valid_expenses)."""
    return [r["C"] for r in consultar_todas("expenses_type(C)")]

def tipo_ingreso():
    return [r["T"] for r in consultar_todas("incomes_type(T)")]

def clasificar(descripcion, descripcion_general):
    """Categoría que sugiere el clasificador, o 'pendiente' si no está seguro."""
    r = consultar_una("classify_expenses(%s, %s, C)" % (cadena(descripcion), cadena(descripcion_general)))
    return r["C"] if r else "pendiente"

def registrar_gasto(anio, mes, dia, descripcion, monto, categoria, description_general):
    """Valida y guarda. True si Prolog lo aceptó; False si lo rechazó (no toca nada)."""
    args =" %d, %d, %s, %d, %s" % (anio, mes, dia, cadena(descripcion), monto, atomo(categoria))
    if consultar_una("valid_expenses(%s)" % args) is None:
        return False 
    goal = "create_expenses(%d, %d, %s, %s, %s, %s)" % ( anio, mes, dia, cadena(descripcion), repr(monto), atomo(categoria), cadena(description_general))
    return consultar_una(goal) is not None

def registrar_ingresos(anio, mes, dia, descripcion, monto, tipo):
    """True si Prolog lo acepto (paso la validacion) , False si lo rechazo"""
    args =" %d, %d, %s, %d, %s" % (anio, mes, dia, cadena(descripcion), monto, tipo)
    if consultar_una("valid_incomes(%s)" % args) is None:
        return False 
    goal = "create_incomes(%d, %d, %s, %s, %s)" % ( anio, mes, dia, cadena(descripcion), repr(monto), atomo(tipo))
    return consultar_una(goal) is not None
