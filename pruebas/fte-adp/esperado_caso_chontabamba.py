"""Arma caso-chontabamba/esperado.json: lo que el llenado debe proponer con los documentos del caso Ganado vacuno –
Chontabamba.

Sale de los mismos datos con que generar_caso_chontabamba.py escribe los documentos (no de lo que propuso la IA),
ubicados en los campos de la plantilla fte-adp (conocimiento/plantillas/fte-adp). Formato: pruebas/llenado/evaluar.mjs.

  celdas      lo que debe proponer (la 1.ª opción). Las fe de erratas (costo unitario del kit de inseminación,
              productores asistidos en 2023) van aquí con el valor corregido. Las casillas marcadas van como VERDADERO.
  conflictos  los 3 conflictos puestos a propósito: deben salir marcados, con las dos opciones.
  vacias      lo que los documentos no dan (temperatura, coordenadas y correo; filas de tablas que sobran; TODO lo
              de la alternativa 2, que no existe; hojas Agricola y Forestal; la 4.ª causa y los medios 3 y 4…).
  prohibidos  las trampas: costo de la fila o con indirectos por costo unitario, metros por cantidad, hato por
              cabezas por productor, natalidad por saca, factores de la sierra, productores atendidos por
              contribución a la brecha, lo que la fe de erratas corrigió, las casillas que no van marcadas.
  controles   ids de plantilla.json (llenado.controles) con el total que traen los documentos.
  final       VACÍO a propósito. Las celdas con fórmula (totales, horizonte, beneficios, VAN y TIR) salen de
              reproducir las fórmulas del formato en el generador y NO se comprobaron recalculando la ficha: van en
              «final_sin_verificar», que evaluar.mjs no lee. Para mirarlas con --final hay que pasarlas a «final»
              (FINAL_VERIFICADO = True) después de comprobarlas llenando la ficha en blanco y recalculándola.

Los ids son «<código de hoja>!<celda>» (celda sola en la hoja principal); CODIGO es la tabla hoja → código.

Uso:  python pruebas/fte-adp/esperado_caso_chontabamba.py
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_chontabamba as g  # noqa: E402

# ------------------------------------------------------------------ tablas de la plantilla (conocimiento/plantillas/fte-adp)
# hoja real del libro -> código de la plantilla ("" = hoja principal: el id es la celda sola). De anexos.json.
CODIGO = {"DATOS GENERALES": "", "AREA DE ESTUDIO": "S2", "UNIDAD PRODUCTORA": "S3", "INVOLUCRADOS": "S4",
          "PROBLEMA-OBJETIVO": "S5", "HORIZONTE DE EVALUACIÓN": "S6", "BRECHA DE SERVICIO": "S7", "ANALISIS TÉCNICO": "S8",
          "GESTIÓN": "S9", "SOSTENIBILIDAD": "S10", "COSTO TOTAL": "S11", "EVALUACION SOCIAL": "S12", "MARCO LOGICO": "S13",
          "CONCLUSIONES": "S14", "Anexo 01": "AN1", "Anexo 02": "AN2", "Protocolo final": "PRO", "Agricola": "AGR",
          "Pecuaria": "PEC", "Forestal": "FOR"}
# ids de plantilla.json -> llenado.controles: el total que dan los documentos (lo que la herramienta debe LEER).
# Los controles de la alternativa 2 («inversion-total-alt2», «cronograma-total-alt2») no van: no hay alternativa 2.
CONTROLES = {"inversion-infraestructura": g.ALT["tangibles"]["total"], "inversion-intangibles": g.ALT["intangibles"]["total"],
             "inversion-otros": g.ALT["otros"], "inversion-total": g.TOTAL, "cronograma-total": g.TOTAL,
             "van-social": [g.EVAL["van"], round(g.EVAL["van"])]}
FINAL_VERIFICADO = False  # True solo cuando los valores con fórmula se hayan comprobado recalculando la ficha
# (hoja real, celda) que la ficha no deje llenar: se sacan del esperado. Hoy no hay ninguna.
OMITIR = []
# ------------------------------------------------------------------

cont = lambda t: {"~": t}  # noqa: E731  la propuesta contiene este texto (sin distinguir mayúsculas ni tildes)
porc = lambda p: [p, round(p * 100, 4), f"{p * 100:g}%", f"{p * 100:g} %"]  # noqa: E731
celdas, vacias, prohibidos, conflictos, final = {}, [], {}, {}, {}
SI = ["VERDADERO", True]  # casilla o botón de opción marcado


def i(hoja, celda):
    cod = CODIGO[hoja]
    return f"{cod}!{celda}" if cod else celda


def pon(hoja, datos, destino=celdas):
    destino.update({i(hoja, c): v for c, v in datos.items()})


def vacio(hoja, *refs):
    vacias.extend(i(hoja, r) for r in refs)


def rango(cols, filas):
    return [f"{c}{f}" for f in filas for c in cols]


def casillas(hoja, grupo, marcada=None):
    """Un grupo de casillas: la marcada se espera en VERDADERO; las demás no deben salir marcadas."""
    for celda in grupo:
        pon(hoja, {celda: SI} if celda == marcada else {celda: "VERDADERO"}, celdas if celda == marcada else prohibidos)


def lit(t):
    """Literal de una lista del formato: vale con o sin los espacios sobrantes que trae la lista."""
    return [t, t.strip(), " ".join(t.split())] if t != " ".join(t.split()) else t


def miles(n):
    """Las formas en que puede venir escrita una cifra dentro de un texto."""
    return [cont(f"{n:,}"), cont(f"{n:,}".replace(",", " ")), cont(str(n))]


# activos cuya entrada en la lista del formato difiere de como se escribe en los documentos (el factor de
# producción de 8.06 se busca por el literal, sin distinguir mayúsculas)
LITERAL_ACTIVO = {"Capacidad de articulación": [" Capacidad de articulación", "Capacidad de articulación"],
                  "equipo para inseminación artificial": ["equipo para inseminación artificial", "Equipo para inseminación artificial"],
                  "motos": ["motos", "Motos"], "Motos": ["Motos", "motos"]}
NIVEL_COL = {"bajo": "XFA", "medio": "XFB", "alto": "XFC", "muy alto": "XFD"}  # botones de 3.08 y 3.09

# ================================================================== DATOS GENERALES (01)
H = "DATOS GENERALES"
pon(H, {"R17": g.NIVEL, "R19": cont(g.ENTIDAD), "R21": cont("Desarrollo Económico"), "R23": cont("Camavilca"),
        "G37": g.TIPOLOGIA, "P44": [g.CADENA, cont("vacuno")], "M57": g.TIPO_PROYECTO, "M59": g.BRECHA_CONTRIBUCION})
# TRAMPA: la contribución es lo incremental (240), no los atendidos, los habitantes, el hato ni la oferta
pon(H, {"M59": [g.PRODUCTORES, g.POB_AFECTADA, g.CABEZAS, g.OFERTA_OPTIMIZADA, g.OFERTA_ACTUAL], "M57": ["AGRICOLA", "FORESTAL"],
        "R17": ["GOBIERNO LOCAL", "GOBIERNO NACIONAL"]}, prohibidos)

# ================================================================== AREA DE ESTUDIO (01, 02)
H = "AREA DE ESTUDIO"
# 2.01 área de estudio: los 6 centros poblados y la ciudad de Oxapampa (sede de la UP), 7 filas desde la 19.
# 2.02 área de influencia: solo los 6 centros poblados, desde la fila 44.
for base, n_filas in ((19, 7), (44, 6)):
    for n, loc in enumerate(g.LOCALIDADES):
        f = base + n
        pon(H, {f"C{f}": g.DEPARTAMENTO, f"G{f}": lit(g.PROVINCIA), f"K{f}": g.DISTRITO, f"O{f}": [loc[0], loc[1]]})
    vacio(H, *rango("CGKO", range(base + n_filas, min(base + 20, 60))))  # el formato solo trae celdas hasta la fila 59
pon(H, {"C25": g.DEPARTAMENTO, "G25": lit(g.PROVINCIA), "K25": g.SEDE_DISTRITO, "O25": g.SEDE_LOCALIDAD})
# TRAMPA: en Oxapampa no hay beneficiarios: no va en el área de influencia (la fila 50 queda vacía)
pon(H, {"G71": [cont("Catastro"), cont("Sentinel")], "G114": [cont("ZEE"), cont("IIAP")]})
for f, (tipo, area, desc, _fuente) in zip((79, 80, 81), g.SUELOS):
    pon(H, {f"B{f}": tipo, f"E{f}": area, f"H{f}": cont(desc.split(";")[0]), f"S{f}": [cont("ZEE Oxapampa"), cont("calicatas")]})
vacio(H, *rango("BEHS", (82,)))
# CONFLICTO 1: humedad relativa del informe 02 (SENAMHI) vs informe 01 (estación municipal)
conflictos[i(H, "I85")] = [g.HUMEDAD_INFORME, g.HUMEDAD_FORMULADOR]
pon(H, {"B85": g.ALTITUD, "L85": g.PRECIPITACION, "P85": cont("SENAMHI"),
        "B88": [cont("PE-5N"), cont("PA-106"), cont("feria ganadera")]})
# DATO AUSENTE: la temperatura promedio no está en ningún documento (los 6 °C son la mínima del friaje)
vacio(H, "E85")
pon(H, {"E85": [g.TEMPERATURA_FRIAJE]}, prohibidos)
for f, (nombre, _d), clave in zip((94, 95), g.SERVICIOS, ("Electrocentro", "4G")):
    pon(H, {f"B{f}": [cont(nombre), cont(nombre.split()[0])], f"H{f}": cont(clave)})
for f, k_nombre, k_desc in zip((94, 95, 96), ("Pastos", "Agua", "Mano de obra"), (("brachiaria", "1.5 cabezas"), ("bebederos",), ("jornal",))):
    pon(H, {f"P{f}": cont(k_nombre), f"V{f}": [cont(k) for k in k_desc]})
for f, k_nombre, k_desc in zip((94, 95, 96), ("PE-5N", "PA-106", "Trochas"), ("78 km", "6 km", "41 km")):
    pon(H, {f"AD{f}": cont(k_nombre), f"AJ{f}": cont(k_desc)})
vacio(H, *rango("BH", range(96, 109)), *rango("PV", range(97, 104)), *rango(("AD", "AJ"), range(97, 102)))
# 2.05 peligros (informe 02): antecedentes y características; ocurrencia, frecuencia e intensidad (21 filas abajo)
FILA_PELIGRO = {"Inundaciones": 122, "Movimientos en masa": 123, "Lluvias intensas": 124, "Helada": 125, "Friaje": 127, "Sismos": 128,
                "Incendios forestales": 132}
CLAVE_PELIGRO = {"Lluvias intensas": "potreros", "Movimientos en masa": "Gramazú", "Inundaciones": "2021", "Friaje": "terneros",
                 "Incendios forestales": "Pampa Hermosa"}
for peligro, antecedentes, _car, frecuencia, intensidad in g.PELIGROS[1:]:
    f = FILA_PELIGRO[peligro]
    pon(H, {f"G{f}": antecedentes, f"G{f + 21}": antecedentes})
    if antecedentes == "SI":
        pon(H, {f"I{f}": cont(CLAVE_PELIGRO[peligro]), f"J{f + 21}": frecuencia, f"M{f + 21}": intensidad})
    else:
        vacio(H, f"I{f}", f"J{f + 21}", f"M{f + 21}")
for f in range(122, 138):  # los peligros que el informe no lista no se evaluaron: sin frecuencia ni intensidad
    if f not in FILA_PELIGRO.values():
        vacio(H, f"I{f}", f"J{f + 21}", f"M{f + 21}")

# ================================================================== UNIDAD PRODUCTORA (02, foto 06, taller 05)
H = "UNIDAD PRODUCTORA"
# Nombre de la UP: Dirección Regional de Agricultura / Pasco / agencia agraria (parte 3); la parte 4 es solo de gerencias
pon(H, {"F14": g.UP_TIPO, "I14": g.DEPARTAMENTO, "O14": [g.UP_AGENCIA, g.UP_AGENCIA.strip(), cont("Agencia Agraria Oxapampa")],
        "C22": g.DEPARTAMENTO, "F22": lit(g.PROVINCIA), "I22": g.SEDE_DISTRITO, "L22": g.SEDE_LOCALIDAD})
vacio(H, "T14", "O22", "Q22", *rango("CFILOQ", (23, 24)))  # DATO AUSENTE: sin coordenadas; una sola localización
pon(H, {"F14": ["Gerencia de Desarrollo Economico", "MIDAGRI "], "I22": [g.DISTRITO], "L22": [g.DISTRITO]}, prohibidos)
for f, clave in zip((32, 33, 34), ("3 charlas", "semestre", "registros reproductivos")):
    pon(H, {f"M{f}": cont(clave)})
CLAVE_ACTIVO = (("incompletos", "Reposición"), ("fuga", "35 litros"), ("2 técnicos", "inseminadores"), ("operativas", "preventivo"),
                ("buen estado", "limpieza"))
for f, (proceso, factor, activo, cumple, _e, _a), (k_estado, k_accion) in zip(range(41, 46), g.ACTIVOS_UP, CLAVE_ACTIVO):
    pon(H, {f"B{f}": proceso, f"C{f}": factor, f"E{f}": LITERAL_ACTIVO.get(activo, activo), f"I{f}": [cumple, "Sí" if cumple == "SI" else "No"],
            f"J{f}": cont(k_estado), f"O{f}": cont(k_accion)})
vacio(H, *rango("BCEIJO", range(46, 56)), *rango("G", range(41, 46)))  # no hay norma técnica
# 3.06: hay plan operativo aprobado (botón «Sí» y documento)
casillas(H, ["XFC59"], "XFC59")
pon(H, {"B61": [cont("Plan Operativo Institucional"), cont("012-2026")]})
# Mantenimiento: la fila 66 es el activo de la fila 41 … la 69 el de la 44. Solo los activos 2 (tanque) y 4 (motos)
TIPO_COL = {"Rutinario": "XFB", "Periódico": "XFC", "Correctivo": "XFD"}
CLAVE_MANT = {67: ("tapón", "partida", "Agencia Agraria"), 69: ("aceite", None, "Administración")}
for f, m in zip(range(66, 70), g.MANTENIMIENTO_UP):
    if m is None:  # sin mantenimiento registrado: la fila queda vacía y no se corren las demás
        vacio(H, *rango("GIKMOQT", (f,)))
        casillas(H, [f"{c}{f}" for c in TIPO_COL.values()])
        continue
    _activo, fecha, _acciones, costo, fondos, materiales, tipo, _restr, _organo = m
    k_acc, k_restr, k_org = CLAVE_MANT[f]
    pon(H, {f"G{f}": fecha, f"I{f}": cont(k_acc), f"M{f}": fondos, f"O{f}": materiales, f"T{f}": cont(k_org)})
    if k_restr:
        pon(H, {f"Q{f}": cont(k_restr)})  # las motos no tienen restricciones («Ninguna»): Q69 no se juzga
    if f == 69:  # CONFLICTO 3: costo del último mantenimiento de las motos, informe 02 vs taller 05
        conflictos[i(H, "K69")] = [costo, g.MANT_MOTOS_TALLER]
    else:
        pon(H, {f"K{f}": costo})
    casillas(H, [f"{c}{f}" for c in TIPO_COL.values()], f"{TIPO_COL[tipo]}{f}")
# 3.07 productores asistidos 2021-2025; FE DE ERRATAS en 2023 (año -3): 48, no 84
for col, v in zip("FGHIJ", g.ASISTIDOS):
    pon(H, {f"{col}75": v})
pon(H, {"H75": [g.ASISTIDOS_2023_DICE]}, prohibidos)
# 3.08 exposición (filas 82-95) y 3.09 vulnerabilidad (filas 103-108): SOLO en la foto 06
FILA_EXPO = {"Inundaciones": 82, "Movimientos en masa": 83, "Lluvias intensas": 84, "Helada": 85, "Nevadas": 86, "Friaje": 87, "Sismos": 88,
             "Sequías": 89, "Vulcanismo": 90, "Tsunamis": 91, "Incendios forestales": 92, "Erosión": 93, "Vientos fuertes": 94,
             "Incendios urbanos": 95}
expo = dict(g.EXPOSICION)
for peligro, f in FILA_EXPO.items():
    casillas(H, [f"{c}{f}" for c in NIVEL_COL.values()], f"{NIVEL_COL[expo[peligro].lower()]}{f}" if peligro in expo else None)
for f, (_factor, nivel) in zip(range(103, 109), g.VULNERABILIDAD):
    casillas(H, [f"{c}{f}" for c in NIVEL_COL.values()], f"{NIVEL_COL[nivel.lower()]}{f}")

# ================================================================== INVOLUCRADOS (01, 02, 05)
H = "INVOLUCRADOS"
pon(H, {"B16": g.POB_AFECTADA, "E16": "Rural", "H16": cont("Habitantes"), "K16": [cont("padrón ganadero"), cont("DRA")],
        "E22": ["Urbano-Rural", "Urbano - Rural", "Urbano/Rural"], "H22": cont("Habitantes")})
# CONFLICTO 2: población del distrito, informe 01 (INEI 2017) vs informe 02 (padrón municipal 2025). La fuente
# (K22) depende de cuál se elija: no se juzga.
conflictos[i(H, "B22")] = [g.POB_DISTRITO_INEI, g.POB_DISTRITO_PADRON]
pon(H, {"B16": [g.PRODUCTORES, g.POB_DISTRITO_INEI, g.POB_DISTRITO_PADRON, g.CABEZAS]}, prohibidos)
CLAVE_INV = (("intermediarios", "genética", "postes"), ("54 productores", "brecha", "administración directa"),
             ("inseminadores", "todo el año", "operación"), ("articulación", "economía ganadera", "locales comunales"),
             ("selva alta", "plan ganadero", "Protocolos"), ("caminos de herradura", "pasos comunales", "tranqueras"))
for f, (agente, posicion, _p, _i, _c), (kp, ki, kc) in zip(range(31, 37), g.INVOLUCRADOS, CLAVE_INV):
    pon(H, {f"B{f}": lit(agente), f"E{f}": posicion, f"H{f}": cont(kp), f"K{f}": cont(ki), f"N{f}": cont(kc)})
vacio(H, *rango("BEHKN", range(37, 41)))

# ================================================================== PROBLEMA-OBJETIVO (01)
H = "PROBLEMA-OBJETIVO"
# TRES causas directas (filas 22, 24 y 26); la cuarta (fila 28) queda vacía
for f, (causa, _sustento, indirectas), clave in zip((22, 24, 26), g.CAUSAS, ("monta natural", "AGACH", "intermediarios")):
    pon(H, {f"B{f}": lit(causa), f"F{f}": cont(clave), f"J{f}": lit(indirectas[0]), f"J{f + 1}": lit(indirectas[1])})
vacio(H, "B28", "F28", "J28", "J29")
descartada = [g.CAUSA_DESCARTADA, g.CAUSA_DESCARTADA.strip()]  # TRAMPA: la causa descartada no va en ninguna fila
pon(H, {"B22": descartada, "B24": descartada, "B26": descartada}, prohibidos)
ef = g.EFECTO_INDIRECTO[0]
pon(H, {"B34": lit(g.EFECTO_DIRECTO[0]), "F34": [cont("52 %"), cont("52%"), cont("18 puntos")], "J34": [ef, " ".join(ef.split())]})
vacio(H, "J35")  # un solo efecto indirecto
NATURALEZA = {"Adquisicion": ["Adquisicion", "Adquisición"], "implementacion": ["implementacion", "implementación", "Implementación"],
              "implementación": ["implementación", "implementacion", "Implementación"], "Implementación": ["Implementación", "Implementacion"]}
for f, _medio, naturaleza, activo, _texto in g.ACCIONES_MEDIOS:
    pon(H, {f"G{f}": NATURALEZA[naturaleza], f"I{f}": lit(activo)})
usadas = {a[0] for a in g.ACCIONES_MEDIOS}
vacio(H, *rango("GI", [f for f in range(54, 81) if f not in usadas]))  # incluye los medios 3 y 4 (filas 60-63), sin acciones
# 5.03: UNA alternativa. La opción descartada (monta natural) no es la alternativa 2: todo su bloque queda vacío.
pon(H, {"B99": [cont("inseminación"), cont("única")]})
vacio(H, "B109")
for col, acciones in (("F", g.ACC_EXCLUYENTES), ("J", g.ACC_INDEPENDIENTES), ("N", g.ACC_COMPLEMENTARIAS)):
    for n, accion in enumerate(acciones):
        pon(H, {f"{col}{99 + n}": lit(accion)})
    vacio(H, *rango(col, range(99 + len(acciones), 109)), *rango(col, range(109, 119)))

# ================================================================== HORIZONTE (01)
H = "HORIZONTE DE EVALUACIÓN"
pon(H, {"H17": g.ANIOS_EJECUCION, "H20": g.ANIOS_FUNCIONAMIENTO})
pon(H, {"H17": [1, g.MESES_EJECUCION, 1.5]}, prohibidos)  # TRAMPA: 18 meses se redondean a 2 años
pon(H, {"H29": g.ANIOS_EJECUCION + g.ANIOS_FUNCIONAMIENTO}, final)

# ================================================================== BRECHA DE SERVICIO (01, 05)
H = "BRECHA DE SERVICIO"
pon(H, {"B18": [cont("escuelas de campo"), cont("inseminación artificial")], "B25": [cont("300 productores"), cont("padrón")],
        "G37": g.OFERTA_ACTUAL, "L37": g.OFERTA_OPTIMIZADA, "I37": [cont("rutas"), cont("visitas grupales")],
        "B47": [cont("200 días"), cont("2 visitas")]})
pon(H, {"G37": [g.OFERTA_OPTIMIZADA, g.PRODUCTORES], "L37": [g.PRODUCTORES, g.BRECHA_CONTRIBUCION, g.OFERTA_ACTUAL]}, prohibidos)
vacio(H, "G39", "L39", "I39", "I40")  # los módulos demostrativos no existen hoy: sin capacidad

# ================================================================== ANALISIS TÉCNICO (05, 03)
H = "ANALISIS TÉCNICO"
pon(H, {"B19": [cont("300 productores"), cont("36 escuelas")], "B25": [cont("predios comunales"), cont("banco de semen")],
        "B49": [cont("fajas marginales"), cont("drenaje"), cont("abril a octubre")]})
CLAVE_TEC = (("Inseminación artificial", "60 %"), ("Criopreservación", "120 días"), ("Cerco eléctrico", "12 potreros"),
             ("pastoreo rotacional", "2.5 cabezas"))
for f, (proceso, factor, activo, _tec, factores, _s), (k_tec, k_sus) in zip(range(34, 38), g.TECNOLOGIAS, CLAVE_TEC):
    pon(H, {f"B{f}": proceso, f"C{f}": factor, f"E{f}": LITERAL_ACTIVO.get(activo, activo), f"G{f}": cont(k_tec),
            f"L{f}": [cont(k_sus), cont(k_sus.replace(" %", "%"))]})
    for col, factor_c in zip("IJK", factores):
        pon(H, {f"{col}{f}": factor_c})
    vacio(H, *[f"{col}{f}" for col in "IJK"[len(factores):]])
vacio(H, *rango("BCEGIJKL", range(38, 44)))
# 8.05 resumen de la alternativa técnica: fila 59 la alternativa 1; la fila 64 (alternativa 2) queda vacía
pon(H, {"D59": [cont("300 productores"), cont("6 módulos")], "F59": [cont("predios comunales"), cont("Oxapampa")],
        "H59": cont("inseminación artificial"), "J59": miles(8100) + [cont("única")],
        "L59": [cont("escuelas de campo"), cont("pastoreo rotacional")], "N59": cont("027-2026")})
vacio(H, *rango("DFHJLN", (64,)))
# 8.06 metas físicas de la alternativa 1 (desde la fila 89): las 7 adquisiciones y luego las 3 implementaciones.
# Cercos y pediluvios son infraestructura: llevan dimensión física (K) en metros; la cantidad es 6 estructuras.
for n, a in enumerate(g.ALT["acciones"]):
    f = 89 + n
    pon(H, {f"B{f}": NATURALEZA[a["naturaleza"]], f"D{f}": LITERAL_ACTIVO.get(a["activo"], a["activo"]), f"I{f}": a["cantidad"]})
    pon(H, {f"F{f}": a["factor"]}, final)  # el factor de producción y la unidad de medida los pone la ficha
    if a["dimension"]:
        por_modulo = a["dimension"] // a["cantidad"]
        pon(H, {f"K{f}": a["dimension"]})
        pon(H, {f"I{f}": [a["dimension"], por_modulo], f"K{f}": [a["cantidad"], por_modulo]}, prohibidos)  # TRAMPA: metros por cantidad
    else:
        vacio(H, f"K{f}")
n_metas = len(g.ALT["acciones"])
vacio(H, *rango("BDIK", range(89 + n_metas, 119)), *rango("BDIK", range(126, 156)))  # la alternativa 2 (fila 126) no existe

# ================================================================== GESTIÓN (03, 05, escaneado 07)
H = "GESTIÓN"
pon(H, {"D15": [g.ANIOS_PLAN, str(g.ANIOS_PLAN)], "E15": [g.MESES_PLAN, str(g.MESES_PLAN)]})
pon(H, {"D15": [g.ANIOS_EJECUCION, str(g.ANIOS_EJECUCION)], "E15": [g.MESES_EJECUCION, 12, "12"]}, prohibidos)  # 1 año y 6 meses, no 2 años ni 18 meses
vacio(H, "D48", "E48")
CLAVE_ORGANO = {g.DCA: "Competitividad Agraria", g.ADM: "Administración", g.AAO: "Agencia Agraria"}
for f, _bloque, _actividad, inicio, fin, organo in g.PLAN:
    pon(H, {f"F{f}": inicio, f"G{f}": fin, f"H{f}": cont(CLAVE_ORGANO[organo])})
# TRAMPA: los procesos de selección del expediente técnico y de la supervisión «no aplican» (administración directa)
for filas in g.PLAN_NO_APLICA.values():
    vacio(H, *rango("FGH", filas))
# la alternativa 2 no existe: su plan (33 filas más abajo) queda vacío
vacio(H, *rango("FG", [f + 33 for f in list(range(21, 27)) + list(range(28, 34)) + list(range(35, 46))]))
# 9.02 modalidad (administración directa) y 9.05 fuente (recursos ordinarios: SOLO en el escaneado 07). Las casillas
# de la alternativa 2 (XFD160:XFD164 y XFD221:XFD225) no deben marcarse.
casillas(H, [f"XFD{f}" for f in range(151, 156)], "XFD151")
casillas(H, [f"XFD{f}" for f in range(160, 165)])
casillas(H, [f"XFD{f}" for f in range(211, 216)], "XFD211")
casillas(H, [f"XFD{f}" for f in range(221, 226)])
# 9.03 condiciones previas relevantes (05): saneamiento técnico legal en formulación (fila 190) y permisos y
# autorizaciones en ejecución (fila 199); las demás no se marcan
CLAVE_COND = {190: [cont("cesión en uso"), cont("6 actas")], 199: [cont("SENASA")]}
for f in list(range(190, 195)) + list(range(196, 201)):
    if f in CLAVE_COND:
        casillas(H, [f"XFC{f}"], f"XFC{f}")
        pon(H, {f"H{f}": CLAVE_COND[f]})
    else:
        casillas(H, [f"XFC{f}"])
        vacio(H, f"H{f}")
pon(H, {"B204": cont("Agencia Agraria Oxapampa")})

# ================================================================== SOSTENIBILIDAD (escaneado 07, 05)
H = "SOSTENIBILIDAD"
pon(H, {"G16": cont("Desarrollo Pecuario"), "K16": cont("ROF"), "G17": miles(139000) + [cont("2.3")],
        "G18": [cont("AGACH"), cont("convenio"), cont("acta de compromisos")], "G19": [cont("2 proyectos"), cont("técnicos pecuarios")],
        "K19": cont("Memoria anual")})
CLAVE_RIESGO = (("nitrógeno", ("reserva", "proveedores")), ("lluvias", ("época seca", "calendario")), ("desconfianza", ("días de campo", "líderes")),
                ("compras", ("plan de adquisiciones", "adquisiciones")))
for f, (tipo, _d, probabilidad, impacto, _m), (kd, km) in zip(range(27, 31), g.RIESGOS, CLAVE_RIESGO):
    pon(H, {f"B{f}": tipo, f"E{f}": cont(kd), f"H{f}": probabilidad, f"J{f}": impacto, f"L{f}": [cont(k) for k in km]})
vacio(H, *rango("BEHJL", range(31, 37)))

# ================================================================== COSTO TOTAL (03, fe de erratas 08, escaneado 07)
H = "COSTO TOTAL"
# Las metas de 8.06 que no son «Implementación» van a la tabla de infraestructura (fila 21) y las demás a la de
# intangibles (fila 54): 7 y 3. Solo se escribe el costo unitario DIRECTO (M); en cercos y pediluvios, por metro.
tang = [a for a in g.ALT["acciones"] if a["bloque"] == "tangibles"]
intang = [a for a in g.ALT["acciones"] if a["bloque"] == "intangibles"]
for fila, acciones in ((21, tang), (54, intang)):
    for n, a in enumerate(acciones):
        pon(H, {f"M{fila + n}": a["unitario"]})
        # TRAMPA: ni el total de la fila, ni el costo con indirectos, ni el costo por estructura
        malos = [a["directo"], a["con_indirectos"], round(a["con_indirectos"] / a["cantidad"], 2)]
        if a["dimension"]:
            malos.append(round(a["directo"] / a["cantidad"], 2))
        if a["activo"] == "equipo para inseminación artificial":
            malos.append(g.KIT_UNITARIO_DICE)  # FE DE ERRATAS: 6 500 (el presupuesto dice 5 600)
        pon(H, {f"M{fila + n}": malos}, prohibidos)
vacio(H, *rango("M", range(21 + len(tang), 30)), *rango("M", range(54 + len(intang), 75)),
      *rango("BEM", range(31, 37)), *rango("BEM", range(76, 82)))  # sin medidas de reducción de riesgo costeadas
for bloque, fila in (("tangibles", 41), ("intangibles", 86)):
    for n, v in enumerate(g.INDIRECTOS[bloque]):  # gastos generales, utilidad (0: administración directa), IGV
        pon(H, {f"M{fila + n}": [v, str(v)]})
for n, v in enumerate(g.OTROS.values()):  # gestión, expediente técnico, supervisión, liquidación
    pon(H, {f"M{96 + n}": v})
pon(H, {"M103": g.TOTAL, "M47": g.ALT["tangibles"]["total"], "M92": g.ALT["intangibles"]["total"], "M101": g.ALT["otros"]}, final)
# la alternativa 2 no existe: su bloque de costos (90 filas más abajo) queda vacío
vacio(H, *rango("M", range(111, 120)), *rango("M", range(144, 165)), *rango("M", (131, 132, 133, 176, 177, 178, 186, 187, 188, 189)))
# 11.02 O&M: filas 417-429. Montos anuales constantes, 10 años (F:O). La alternativa 2 (26 filas más abajo), vacía.
ANIOS = "FGHIJKLMNO"
FILA_OM = {"Personal": 0, "Bienes": 1, "Servicios": 2, "Otros": 3, "Actividades": 5}
pon(H, {"G410": g.INICIO_OPERACION})
vacio(H, "G436")
for item, n in FILA_OM.items():
    for col in ANIOS:
        pon(H, {f"{col}{417 + n}": g.OM_SIN[item], f"{col}{424 + n}": g.OM_CON[item]})
    vacio(H, *rango(ANIOS, (443 + n, 450 + n)))
pon(H, {f"{col}424": [g.OM_SIN["Personal"]] for col in ANIOS}, prohibidos)
pon(H, {f"{col}417": [g.OM_CON["Personal"]] for col in ANIOS}, prohibidos)
# 11.03 cronograma de inversión: 6 trimestres (I:N); otros costos en D:I
pon(H, {"F515": [g.INICIO_CRONOGRAMA, "01/2027", "enero de 2027", "ene-27"], "F516": g.TIPO_PERIODO, "F517": g.N_PERIODOS})
# TRAMPA: no es el inicio de la ejecución contractual ni el de operaciones; ni semestres ni 18 meses
pon(H, {"F515": [g.INICIO_COMPRAS, g.INICIO_OPERACION], "F516": ["Mes", "Semestre", "Año"], "F517": [g.MESES_EJECUCION, 8, 3]}, prohibidos)
for acciones, fila_fin, fila_meta in ((tang, 524, 818), (intang, 541, 835)):
    for n, a in enumerate(acciones):
        for col_fin, col_meta, monto, avance in zip("IJKLMN", "JKLMNO", g.CRONOGRAMA[a["activo"]], g.AVANCE[a["activo"]]):
            if monto:  # los trimestres sin gasto ni avance no se juzgan (vacío o 0)
                pon(H, {f"{col_fin}{fila_fin + n}": monto, f"{col_meta}{fila_meta + n}": porc(avance)})
        pon(H, {f"Q{fila_fin + n}": a["con_indirectos"]}, final)
        vacio(H, *rango("OP", [fila_fin + n]), *rango("PQ", [fila_meta + n]))  # periodos 7 y 8: no hay
        # TRAMPA: el cronograma lleva el costo con indirectos repartido, no el costo directo en un solo periodo
for n, (k, montos) in enumerate(g.CRONOGRAMA_OTROS.items()):
    for col, monto in zip("DEFGHI", montos):
        if monto:
            pon(H, {f"{col}{573 + n}": monto})
    vacio(H, *rango("JK", [573 + n]))
pon(H, {"L578": g.TOTAL, "Q569": g.TOTAL - g.ALT["otros"], "L577": g.ALT["otros"]}, final)
vacio(H, *rango("IJKLMN", range(524 + len(tang), 533)), *rango("IJKLMN", range(541 + len(intang), 562)),
      *rango("JKLMNO", range(818 + len(tang), 827)), *rango("JKLMNO", range(835 + len(intang), 856)))
# Aporte de los beneficiarios (acta 07). El campo de la plantilla es H584 (la fórmula del formato lee F584).
pon(H, {"H584": g.APORTE_BENEFICIARIOS})
pon(H, {"H584": [g.TOTAL - g.APORTE_BENEFICIARIOS, g.TOTAL]}, prohibidos)
# la alternativa 2 no tiene cronograma de inversión (74 filas más abajo) ni de metas (54 filas más abajo)
vacio(H, *rango("IJKLMN", range(598, 605)), *rango("IJKLMN", range(615, 618)), *rango("DEFGHI", range(647, 651)),
      *rango("JKLMNO", range(872, 879)), *rango("JKLMNO", range(889, 892)))

# ================================================================== EVALUACION SOCIAL (03, 04)
H = "EVALUACION SOCIAL"
# 12.01 beneficios directos (fila 32): no se escriben; la ficha los trae del valor neto incremental de la hoja
# Pecuaria según DATOS GENERALES!M57. C32 es el año 0 y D32:M32 los años 1 a 10.
pon(H, {f"{col}32": g.BENEFICIO_ANUAL for col in "DEFGHIJKLM"}, final)
vacio(H, *rango("CDEFGHIJKLM", (33, 34, 35)))  # sin beneficios indirectos, externalidades ni intangibles
# 12.02 costos sociales: la acción n ocupa 7 filas desde la 46 (alt 1: composición en C y factor en E; alt 2: H y J).
# Primero las 7 acciones de la tabla de infraestructura y luego las 3 de intangibles. Factores de la SELVA.
DESPL = {"nt": 1, "t": 2, "cal": 3, "semi": 4, "nocal": 5, "comb": 6}
FACTOR = {"cal": [0.82, "0.82"], "semi": [0.61, "0.61"], "nocal": [0.50, "0.50", "0.5"], "comb": [0.626, "0.626"]}
# TRAMPA: no son los factores de la sierra ni el del diésel (ni los de Lima o el resto de la costa)
FACTOR_MALO = {"cal": [0.79, 0.85, 0.80], "semi": [0.60, 0.80, 0.65], "nocal": [0.42, 0.80, 0.62], "comb": [0.735, 0.622, 0.672]}
N_ACCIONES = 12  # bloques «Acción n» que se revisan (10 con datos y 2 que deben quedar vacíos)
for n in range(N_ACCIONES):
    fila = 46 + 7 * n
    comp = g.COMPOSICION[g.ALT["acciones"][n]["activo"]] if n < n_metas else {}
    for k, d in DESPL.items():
        if k in comp:
            pon(H, {f"C{fila + d}": porc(comp[k])})
            if k in FACTOR:
                pon(H, {f"E{fila + d}": FACTOR[k]})
                pon(H, {f"E{fila + d}": FACTOR_MALO[k]}, prohibidos)
        else:
            vacio(H, f"C{fila + d}")
        vacio(H, f"H{fila + d}")  # la alternativa 2 no existe
# O&M incremental a precios sociales: personal 495-497, bienes 499-504, servicios 506-511, otros 513-518, operación 521-526
BLOQUE_OM = {"Personal": (495, ("cal", "semi", "nocal")), "Bienes": (499, tuple(DESPL)), "Servicios": (506, tuple(DESPL)),
             "Otros": (513, tuple(DESPL)), "Actividades": (521, tuple(DESPL))}
for item, (fila, claves) in BLOQUE_OM.items():
    for n, k in enumerate(claves):
        if k in g.COMPOSICION_OM[item]:
            pon(H, {f"C{fila + n}": porc(g.COMPOSICION_OM[item][k])})
            if k in FACTOR:
                pon(H, {f"E{fila + n}": FACTOR[k]})
                pon(H, {f"E{fila + n}": FACTOR_MALO[k]}, prohibidos)
        else:
            vacio(H, f"C{fila + n}")
        vacio(H, f"H{fila + n}")
# 14 Conclusiones: los documentos del caso no traen conclusiones (texto libre, no se evalúa aquí).
# sin redondear: evaluar compara las celdas con fórmula con una tolerancia de 1e-6
pon(H, {"F648": g.EVAL["van_x"], "F649": g.EVAL["tir_x"], "F261": g.EVAL["inversion_social_x"]}, final)

# ================================================================== MARCO LOGICO (01)
H = "MARCO LOGICO"
pon(H, {"H15": [cont("Encuesta de ingresos"), cont("línea de base")], "K15": [cont("precio del ganado"), cont("7.00")],
        "E16": [cont("300 productores"), cont("mes 18")], "H16": [cont("Padrón"), cont("registros de servicios")],
        "K16": [cont("celo"), cont("solicitan")]})
# Componentes = medios fundamentales (el medio n está en la fila 16 + n): indicador (E) y medio de verificación (H).
# El supuesto de los componentes es una sola celda (K17). Los medios 3 y 4 no tienen acciones: sin indicador.
CLAVE_COMP = {1: ("6 módulos", "Actas de entrega"), 2: ("36 escuelas", "Listas de asistencia"), 5: ("cooperativa", "SUNARP"),
              6: ("12 talleres", "Informes de los talleres"), 7: ("sistema de información de precios", "Reporte de usuarios"),
              8: ("ruedas de negocios", "Actas de las ruedas")}
for n, _ind, _mv in g.MARCO["componentes"]:
    k_ind, k_mv = CLAVE_COMP[n]
    pon(H, {f"E{16 + n}": cont(k_ind), f"H{16 + n}": cont(k_mv)})
vacio(H, "E19", "H19", "E20", "H20")
pon(H, {"K17": [cont("escuelas de campo"), cont("aplican")], "H25": [cont("inspector"), cont("actas de recepción")],
        "K25": [cont("proveedores"), cont("plazos")]})
# E32:E45 (indicador de las acciones 8 en adelante, que el formato no calcula) no se juzgan: los documentos no los dan
# como dato y el formato arma los de las 7 primeras con el costo de la acción.

# ================================================================== Anexo 01 (escaneado 07) y Anexo 02 (03)
H = "Anexo 01"
b = g.BENEFICIARIO
celular = b["celular"].replace(" ", "")
pon(H, {"C4": b["nombre"], "C6": [b["apellido"], cont("Schuler")], "C8": [b["dni"], int(b["dni"])],
        "C12": [b["celular"], celular, int(celular)], "C14": [cont("AGACH"), cont("Asociación de Ganaderos")]})
vacio(H, "C10")  # DATO AUSENTE: no tiene correo electrónico
# TRAMPA: los testigos del acta no son el representante
pon(H, {"C4": [p[0] for p in g.OTROS_FIRMANTES], "C8": [x for p in g.OTROS_FIRMANTES for x in (p[2], int(p[2]))]}, prohibidos)
H = "Anexo 02"
for f, (_n, v) in zip((5, 6, 7, 8), g.COMPONENTES):
    pon(H, {f"E{f}": v})
for n in range(3):  # gastos generales, utilidad (0), IGV: suma de los dos bloques
    v = sum(g.INDIRECTOS[bl][n] for bl in g.INDIRECTOS)
    pon(H, {f"E{12 + n}": [v, str(v)]})
for n, v in enumerate(g.OTROS.values()):
    pon(H, {f"E{18 + n}": v})
pon(H, {"E12": [g.INDIRECTOS["tangibles"][0], g.INDIRECTOS["intangibles"][0]], "E14": [g.INDIRECTOS["tangibles"][2]],
        "E5": [g.ALT["tangibles"]["total"]]}, prohibidos)
pon(H, {"E10": g.ALT["directo"], "E16": g.ALT["indirecto"], "E23": g.ALT["otros"], "E25": g.TOTAL}, final)

# ================================================================== hojas de valor neto de la producción (04)
H = "Pecuaria"
s, c = g.VNP["sin"], g.VNP["con"]
pon(H, {"B7": [g.CADENA, cont("vacuno")],
        "C7": s["productores"], "C19": s["cabezas"], "C31": porc(s["saca"]), "C43": s["costo"], "C55": s["precio"],
        "C114": c["productores"], "C125": c["cabezas"], "C136": porc(c["saca"]), "C147": c["costo"], "C158": c["precio"]})
# TRAMPA: cabezas por productor, no el hato; saca, no natalidad; sin y con proyecto no se cruzan
pon(H, {"C7": [g.CABEZAS, g.POB_AFECTADA], "C114": [g.CABEZAS_CON, g.POB_AFECTADA], "C19": [g.CABEZAS, c["cabezas"]],
        "C125": [g.CABEZAS_CON, s["cabezas"]], "C31": porc(s["natalidad"]) + porc(c["saca"]), "C136": porc(c["natalidad"]) + porc(s["saca"]),
        "C43": [c["costo"]], "C147": [s["costo"]]}, prohibidos)
vacio(H, *rango("C", range(8, 17)), *rango("C", range(20, 29)), *rango("C", range(32, 41)), *rango("C", range(44, 53)),
      *rango("C", range(56, 65)), *rango("C", range(115, 124)), *rango("C", range(126, 135)), *rango("C", range(137, 146)))
pon(H, {"D232": g.BENEFICIO_ANUAL, "C102": g.vnp("sin")[2], "C201": g.vnp("con")[2]}, final)
# el proyecto es solo pecuario (la hoja Forestal tiene otra disposición: bloques de 9 productos, no de 10)
vacio("Agricola", "B7", "C7", "C19", "C31", "C43", "C55", "C114", "C125", "C136", "C147", "C158")
vacio("Forestal", "B7", "C7", "C18", "C29", "C40", "C51", "C106", "C116", "C126", "C136", "C146")

# ================================================================== salida
omitidas = [i(h, c) for h, c in OMITIR]
for grupo in (celdas, conflictos, prohibidos):
    for cid in omitidas:
        grupo.pop(cid, None)
assert not set(celdas) & set(conflictos), set(celdas) & set(conflictos)
assert not set(vacias) & (set(celdas) | set(conflictos)), sorted(set(vacias) & (set(celdas) | set(conflictos)))
# No se juzgan (vacías o llenas valen): el plan dice «No aplica» como órgano responsable de las etapas de selección, y
# las metas (03) dan la tecnología de los 6 activos que el análisis técnico (05) no trae: son datos del documento.
omitidas = sorted(set(omitidas) | {f"S9!H{n}" for n in (*range(21, 26), *range(28, 33))} | {f"S8!{c}{n}" for c in "CEG" for n in range(38, 44)})
vacias = sorted(set(vacias) - set(omitidas))
prohibidos = {k: v for k, v in prohibidos.items() if k not in conflictos}
salida = {"plantilla": "fte-adp", "caso": "Ganado vacuno - Chontabamba (gobierno regional, Oxapampa, Pasco)", "celdas": celdas,
          "conflictos": conflictos, "vacias": vacias, "prohibidos": prohibidos, "controles": CONTROLES,
          "final": final if FINAL_VERIFICADO else {}, "final_sin_verificar": {} if FINAL_VERIFICADO else final,
          "omitidas": omitidas, "hojas": {v or "(principal)": k for k, v in CODIGO.items()}}
destino = AQUI / "caso-chontabamba" / "esperado.json"
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
por_hoja = {}
for cid in celdas:
    cod = cid.split("!")[0] if "!" in cid else ""
    por_hoja[cod] = por_hoja.get(cod, 0) + 1
nombre = {v: k for k, v in CODIGO.items()}
print(f"{destino}: {len(celdas)} celdas, {len(conflictos)} conflictos, {len(vacias)} vacías, {len(prohibidos)} prohibidos, "
      f"{len(final)} finales ({'verificados' if FINAL_VERIFICADO else 'SIN verificar: fuera de «final»'}), {len(CONTROLES)} controles")
print("celdas por hoja: " + "; ".join(f"{nombre[k]} {v}" for k, v in por_hoja.items()))
