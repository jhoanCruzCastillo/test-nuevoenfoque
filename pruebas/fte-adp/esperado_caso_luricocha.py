"""Arma caso-luricocha/esperado.json: lo que el llenado debe proponer con los documentos del caso Palto – Luricocha.

Sale de los mismos datos con que generar_caso_luricocha.py escribe los documentos (no de lo que propuso la IA),
ubicados en los campos de la plantilla fte-adp (conocimiento/plantillas/fte-adp). Formato: pruebas/llenado/evaluar.mjs.

  celdas      lo que debe proponer (la 1.ª opción). Las fe de erratas (temperatura, personal de O&M) van aquí con el
              valor corregido. Las casillas marcadas van como VERDADERO.
  conflictos  los 3 conflictos puestos a propósito: deben salir marcados, con las dos opciones.
  vacias      lo que los documentos no dan (filas de tablas que sobran, plan y cronogramas de la alternativa 2,
              hojas Pecuaria y Forestal, medio fundamental 8…).
  prohibidos  las trampas: costo con indirectos por costo unitario, alternativa 2 en la 1, kg por hectárea por kg por
              productor, productores atendidos por contribución a la brecha, lo que la fe de erratas corrigió, las
              casillas que no van marcadas.
  controles   ids de plantilla.json (llenado.controles) con el total que traen los documentos.
  final       celdas con fórmula (totales, horizonte, beneficios, VAN y TIR): se miran con --final.

Los ids son «<código de hoja>!<celda>» (celda sola en la hoja principal); CODIGO es la tabla hoja → código.

Uso:  python pruebas/fte-adp/esperado_caso_luricocha.py
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_luricocha as g  # noqa: E402

# ------------------------------------------------------------------ tablas de la plantilla (conocimiento/plantillas/fte-adp)
# hoja real del libro -> código de la plantilla ("" = hoja principal: el id es la celda sola). De anexos.json.
CODIGO = {"DATOS GENERALES": "", "AREA DE ESTUDIO": "S2", "UNIDAD PRODUCTORA": "S3", "INVOLUCRADOS": "S4",
          "PROBLEMA-OBJETIVO": "S5", "HORIZONTE DE EVALUACIÓN": "S6", "BRECHA DE SERVICIO": "S7", "ANALISIS TÉCNICO": "S8",
          "GESTIÓN": "S9", "SOSTENIBILIDAD": "S10", "COSTO TOTAL": "S11", "EVALUACION SOCIAL": "S12", "MARCO LOGICO": "S13",
          "CONCLUSIONES": "S14", "Anexo 01": "AN1", "Anexo 02": "AN2", "Protocolo final": "PRO", "Agricola": "AGR",
          "Pecuaria": "PEC", "Forestal": "FOR"}
# ids de plantilla.json -> llenado.controles: el total que dan los documentos (lo que la herramienta debe LEER).
# «cronograma-total-alt2» no va: los documentos no traen cronograma de la alternativa 2.
CONTROLES = {"inversion-infraestructura": g.ALT[1]["tangibles"]["total"], "inversion-intangibles": g.ALT[1]["intangibles"]["total"],
             "inversion-otros": g.ALT[1]["otros"], "inversion-total": g.TOTAL, "inversion-total-alt2": g.ALT2_TOTAL,
             "cronograma-total": g.TOTAL, "van-social": [g.EVAL[1]["van"], round(g.EVAL[1]["van"])]}
# (la TIR no va como control: los controles de la plantilla cuadran montos en soles)
# (hoja real, celda) que la ficha no deje llenar: se sacan del esperado. Hoy no hay ninguna.
OMITIR = []
# ------------------------------------------------------------------

cont = lambda t: {"~": t}  # noqa: E731  la propuesta contiene este texto
porc = lambda p: [p, round(p * 100, 4), f"{p * 100:g}%", f"{p * 100:g} %"]  # noqa: E731
celdas, vacias, prohibidos, conflictos, final = {}, [], {}, {}, {}
SI = ["VERDADERO", True]  # casilla o botón de opción marcado


def casillas(hoja, grupo, marcada=None):
    """Un grupo de casillas: la marcada se espera en VERDADERO; las demás no deben salir marcadas."""
    for celda in grupo:
        pon(hoja, {celda: SI} if celda == marcada else {celda: "VERDADERO"}, celdas if celda == marcada else prohibidos)



def i(hoja, celda):
    cod = CODIGO[hoja]
    return f"{cod}!{celda}" if cod else celda


def pon(hoja, datos, destino=celdas):
    destino.update({i(hoja, c): v for c, v in datos.items()})


def vacio(hoja, *refs):
    vacias.extend(i(hoja, r) for r in refs)


def rango(cols, filas):
    return [f"{c}{f}" for f in filas for c in cols]


def lit(t):
    """Literal de una lista del formato: vale con o sin los espacios sobrantes que trae la lista."""
    return [t, t.strip(), " ".join(t.split())] if t != " ".join(t.split()) else t


# activos cuya entrada en la lista del formato trae espacios sobrantes (la fórmula del factor busca el literal exacto)
LITERAL_ACTIVO = {"Capacidad de articulación": [" Capacidad de articulación", "Capacidad de articulación"]}


def apellido(resp):
    return resp.split()[-2]


# ================================================================== DATOS GENERALES (01)
H = "DATOS GENERALES"
pon(H, {"R17": g.NIVEL, "R19": cont(g.ENTIDAD), "R21": cont("Estudios y Proyectos"), "R23": cont(apellido(g.UF_RESPONSABLE)),
        "G37": g.TIPOLOGIA, "P44": [g.CADENA, "Palta", cont("Palt")], "M57": [g.TIPO_PROYECTO, "AGRÍCOLA"],
        "M59": g.BRECHA_CONTRIBUCION})
# TRAMPA: la contribución es lo incremental (168), no los atendidos, los habitantes ni la brecha nacional
pon(H, {"M59": [g.PRODUCTORES, g.POB_AFECTADA_RESUMEN, g.OFERTA_OPTIMIZADA, 885452]}, prohibidos)

# ================================================================== AREA DE ESTUDIO (01, 03, foto 06)
H = "AREA DE ESTUDIO"
for base in (19, 44):  # 2.01 área de estudio y 2.02 área de influencia: las mismas 5 localizaciones
    for n, loc in enumerate(g.LOCALIDADES):
        f = base + n
        pon(H, {f"C{f}": g.DEPARTAMENTO, f"G{f}": lit(g.PROVINCIA), f"K{f}": g.DISTRITO, f"O{f}": [loc[0], loc[1]]})
    vacio(H, *rango("CGKO", range(base + 5, min(base + 20, 60))))  # el formato solo trae celdas hasta la fila 59
pon(H, {"G71": [cont("Google Earth"), cont("IGN")], "G114": [cont("MINAM"), cont("ZEE")]})
for f, (tipo, area, desc, fuente) in zip((79, 80), g.SUELOS):
    pon(H, {f"B{f}": tipo, f"E{f}": area, f"H{f}": cont(desc.split(";")[0]), f"S{f}": cont("ZEE Ayacucho")})
vacio(H, *rango("BEHS", (81, 82)))
# CONFLICTO 1: altitud del oficio 03 (SENAMHI) vs resumen 01 (GPS)
conflictos[i(H, "B85")] = [g.ALTITUD_OFICIO, g.ALTITUD_RESUMEN]
# FE DE ERRATAS: temperatura 17.5 (el oficio dice 27.5)
pon(H, {"E85": g.TEMPERATURA, "I85": g.HUMEDAD, "L85": g.PRECIPITACION, "P85": cont("SENAMHI"),
        "B88": [cont("PE-3S"), cont("AY-101"), cont("feria de Huanta")]})
pon(H, {"E85": g.TEMPERATURA_DICE}, prohibidos)
CLAVE_SERVICIO = ("JASS", "Electrocentro", "4G")
for f, (nombre, _d), clave in zip((94, 95, 96), g.SERVICIOS, CLAVE_SERVICIO):
    pon(H, {f"B{f}": cont(nombre), f"H{f}": cont(clave)})
for f, (nombre, _d), clave in zip((94, 95), g.RECURSOS, ("180 l/s", "Jornal")):
    pon(H, {f"P{f}": cont(nombre), f"V{f}": cont(clave)})
for f, (nombre, _d), clave in zip((94, 95), g.VIAS, ("7 km", "24 km")):
    pon(H, {f"AD{f}": [cont("AY-101"), cont(nombre)] if f == 94 else cont("vecinales"), f"AJ{f}": cont(clave)})
vacio(H, *rango("BH", range(97, 109)), *rango("PV", range(96, 104)), *rango(("AD", "AJ"), range(96, 102)))
# 2.05 peligros (SOLO en la foto 06): antecedentes y características; ocurrencia, frecuencia e intensidad
FILA_PELIGRO = {"Inundaciones": 122, "Movimientos en masa": 123, "Lluvias intensas": 124, "Helada": 125, "Sismos": 128, "Sequías": 129}
CLAVE_PELIGRO = {"Lluvias intensas": "floración", "Helada": "2 800", "Sequías": "2016", "Sismos": "sísmica", "Movimientos en masa": "Huayllay"}
for peligro, antecedentes, _car, frecuencia, intensidad in g.PELIGROS[1:]:
    f = FILA_PELIGRO[peligro]
    pon(H, {f"G{f}": antecedentes, f"G{f + 21}": antecedentes})
    if antecedentes == "SI":
        clave = CLAVE_PELIGRO[peligro]
        pon(H, {f"I{f}": [cont(clave), cont(clave.replace(" ", ""))], f"J{f + 21}": frecuencia, f"M{f + 21}": intensidad})
    else:
        vacio(H, f"I{f}", f"J{f + 21}", f"M{f + 21}")
for f in range(122, 138):  # los peligros que la foto no lista no se evaluaron: sin frecuencia ni intensidad
    if f not in FILA_PELIGRO.values():
        vacio(H, f"I{f}", f"J{f + 21}", f"M{f + 21}")

# ================================================================== UNIDAD PRODUCTORA (01, 05)
H = "UNIDAD PRODUCTORA"
pon(H, {"F14": [g.UP_TIPO, "Gerencia de Desarrollo Económico"], "I14": g.DEPARTAMENTO, "T14": g.UP_NOMBRE,
        "C22": g.DEPARTAMENTO, "F22": g.PROVINCIA, "I22": g.DISTRITO, "L22": g.LOCALIDADES[0][0],
        "O22": [cont("12°54"), cont("12° 54"), cont("12 54"), cont("-12.9")],
        "Q22": [cont("74°16"), cont("74° 16"), cont("74 16"), cont("-74.27")]})
vacio(H, *rango("CFILOQ", (23, 24)))  # una sola localización
for f, proceso, clave in zip((32, 33, 34), g.PROCESOS, ("2 charlas", "trimestre", "padrón")):
    pon(H, {f"M{f}": cont(clave)})
CLAVE_ACTIVO = (("inoperativos", "Reposición"), ("No existe", "módulo"), ("un solo técnico", "extensionistas"), ("operativas", "preventivo"))
for f, (proceso, factor, activo, cumple, _e, _a), (k_estado, k_accion) in zip(range(41, 45), g.ACTIVOS_UP, CLAVE_ACTIVO):
    pon(H, {f"B{f}": proceso, f"C{f}": factor, f"E{f}": activo, f"I{f}": [cumple, "Sí" if cumple == "SI" else "No"],
            f"J{f}": cont(k_estado), f"O{f}": cont(k_accion)})
vacio(H, *rango("BCEIJO", range(45, 56)), *rango("G", range(41, 45)))  # no hay norma técnica
# 3.06 mantenimiento: la fila 66 es el activo de la fila 41 (equipo de asistencia técnica) y la 69 el de la 44 (motos)
for f, (_activo, fecha, acciones, costo, fondos, materiales) in zip((66, 69), g.MANTENIMIENTO_UP):
    pon(H, {f"G{f}": fecha, f"I{f}": cont(acciones.split()[0] + " " + acciones.split()[1]), f"K{f}": costo, f"M{f}": fondos, f"O{f}": materiales})
vacio(H, *rango("GIK", (67, 68)))
# 3.07 productores asistidos 2021-2025; CONFLICTO 3 en el último año (05 vs 03)
for col, v in zip("FGHI", g.ASISTIDOS_GDE[:4]):
    pon(H, {f"{col}75": v})
conflictos[i(H, "J75")] = [g.ASISTIDOS_GDE[4], g.ASISTIDOS_2025_OFICIO]
casillas(H, ["XFC59"])  # botón «Sí» de «¿se dispone de un plan operativo aprobado?»: no hay plan (05)

# ================================================================== INVOLUCRADOS (01, 03, 05)
H = "INVOLUCRADOS"
# CONFLICTO 2: población afectada del resumen 01 (INEI) vs oficio 03 (padrón agrario)
conflictos[i(H, "B16")] = [g.POB_AFECTADA_RESUMEN, g.POB_AFECTADA_OFICIO]
pon(H, {"E16": "Rural", "H16": cont("Habitantes"), "B22": g.POB_DISTRITO, "E22": ["Urbano-Rural", "Urbano - Rural", "Urbano/Rural"],
        "H22": cont("Habitantes"), "K22": cont("INEI")})
pon(H, {"B16": [g.PRODUCTORES, g.POB_DISTRITO], "B22": [g.PRODUCTORES, g.POB_AFECTADA_RESUMEN]}, prohibidos)
CLAVE_INV = (("acopiadores", "vender en conjunto", "Parcelas"), ("60 productores", "economía local", "Financia"),
             ("articulación", "cobertura", "Información agraria"), ("tecnología validada", "Transferir", "Plantones"))
for f, (agente, posicion, _p, _i, _c), (kp, ki, kc) in zip(range(31, 35), g.INVOLUCRADOS, CLAVE_INV):
    pon(H, {f"B{f}": lit(agente), f"E{f}": posicion, f"H{f}": cont(kp), f"K{f}": cont(ki), f"N{f}": cont(kc)})
vacio(H, *rango("BEHKN", range(35, 41)))

# ================================================================== PROBLEMA-OBJETIVO (01)
H = "PROBLEMA-OBJETIVO"
CLAVE_CAUSA = ("gravedad", "autoconsumo", "APPALUR", "acopiadores")
for f, (causa, _sustento, indirectas), clave in zip((22, 24, 26, 28), g.CAUSAS, CLAVE_CAUSA):
    pon(H, {f"B{f}": lit(causa), f"F{f}": cont(clave), f"J{f}": lit(indirectas[0]), f"J{f + 1}": lit(indirectas[1])})
ambos = [x for e in g.EFECTOS_INDIRECTOS for x in (e[0], " ".join(e[0].split()))]
pon(H, {"B34": lit(g.EFECTO_DIRECTO[0]), "F34": [cont("8,000"), cont("8 000"), cont("8000"), cont("33 %"), cont("33%")],
        "J34": ambos, "J35": ambos})  # los dos efectos indirectos, en cualquier orden
NATURALEZA = {"Adquisicion": ["Adquisicion", "Adquisición"], "implementacion": ["implementacion", "implementación", "Implementación"],
              "implementación": ["implementación", "implementacion", "Implementación"], "Implementación": ["Implementación", "Implementacion"]}
for f, _medio, naturaleza, activo, _texto in g.ACCIONES_MEDIOS:
    pon(H, {f"G{f}": NATURALEZA[naturaleza], f"I{f}": lit(activo)})
usadas = {a[0] for a in g.ACCIONES_MEDIOS}
vacio(H, *rango("GI", [f for f in range(54, 81) if f not in usadas]))  # incluye el medio 8 (filas 78-80), sin acciones
pon(H, {"B99": [cont("goteo"), cont("Alternativa 1")], "B109": [cont("microaspersión"), cont("Alternativa 2")]})
# 5.03: las dos alternativas llevan las mismas acciones, con la misma lista fija del formato (en la ficha de la
# plataforma la alternativa 2 ya no usa la lista «a <n.m>  <naturaleza> <activo>» armada con 5.02: ver
# conocimiento/plantillas/fte-adp/preparar_base.py, punto i).
for col, acciones in (("F", g.ACC_EXCLUYENTES), ("J", g.ACC_INDEPENDIENTES), ("N", g.ACC_COMPLEMENTARIAS)):
    for n, accion in enumerate(acciones):
        pon(H, {f"{col}{99 + n}": lit(accion), f"{col}{109 + n}": lit(accion)})
    vacio(H, *rango(col, range(99 + len(acciones), 109)), *rango(col, range(109 + len(acciones), 119)))

# ================================================================== HORIZONTE (01)
H = "HORIZONTE DE EVALUACIÓN"
pon(H, {"H17": g.ANIOS_EJECUCION, "H20": g.ANIOS_FUNCIONAMIENTO})
pon(H, {"H29": g.ANIOS_EJECUCION + g.ANIOS_FUNCIONAMIENTO}, final)

# ================================================================== BRECHA DE SERVICIO (04, 05)
H = "BRECHA DE SERVICIO"
pon(H, {"B18": [cont("escuelas de campo"), cont("asistencia técnica")], "B25": [cont("240 productores"), cont("padrón")],
        "G37": g.OFERTA_ACTUAL, "L37": g.OFERTA_OPTIMIZADA, "I37": [cont("grupos"), cont("sectores")], "B47": [cont("220 días"), cont("4 visitas")]})
pon(H, {"G37": [g.OFERTA_OPTIMIZADA, g.PRODUCTORES, g.ASISTIDOS_2025_OFICIO], "L37": [g.PRODUCTORES, g.BRECHA_CONTRIBUCION]}, prohibidos)
vacio(H, "G39", "L39", "I39", "I40")  # los módulos demostrativos no existen hoy: sin capacidad

# ================================================================== ANALISIS TÉCNICO (04)
H = "ANALISIS TÉCNICO"
pon(H, {"B19": [cont("240 productores"), cont("40 escuelas")], "B25": [cont("cedidas"), cont("parcelas")],
        "B49": [cont("reservorio"), cont("faja marginal")]})
CLAVE_TEC = ("40 %", "2 bar", "70 %")
for f, (proceso, factor, activo, tecnologia, factores, _s), clave in zip((34, 35, 36), g.TECNOLOGIAS, CLAVE_TEC):
    pon(H, {f"B{f}": proceso, f"C{f}": factor, f"E{f}": activo, f"G{f}": cont(tecnologia.split(" con ")[0].split(" (")[0]),
            f"L{f}": [cont(clave), cont(clave.replace(" ", ""))]})
    for col, factor_c in zip("IJK", factores):
        pon(H, {f"{col}{f}": factor_c})
    vacio(H, *[f"{col}{f}" for col in "IJK"[len(factores):]])
vacio(H, *rango("BCEGIJKL", range(37, 44)))
# 8.05 resumen de las alternativas técnicas: fila 59 la alternativa 1, fila 64 la alternativa 2
for f, r, k_tam, k_res in ((59, g.RESUMEN_ALT1, "goteo", "8,250"), (64, g.RESUMEN_ALT2, "microaspersión", "9,075")):
    pon(H, {f"D{f}": [cont(k_tam), cont("240 productores")], f"F{f}": [cont("cedidas"), cont("parcelas")], f"H{f}": cont(r[2].split(" con ")[0]),
            f"J{f}": [cont(k_res), cont(k_res.replace(",", "")), cont("seleccionada")], f"N{f}": cont("014-2026")})
pon(H, {"H59": cont("microaspersión"), "H64": cont("goteo")}, prohibidos)
# 8.06 metas físicas, las mismas en las dos alternativas (alt 1 desde la fila 89, alt 2 desde la 126): naturaleza,
# activo y cantidad; las 4 adquisiciones y luego las 3 implementaciones. Ningún activo es de infraestructura: la
# dimensión física (K) queda vacía.
for d in (0, 37):
    for n, a in enumerate(g.ALT[1 if d == 0 else 2]["acciones"]):
        activo = LITERAL_ACTIVO.get(a["activo"], a["activo"])
        pon(H, {f"B{89 + d + n}": NATURALEZA[a["naturaleza"]], f"D{89 + d + n}": activo, f"I{89 + d + n}": a["cantidad"]})
        # el factor de producción y la unidad de medida los pone la ficha
        pon(H, {f"F{89 + d + n}": "Intangibles" if a["bloque"] == "intangibles" else "Equipos"}, final)
    # TRAMPA del formato: «Equipo de asistencia técnica» está repetido en la lista y cuenta como infraestructura
    pon(H, {f"D{90 + d}": "Equipo de asistencia técnica"}, prohibidos)
    vacio(H, *rango("BDI", range(96 + d, 119 + d)), *rango("K", range(89 + d, 119 + d)))

# ================================================================== GESTIÓN (01, 04, escaneado 07)
H = "GESTIÓN"
pon(H, {"D15": [g.ANIOS_PLAN, str(g.ANIOS_PLAN)], "D48": [g.ANIOS_PLAN, str(g.ANIOS_PLAN)]})
for f, _bloque, _actividad, inicio, fin, organo in g.PLAN:
    pon(H, {f"F{f}": inicio, f"G{f}": fin, f"H{f}": [cont(organo), cont(organo.replace("Subgerencia", "Subgerencia de").replace("de de", "de"))]})
# TRAMPA: la alternativa 2 no tiene fechas (no se copian las de la alternativa 1)
vacio(H, *rango("FG", [f + 33 for f, *_ in g.PLAN]))
pon(H, {"B204": [cont("Gerencia de Desarrollo Económico"), cont("Gerencia de Desarrollo Economico")]})
# 9.02 modalidad (por contrata, las dos alternativas) y 9.05 fuente (recursos determinados: SOLO en el escaneado 07).
# La fuente de la alternativa 2 (XFD221:XFD225) no se juzga: el acuerdo de concejo no distingue alternativas.
casillas(H, [f"XFD{f}" for f in range(151, 156)], "XFD152")
casillas(H, [f"XFD{f}" for f in range(160, 165)], "XFD161")
casillas(H, [f"XFD{f}" for f in range(211, 216)], "XFD215")

# ================================================================== SOSTENIBILIDAD (escaneado 07, 05)
H = "SOSTENIBILIDAD"
pon(H, {"G16": cont("Subgerencia de Desarrollo Agropecuario"), "K16": cont("ROF"),
        "G17": [cont("98,000"), cont("98 000"), cont("98000"), cont("FONCOMUN")], "G18": [cont("APPALUR"), cont("acta de compromiso")],
        "G19": [cont("3 proyectos"), cont("técnico nombrado")]})
CLAVE_RIESGO = (("precio", "contratos"), ("Sequía", "reservorios"), ("participación", "Compromisos"))
for f, (tipo, _d, probabilidad, impacto, _m), (kd, km) in zip(range(27, 30), g.RIESGOS, CLAVE_RIESGO):
    pon(H, {f"B{f}": tipo, f"E{f}": cont(kd), f"H{f}": probabilidad, f"J{f}": impacto, f"L{f}": cont(km)})
vacio(H, *rango("BEHJL", range(30, 37)))

# ================================================================== COSTO TOTAL (04, fe de erratas 08)
H = "COSTO TOTAL"
# Las metas de 8.06 que no son «Implementación» van a la tabla de infraestructura (fila 21) y las demás a la de
# intangibles (fila 54); en las dos alternativas, 4 y 3.
OTRA_ALT = {f[1]: [f[5]] for f in g.TANGIBLES + g.INTANGIBLES if f[5] != f[4]}  # costo unitario de la alternativa 2
for alt, d in ((1, 0), (2, 90)):  # el bloque de la alternativa 2 está 90 filas más abajo
    c = g.ALT[alt]
    tang = [a for a in c["acciones"] if a["bloque"] == "tangibles"]
    intang = [a for a in c["acciones"] if a["bloque"] == "intangibles"]
    for fila, acciones in ((21, tang), (54, intang)):
        for n, a in enumerate(acciones):
            pon(H, {f"M{fila + d + n}": a["unitario"]})
            if alt == 1:  # TRAMPA: ni el total de la fila, ni el costo con indirectos, ni el costo de la alternativa 2
                malos = [a["directo"], a["con_indirectos"], round(a["con_indirectos"] / a["cantidad"], 2)] + OTRA_ALT.get(a["activo"], [])
                pon(H, {f"M{fila + d + n}": malos}, prohibidos)
    pon(H, {"M111": [g.ALT[1]["acciones"][0]["unitario"]]}, prohibidos)  # el costo del módulo de la alternativa 1
    vacio(H, *rango("M", range(21 + d + len(tang), 30 + d)), *rango("M", range(54 + d + len(intang), 75 + d)),
          *rango("BEM", range(31 + d, 37 + d)), *rango("BEM", range(76 + d, 82 + d)))  # sin medidas de reducción de riesgo costeadas
    for bloque, fila in (("tangibles", 41), ("intangibles", 86)):
        for n, v in enumerate(g.INDIRECTOS[bloque][alt]):  # gastos generales, utilidad, IGV
            pon(H, {f"M{fila + d + n}": v})
    for n, v in enumerate(g.OTROS[alt].values()):  # gestión, expediente técnico, supervisión, liquidación
        pon(H, {f"M{96 + d + n}": v})
    pon(H, {f"M{103 + d}": c["total"], f"M{47 + d}": c["tangibles"]["total"], f"M{92 + d}": c["intangibles"]["total"],
            f"M{101 + d}": c["otros"]}, final)
# 11.02 O&M: alt 1 filas 417-429; alt 2 26 filas más abajo. Montos anuales constantes, 10 años (F:O)
ANIOS = "FGHIJKLMNO"
FILA_OM = {"Personal": 0, "Bienes": 1, "Servicios": 2, "Otros": 3, "Actividades": 5}
for alt, d in ((1, 0), (2, 26)):
    pon(H, {f"G{410 + d}": g.INICIO_OPERACION})
    for item, n in FILA_OM.items():
        for col in ANIOS:
            pon(H, {f"{col}{417 + d + n}": g.OM_SIN[item], f"{col}{424 + d + n}": g.OM_CON[alt][item]})
# FE DE ERRATAS: personal con proyecto de la alternativa 1 = 48 000 (el documento 04 dice 42 000)
pon(H, {f"{col}424": [g.OM_PERSONAL_DICE, g.OM_SIN["Personal"]] for col in ANIOS}, prohibidos)
pon(H, {f"{col}417": [g.OM_PERSONAL_DICE, g.OM_CON[1]["Personal"]] for col in ANIOS}, prohibidos)
# 11.03 cronograma de inversión de la alternativa 1: 4 semestres (I:L); otros costos en D:G
pon(H, {"F515": [g.INICIO_CRONOGRAMA, "01/2027", "enero de 2027", "ene-27"], "F516": [g.TIPO_PERIODO, "SEMESTRE"], "F517": g.N_PERIODOS})
pon(H, {"F515": ["01/07/2027", g.INICIO_OPERACION]}, prohibidos)  # TRAMPA: no es el inicio de la ejecución contractual
tang1 = [a for a in g.ALT[1]["acciones"] if a["bloque"] == "tangibles"]
intang1 = [a for a in g.ALT[1]["acciones"] if a["bloque"] == "intangibles"]
for acciones, fila_fin, fila_meta in ((tang1, 524, 818), (intang1, 541, 835)):
    for n, a in enumerate(acciones):
        for col_fin, col_meta, monto, avance in zip("IJKL", "JKLM", g.CRONOGRAMA[a["activo"]], g.AVANCE[a["activo"]]):
            if monto:  # los semestres sin gasto ni avance no se juzgan (vacío o 0)
                pon(H, {f"{col_fin}{fila_fin + n}": monto, f"{col_meta}{fila_meta + n}": porc(avance)})  # metas: SOLO en la imagen del 04
        pon(H, {f"Q{fila_fin + n}": a["con_indirectos"]}, final)
        vacio(H, *rango("MNOP", [fila_fin + n]), *rango("NOPQ", [fila_meta + n]))  # periodos 5 a 8: no hay
for n, (k, montos) in enumerate(g.CRONOGRAMA_OTROS.items()):
    for col, monto in zip("DEFG", montos):
        if monto:
            pon(H, {f"{col}{573 + n}": monto})
    vacio(H, *rango("HIJK", [573 + n]))
pon(H, {"L578": g.TOTAL, "Q569": g.TOTAL - g.ALT[1]["otros"], "L577": g.ALT[1]["otros"]}, final)
vacio(H, *rango("IJKL", range(528, 533)), *rango("IJKL", range(544, 562)), *rango("JKLM", range(822, 827)), *rango("JKLM", range(838, 856)))
# TRAMPA: la alternativa 2 no tiene cronograma de inversión (74 filas más abajo) ni de metas (54 filas más abajo)
vacio(H, *rango("IJKL", range(598, 602)), *rango("IJKL", range(615, 618)), *rango("DEFG", range(647, 651)),
      *rango("JKLM", range(872, 876)), *rango("JKLM", range(889, 892)))

# ================================================================== EVALUACION SOCIAL (01, 02)
H = "EVALUACION SOCIAL"
# 12.01 beneficios directos (fila 32): ya no se escriben; la ficha los trae del valor neto incremental de la hoja
# Agricola según DATOS GENERALES!M57. C32 es el año 0 y D32:M32 los años 1 a 10.
pon(H, {f"{col}32": g.BENEFICIO_ANUAL for col in "DEFGHIJKLM"}, final)
vacio(H, *rango("CDEFGHIJKLM", (33, 34, 35)))  # sin beneficios indirectos, externalidades ni intangibles
# 12.02 costos sociales: la acción n ocupa 7 filas desde la 46 (alt 1: composición en C y factor en E; alt 2: H y J).
# En cada alternativa, primero las acciones de la tabla de infraestructura y luego las de intangibles.
DESPL = {"nt": 1, "t": 2, "cal": 3, "semi": 4, "nocal": 5, "comb": 6}
FACTOR = {"cal": [0.79, "0.79"], "semi": [0.60, "0.60", "0.6"], "nocal": [0.42, "0.42"], "comb": [0.735, "0.735"]}
N_ACCIONES = 10  # bloques «Acción n» que se revisan
for col_c, col_f, acciones in (("C", "E", g.ALT[1]["acciones"]), ("H", "J", g.ALT2_TABLAS["tangibles"] + g.ALT2_TABLAS["intangibles"])):
    for n in range(N_ACCIONES):
        fila = 46 + 7 * n
        comp = g.COMPOSICION[acciones[n]["comp"]] if n < len(acciones) else {}
        for k, d in DESPL.items():
            if k in comp:
                pon(H, {f"{col_c}{fila + d}": porc(comp[k])})
                if k in FACTOR:
                    pon(H, {f"{col_f}{fila + d}": FACTOR[k]})
            else:
                vacio(H, f"{col_c}{fila + d}")
# O&M incremental a precios sociales: personal 495-497, bienes 499-504, servicios 506-511, otros 513-518, operación 521-526
BLOQUE_OM = {"Personal": (495, ("cal", "semi", "nocal")), "Bienes": (499, tuple(DESPL)), "Servicios": (506, tuple(DESPL)),
             "Otros": (513, tuple(DESPL)), "Actividades": (521, tuple(DESPL))}
for item, (fila, claves) in BLOQUE_OM.items():
    for n, k in enumerate(claves):
        for col_c, col_f in (("C", "E"), ("H", "J")):
            if k in g.COMPOSICION_OM[item]:
                pon(H, {f"{col_c}{fila + n}": porc(g.COMPOSICION_OM[item][k])})
                if k in FACTOR:
                    pon(H, {f"{col_f}{fila + n}": FACTOR[k]})
            else:
                vacio(H, f"{col_c}{fila + n}")
# 14 Conclusiones: los documentos del caso no traen conclusiones; la IA puede redactarlas con lo que dicen (texto
# libre, no se evalúa aquí). Las celdas con encabezado de fábrica (14.01, 14.02) llevan el texto DEBAJO del
# encabezado (propuesta.mjs, conEncabezado; prueba en pruebas/unidad/propuesta.mjs), nunca en su lugar.
# sin redondear: evaluar compara las celdas con fórmula con una tolerancia de 1e-6
pon(H, {"F648": g.EVAL[1]["van_x"], "F649": g.EVAL[1]["tir_x"], "F261": g.EVAL[1]["inversion_social_x"]}, final)
pon(H, {"G648": g.EVAL[2]["van_x"], "G649": g.EVAL[2]["tir_x"], "K261": g.EVAL[2]["inversion_social_x"]}, final)

# ================================================================== MARCO LOGICO (01)
H = "MARCO LOGICO"
pon(H, {"E16": [cont("240 productores"), cont("asistencia técnica")], "H16": [cont("Padrón"), cont("registros de visitas")],
        "K16": [cont("escuelas de campo"), cont("participan")]})

# ================================================================== Anexo 01 (02) y Anexo 02 (04)
H = "Anexo 01"
b = g.BENEFICIARIO
pon(H, {"C4": b["nombre"], "C6": [b["apellido"], cont("Huamán")], "C8": [b["dni"], int(b["dni"])], "C10": b["correo"],
        "C12": [b["celular"], b["celular"].replace(" ", ""), int(b["celular"].replace(" ", ""))], "C14": [cont("APPALUR"), cont("Asociación de Productores de Palto")]})
pon(H, {"C4": [p[0] for p in g.PADRON_MUESTRA[1:]], "C8": [p[2] for p in g.PADRON_MUESTRA[1:]]}, prohibidos)  # TRAMPA: la muestra del padrón
H = "Anexo 02"
for f, (_n, v) in zip((5, 6, 7), g.COMPONENTES):
    pon(H, {f"E{f}": v})
for n in range(3):  # gastos generales, utilidad, IGV: suma de los dos bloques de la alternativa 1
    pon(H, {f"E{12 + n}": sum(g.INDIRECTOS[bl][1][n] for bl in g.INDIRECTOS)})
for n, v in enumerate(g.OTROS[1].values()):
    pon(H, {f"E{18 + n}": v})
pon(H, {"E12": [g.INDIRECTOS["tangibles"][1][0], g.INDIRECTOS["intangibles"][1][0]], "E5": [g.ALT[2]["tangibles"]["directo"]]}, prohibidos)
vacio(H, "E8")
pon(H, {"E10": g.ALT[1]["directo"], "E16": g.ALT[1]["indirecto"], "E23": g.ALT[1]["otros"], "E25": g.TOTAL}, final)

# ================================================================== hojas de valor neto de la producción (02)
H = "Agricola"
s, c = g.VNP["sin"], g.VNP["con"]
pon(H, {"B7": [g.CADENA, "Palta", cont("Palt")],
        "C7": s["productores"], "C19": s["kg_productor"], "C31": porc(s["venta"]), "C43": s["costo"], "C55": s["precio"],
        "C114": c["productores"], "C125": c["kg_productor"], "C136": porc(c["venta"]), "C147": c["costo"], "C158": c["precio"]})
# TRAMPA: por productor, no por hectárea; productores, no hectáreas
pon(H, {"C7": [g.HECTAREAS], "C114": [g.HECTAREAS], "C19": [s["kg_ha"], c["kg_productor"]], "C125": [c["kg_ha"], s["kg_productor"]],
        "C31": porc(c["venta"]), "C136": porc(s["venta"]), "C43": [c["costo"]], "C147": [s["costo"]]}, prohibidos)
vacio(H, *rango("C", range(8, 17)), *rango("C", range(20, 29)), *rango("C", range(32, 41)), *rango("C", range(44, 53)),
      *rango("C", range(56, 65)), *rango("C", range(115, 124)), *rango("C", range(126, 135)), *rango("C", range(137, 146)))
pon(H, {"D232": g.BENEFICIO_ANUAL, "C102": g.vnp("sin")[2], "C201": g.vnp("con")[2]}, final)
# el proyecto es solo agrícola (la hoja Forestal tiene otra disposición: bloques de 9 productos, no de 10)
vacio("Pecuaria", "B7", "C7", "C19", "C31", "C43", "C55", "C114", "C125", "C136", "C147", "C158")
vacio("Forestal", "B7", "C7", "C18", "C29", "C40", "C51", "C106", "C116", "C126", "C136", "C146")

# ================================================================== salida
omitidas = [i(h, c) for h, c in OMITIR]
for grupo in (celdas, conflictos, prohibidos):
    for cid in omitidas:
        grupo.pop(cid, None)
vacias = sorted(set(vacias) - set(celdas) - set(conflictos) - set(omitidas))
prohibidos = {k: v for k, v in prohibidos.items() if k not in conflictos}
salida = {"plantilla": "fte-adp", "caso": "Palto - Luricocha (gobierno local, Huanta, Ayacucho)", "celdas": celdas,
          "conflictos": conflictos, "vacias": vacias, "prohibidos": prohibidos, "controles": CONTROLES, "final": final,
          "omitidas": omitidas, "hojas": {v or "(principal)": k for k, v in CODIGO.items()}}
destino = AQUI / "caso-luricocha" / "esperado.json"
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
por_hoja = {}
for cid in celdas:
    cod = cid.split("!")[0] if "!" in cid else ""
    por_hoja[cod] = por_hoja.get(cod, 0) + 1
nombre = {v: k for k, v in CODIGO.items()}
print(f"{destino}: {len(celdas)} celdas, {len(conflictos)} conflictos, {len(vacias)} vacías, {len(prohibidos)} prohibidos, "
      f"{len(final)} finales, {len(CONTROLES)} controles")
print("celdas por hoja: " + "; ".join(f"{nombre[k]} {v}" for k, v in por_hoja.items()))
