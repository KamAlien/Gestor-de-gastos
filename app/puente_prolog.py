from pathlib import Path
import json
import janus_swi as janus
import re
import unicodedata

RAIZ = Path(__file__).resolve().parent.parent
Archivo_prolog = RAIZ /"prolog" / "main.pl"

_cargado = False

PALABRAS_VACIAS = {
    "me", "mi", "mis", "tu", "tus", "su", "sus", "el", "la", "los", "las", "un", "una", "unos", "unas",
    "de", "del", "al", "en", "y", "o", "u", "con", "sin", "por", "para", "que", "se", "lo", "le", "les",
    "nos", "te", "fui", "fue", "voy", "van", "ido", "hoy", "ayer", "mas", "muy", "pero", "como", "cuando",
    "compre", "pague", "gaste", "comi", "tome", "saque", "puse", "hice", "dia", "hubo", "tuve", "tengo",
}

ARCHIVOS_DATOS = ARCHIVOS_DATOS = [
    ("categories.pl", "Categorías", ["categories(_, _, _)"]),
    ("expenses.pl", "Gastos", ["expenses(_, _, _, _, _, _, _)"]),
    ("incomes.pl", "Ingresos", ["incomes(_, _, _, _, _, _)"]),
    ("savings_accounts.pl", "Cuentas de ahorro", ["savings_account(_, _, _, _)"]),
    ("savings_percents.pl", "Historial de porcentajes", ["savings_account_percent(_, _, _, _, _, _)"]),
    ("transfers.pl", "Transferencias", ["transfer_money(_, _, _, _, _, _, _, _)"]),
    ("savings_adjustments.pl", "Ajustes de ahorro", ["savings_adjustments(_, _, _, _)"]),
    ("classification.pl", "Reglas del clasificador", ["text_rule(W, C), \\+ learned_rule(W, C, _, _, _)",
                                                       "context_exception(_, _, _)",
                                                       "general_description_category(_, _)"]),
    ("learned_rules.pl", "Reglas aprendidas", ["learned_rule(_, _, _, _, _)"]),
    ("user.pl", "Usuario", ["user(_, _, _)"]),
]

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
    return "'" + str(texto).replace("\\", "\\\\").replace("'", "\\'") + "'"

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

def gasto_por_categoria(categoria, anio, mes):
    r = consultar_una("total_gasto_por_categoria(%s, %d, %d, T)" % (atomo(categoria), anio, mes))
    return r["T"] if r else 0

def informe_mes(anio, mes):
    """Todo lo que necesita la pantalla Resumen en un solo diccionario"""
    return {
        "ingresos": total_ingresos(anio, mes),
        "gastos": total_gastos(anio, mes),
        "ahorro": ahorro_del_mes(anio, mes),
        "por_categoria": {c: gasto_por_categoria(c, anio, mes) for c in categorias_gasto()}
            }


def comparar(anio, mes):
    """Diferencias con el mes anterior (+ mensaje de Prolog)."""
    salida = {}
    for clave, pred in (("gastos", "compare_expenses"), ("ingresos", "compare_income"), ("ahorro", "compare_savings")):
        r = consultar_una("%s(%d, %d, R, M)" % (pred, anio, mes))
        salida[clave] = {"diferencia": r["R"], "mensaje": r["M"]} if r else None
    return salida

def categorias_gasto():
    """Categorías que Prolog acepta para un gasto (las mismas que valida valid_expenses)."""
    return [r["C"] for r in consultar_todas("expenses_type(C)")]

def tipo_ingreso():
    return [r["T"] for r in consultar_todas("income_type(T)")]


def clasificar(descripcion, descripcion_general):
    """Categoría que sugiere el clasificador, o 'pendiente' si no está seguro."""
    r = consultar_una("suggest_category(%s, %s, C)" % (cadena(descripcion), cadena(descripcion_general)))
    return r["C"] if r else "pendiente"

def registrar_gasto(anio, mes, dia, descripcion, monto, categoria, description_general):
    """Valida y guarda. True si Prolog lo aceptó; False si lo rechazó (no toca nada)."""
    goal = "register_expenses(%d, %d, %d, %s, %d, %s, %s)" % ( anio, mes, dia, cadena(descripcion), monto, atomo(categoria), cadena(description_general))
    return consultar_una(goal) is not None

def registrar_ingresos(anio, mes, dia, descripcion, monto, tipo):
    """True si Prolog lo acepto (paso la validacion) , False si lo rechazo"""
    goal = "register_incomes(%d, %d, %d, %s, %d, %s)" % ( anio, mes, dia, cadena(descripcion), monto, atomo(tipo))
    return consultar_una(goal) is not None

def obtener_usuario():
    """(nombre, edad, correo) o None si todavia no hay usuario."""
    r = consultar_una("user(N, A, E)")
    return (r["N"], r["A"], r["E"]) if r else None

def guardar_usuario(nombre, edad, correo):
    """Crea el usuario si no existe; si existe, lo actualiza. True si Prolog lo aceptó."""
    op = "update_user" if obtener_usuario() else "create_user"
    return consultar_una("%s(%s, %d, %s)" % (op, cadena(nombre), edad, cadena(correo))) is not None

def metas_categorias():
    """{categoria: porcentaje meta} desde categories/3 (necesidad: 50, deseo: 30, ahorro: 20, ...)."""
    return {r["C"]: r["P"] for r in consultar_todas("categories(C, _, P)")}

def porcentaje_categoria(categoria, anio, mes):
    """% del ingreso que se gastó en esa categoría (0 si no hay ingresos)."""
    r = consultar_una("porcentaje_gasto_por_categoria(%s, %d, %d, P)" % (atomo(categoria), anio, mes))
    return r["P"] if r else 0

def porcentaje_gasto_total(anio, mes):
    r = consultar_una("porcentaje_gasto_total(%d, %d, P)" % (anio, mes))
    return r["P"] if r else 0

def porcentaje_ahorro(anio, mes):
    r = consultar_una("porcentaje_ahorro(%d, %d, P)" % (anio, mes))
    return r["P"] if r else 0

def gastos_del_mes(anio, mes):
    """Lista de gastos del mes (el más reciente primero). Cada uno es un dict."""
    filas = consultar_todas("expenses(%d, %d, D, Desc, A, C, G)" % (anio, mes))
    gastos = [{"anio": anio, "mes": mes, "dia": f["D"], "descripcion": f["Desc"], "monto": f["A"], "categoria": f["C"], "general": f["G"]} for f in filas]

    return sorted(gastos, key= lambda g: g["dia"], reverse=True)

def eliminar_gasto(g):
    """Borra un gasto (el dict que devuelve gastos_del_mes). True si existía."""
    goal = "delete_expenses(%d, %d, %d, %s, %d, %s, %s)" % (g["anio"], g["mes"], g["dia"], cadena(g["descripcion"]), g["monto"], atomo(g["categoria"]), cadena(g["general"]))
    return consultar_una(goal) is not None

def todas_las_categorias():
    """Todas las categorías que existen ahora mismo (las que creó el usuario también), incluidas ahorro y pendiente."""
    return [r["C"] for r in consultar_todas("categories(C, _, _)")]

def numero_ingresos(anio, mes):
    return len(consultar_todas("incomes(%d, %d, _, _, _, _)" % (anio, mes)))

def numero_gastos(anio, mes):
    return len(consultar_todas("expenses(%d, %d, _, _, _, _, _)" % (anio, mes)))

def gastos_pendientes(anio, mes):
    """Cuántos gastos del mes quedaron sin clasificar."""
    return len(consultar_todas("expenses(%d, %d, _, _, _, pendiente, _)" % (anio, mes)))

def ultimos_gastos(n=5):
    """Los n gastos más recientes de cualquier mes."""
    filas = consultar_todas("expenses(Y, M, D, Desc, A, C, G)")
    filas.sort(key=lambda f: (f["Y"], f["M"], f["D"]), reverse=True)
    return [{"anio": f["Y"], "mes": f["M"], "dia": f["D"], "descripcion": f["Desc"], "monto": f["A"], "categoria": f["C"], "general": f["G"]} for f in filas[:n]]

def cuentas_ahorro(anio, mes):
    """Saldo de cada cuenta de ahorro hasta ese mes: [{'nombre', 'saldo'}]."""
    cuentas = []
    for c in consultar_todas("savings_account(C, S, _, _)"):
        r = consultar_una("savings_account_balance(%s, %s, %d, %d, B)" % (atomo(c["C"]), cadena(c["S"]), anio, mes))
        nombre = "Ahorro global" if c["C"] == "global" else "%s · %s" % (str(c["C"]).capitalize(), c["S"])
        cuentas.append({"nombre": nombre, "saldo": r["B"] if r else 0})
    return cuentas

def ahorro_acumulado(anio, mes):
    return sum(c["saldo"] for c in cuentas_ahorro(anio, mes))

def ingresos_del_mes(anio, mes):
    """Lista de ingresos del mes (el más reciente primero). Cada uno es un dict."""
    filas = consultar_todas("incomes(%d, %d, D, Desc, A, T)" % (anio, mes))
    ingresos = [{"anio": anio, "mes": mes, "dia": f["D"], "descripcion": f["Desc"], "monto": f["A"], "tipo": f["T"]} for f in filas]
    return sorted(ingresos, key=lambda i :i["dia"], reverse=True)

def eliminar_ingreso(i):
    """Borra un ingreso (el dict que devuelve ingresos_del_mes). True si existía."""
    goal = "delete_income(%d, %d, %d, %s, %d, %s)" % (i["anio"], i["mes"], i["dia"], cadena(i["descripcion"]), i["monto"], atomo(i["tipo"]))
    return consultar_una(goal) is not None

def alertas(anio, mes, tipos = None):
    filas = consultar_todas("alert(%d, %d, N, _C0, M), term_to_atom(_C0, C)" % (anio, mes))
    orden = {"error": 0, "warn": 1}
    avisos = [{"nivel": str(f["N"]), "codigo": str(f["C"]), "mensaje": f["M"]} for f in filas]
    if tipos:
        avisos = [a for a in avisos if a["codigo"].split("(")[0] in tipos]
    return sorted(avisos, key=lambda a: orden.get(a["nivel"], 2))

def categorias_detalle():
    """[{'nombre', 'descripcion', 'porcentaje'}] de todas las categorías (sin repetir nombres)."""
    vistas, salida = set(), []
    for r in consultar_todas("categories(C, D, P)"):
        nombre = str(r["C"])
        if nombre in vistas:
            continue
        vistas.add(nombre)
        salida.append({"nombre": nombre, "descripcion": str(r["D"]), "porcentaje": r["P"]})
    return salida

def usos_categoria(nombre):
    gastos = len(consultar_todas("expenses(_, _, _, _, _, %s, _)" % atomo(nombre)))
    cuentas = len(consultar_todas("savings_account(%s, _, _, _)" % atomo(nombre)))
    return {"gastos": gastos, "cuentas": cuentas}

def crear_categoria(nombre, descripcion):
    return consultar_una("register_categories(%s, %s)" % (atomo(nombre), cadena(descripcion))) is not None

def renombrar_categoria(viejo, nuevo, descripcion):
    return consultar_una("update_categories(%s, %s, %s)" % (atomo(viejo), atomo(nuevo), cadena(descripcion))) is not None

def eliminar_categoria(nombre):
    return consultar_una("delete_categories(%s)" % atomo(nombre)) is not None

def cambiar_porcentajes(cambios):
    lista = ", ".join("%s-%g" % (atomo(c), float(p)) for c, p in cambios.items())
    return consultar_una("change_percents_categories([%s])" % lista) is not None

def _sin_tildes(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")

def palabras_de(texto):
    """Palabras de una descripción que sirven como regla (minúsculas, sin repetir, mínimo 2 letras)."""
    vistas = []
    for p in re.findall(r"[^\W\d_]{3,}", str(texto).lower()):
        if _sin_tildes(p) in PALABRAS_VACIAS or p in vistas:
            continue
        vistas.append(p)
    return vistas

def reglas_clasificador():
    salida = []
    aprendidas = consultar_todas("learned_rule(W, C, Y, M, D)")
    for r in sorted(aprendidas, key=lambda r:(r["Y"], r["M"], r["D"]), reverse=True):
        salida.append({"palabra": str(r["W"]), "categoria": str(r["C"]), "origen": "aprendida", "fecha": "%02d/%02d/%d" % (r["D"], r["M"], r["Y"])})
    vistas = set()
    for r in consultar_todas("classification_rule(W, C, base)"):
        clave = (str(r["W"]), str(r["C"]))
        if clave in vistas:
            continue
        vistas.add(clave)
        salida.append({"palabra": clave[0], "categoria": clave[1], "origen":"base", "fecha":""})
    return salida

def aprender_regla(palabra, categoria, anio, mes, dia):
    goal = "learn_rule(%s, %s, %d, %d, %d)" % (cadena(palabra), atomo(categoria), anio, mes, dia)
    return consultar_una(goal) is not None

def olvidar_regla(palabra, categoria):
    return consultar_una("forget_rule(%s, %s)" % (cadena(palabra), atomo(categoria))) is not None

def _nombre_cuenta(cat, sub):
    return "Cuenta global" if str(cat) == "global" else "%s · %s" %(cat, sub)

def cuentas_ahorro_detalle(anio, mes):
    cuentas = []
    for c in consultar_todas("savings_account(C, S, D, P)"):
        r = consultar_una("savings_account_balance(%s, %s, %d, %d, B)" % (atomo(c["C"]), cadena(c["S"]), anio, mes))
        cuentas.append({"cat": str(c["C"]), "sub": str(c["S"]), "nombre": _nombre_cuenta(c["C"], c["S"]), "descripcion": str(c["D"]), "porcentaje": c["P"], "saldo": r["B"] if r else 0,
                        "global": str(c["C"]) == "global"})
    return sorted(cuentas, key = lambda c : (not c["global"], c["nombre"]))

def historial_saldos(anio, mes, cuantos = 6):
    meses = []
    a, m = anio, mes
    for _ in range(cuantos):
        meses.append((a, m))
        m -=1
        if m == 0:
            a, m = a - 1, 12
    filas = []
    for a, m in reversed(meses):
        for c in cuentas_ahorro_detalle(a, m):
            filas.append({"mes": "%02d/%d" % (m, a), "cuenta": c["nombre"], "saldo": c["saldo"]})
    return filas

def movimientos_ahorro():
    mov = []
    for t in consultar_todas("transfer_money(Y, M, D, CO, SO, CD, SD, A)"):
        mov.append({"tipo": "Transferencia", "fecha": (t["Y"], t["M"], t["D"]), "monto": t["A"],
                    "detalle": "%s → %s" % (_nombre_cuenta(t["CO"], t["SO"]), _nombre_cuenta(t["CD"], t["SD"]))})
    for a in consultar_todas("savings_adjustments(Y, M, D, A)"):
        mov.append({"tipo": "Ajuste", "fecha": (a["Y"], a["M"], a["D"]), "monto": a["A"], "detalle": "Ajuste manual"})
    por_fecha = {}
    for p in consultar_todas("savings_account_percent(Y, M, D, C, S, P)"):
        por_fecha.setdefault((p["Y"], p["M"], p["D"]), []).append("%s %g%%" % (_nombre_cuenta(p["C"], p["S"]), p["P"]))
    for fecha, partes in por_fecha.items():
        mov.append({"tipo": "Porcentajes", "fecha": fecha, "monto":None, "detalle": " · ".join(partes)})
    return sorted(mov, key=lambda x: x["fecha"], reverse=True)

def crear_cuenta_ahorro(anio, mes, dia, categoria, nombre, descripcion, porcentaje):
    goal = "register_saving_account(%d, %d, %d, %s, %s, %s, %g)" % (anio, mes, dia, atomo(categoria), cadena(nombre), cadena(descripcion), float(porcentaje))
    return consultar_una(goal) is not None

def eliminar_cuenta_ahorro(anio, mes, dia, categoria, nombre):
    goal = "delete_saving_account(%d, %d, %d, %s, %s)" % (anio, mes, dia, atomo(categoria), cadena(nombre))
    return consultar_una(goal) is not None

def transferir_dinero(anio, mes, dia, origen , destino, monto):
    goal = "create_transfer(%d, %d, %d, %s, %s, %s, %s, %g)" % (anio, mes, dia, atomo(origen[0]), cadena(origen[1]), atomo(destino[0]), cadena(destino[1]), float(monto))
    return consultar_una(goal) is not None

def ajustar_ahorro(anio, mes, dia, monto):
    return consultar_una("register_change_saving(%d, %d, %d, %s)" % (anio, mes, dia, monto)) is not None

def eliminar_ajuste_ahorro(anio, mes, dia, monto):
    return consultar_una("delete_change(%d, %d, %d, %s)" % (anio, mes, dia, monto)) is not None

def estado_datos():
    salida = []
    for archivo, que, goals in ARCHIVOS_DATOS:
        filas = sum(len(consultar_todas(g)) for g in goals)
        salida.append({"archivo": archivo, "que": que, "filas": filas, "guardado": (RAIZ/"data"/archivo).exists()})
    return salida

def _prioridades_prolog(prioridades):
    return "[" + "," .join("%s-%s" % (atomo(c), repr(float(p))) for c, p in prioridades) + "]"

def duracion_en_meses(anios, meses):
    r = consultar_una("plan_duration_months(%d, %d, Total)" % (anios, meses))
    return r["Total"] if r else None

def plan_valido(meta, meses, prioridades):
    goal = "valid_savings_plan(%s, %d, %s)" % (repr(float(meta)), meses, _prioridades_prolog(prioridades))
    return consultar_una(goal) is not None

def plan_ahorro(anio, mes, meta, meses, prioridades):
    args = "%d, %d, %s, %d, %s" % (anio, mes, repr(float(meta)), meses, _prioridades_prolog(prioridades))
    r = consultar_una("savings_plan(%s, Needed, Average, Gap, Remaining, Status, Extra)" % args)
    if r is None:
        return None
    base = consultar_una("savings_plan_window_size(%d, %d, Size)" % (anio, mes))
    recortes = []
    for f in consultar_todas("savings_plan_cut(%s, Cat, Spent, Cut, Available)" % args):
        recortes.append({"categoria": str(f["Cat"]), "gasto": f["Spent"], "recorte": f["Cut"], "maximo": f["Available"], "nuevo": f["Spent"] - f["Cut"]})
    return {"necesario": r["Needed"], "promedio": r["Average"], "brecha": r["Gap"], "falta": r["Remaining"], "estado": str(r["Status"]), "extra": r["Extra"], "meses_base": base["Size"] if base else 0,
            "recortes": recortes}

def resumen_por_mes(anio, mes, cuantos = 12):
    meses = []
    a, m = anio, mes
    for _ in range(cuantos):
        meses.append((a, m))
        m -= 1
        if m == 0:
            a, m = a - 1, 12
    return [{"anio": a, "mes": m , "ingresos": total_ingresos(a, m), "gastos": total_gastos(a, m), "ahorro": ahorro_del_mes(a, m)}
            for a, m in reversed(meses)]

def gasto_por_dia(anio, mes):
    por_dia = {}
    for g in gastos_del_mes(anio, mes):
        por_dia[g["dia"]] = por_dia.get(g["dia"], 0) + g["monto"]
    return por_dia