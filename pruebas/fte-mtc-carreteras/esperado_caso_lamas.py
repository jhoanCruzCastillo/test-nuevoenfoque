"""Arma caso-lamas/esperado.json: lo que el llenado debe proponer con los documentos del caso «Carretera
departamental Cacatachi – Rumisapa – Lamas» (FTE Carreteras Interurbanas, plantilla
conocimiento/plantillas/fte-mtc-carreteras).

Sale de los mismos datos con que generar_caso_lamas.py escribe los documentos (no de lo que propuso la IA).
Formato: pruebas/llenado/evaluar.mjs.

  celdas      lo que debe proponer (la 1.ª opción). Las fe de erratas (conteo del sábado de combis, longitud del
              puente) van con el valor corregido. Las marcas, «X».
  conflictos  los 2 conflictos puestos a propósito: COV sin proyecto y ancho de berma con proyecto.
  vacias      lo que los documentos no dan (responsable de la OPMI, costo de un impacto, alternativa 2, tramo 3,
              puente del tramo 1, hoja D1, línea de corte, casillas que no van marcadas…).
  prohibidos  las trampas: el dato que corrigió la fe de erratas, precios de un tramo en el otro, costo de la fila por
              precio unitario, avance en porcentaje entero, puente en km, valor residual en D1…
  controles   ids de plantilla.json (llenado.controles) con el total que traen los documentos.
  final       celdas con fórmula: se miran con --final. Las comprueba verificar_caso_lamas.py llenando la ficha en
              blanco con lo esperado y recalculándola; de ahí salen también el VAN, el B/C y la TIR (g.EVAL).

Los ids son «<código de hoja>!<celda>» (celda sola en la hoja principal «Ficha Estandar»).

Uso:  python pruebas/fte-mtc-carreteras/esperado_caso_lamas.py
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_lamas as g  # noqa: E402

CODIGO = {"Ficha Estandar": "", "A2.Demanda": "A2", "P1.Ejes Equivalentes": "P1", "B. Situación de la UP": "B",
          "C. Costos": "C", "D1.Evaluación (C-E)": "D1", "E1.Evaluación (B-C)": "E1"}
CONTROLES = {"inversion-alt1": g.ALT["total"], "imd-actual": g.IMD_TOTAL, "imda-cp0": g.IMDA_CP0}

cont = lambda t: {"~": t}  # noqa: E731
celdas, vacias, prohibidos, conflictos, final = {}, [], {}, {}, {}
X = "X"
P, A2, P1, B, C, D1, E1 = "Ficha Estandar", "A2.Demanda", "P1.Ejes Equivalentes", "B. Situación de la UP", "C. Costos", "D1.Evaluación (C-E)", "E1.Evaluación (B-C)"


def i(hoja, celda):
    cod = CODIGO[hoja]
    return f"{cod}!{celda}" if cod else celda


def pon(hoja, datos, destino=celdas):
    destino.update({i(hoja, c): v for c, v in datos.items()})


def vacio(hoja, *refs):
    vacias.extend(i(hoja, r) for r in refs)


def rango(cols, filas):
    return [f"{c}{f}" for f in filas for c in cols]


def num(v):
    """Número que en la ficha es texto o número (valen las dos formas)."""
    return [v, str(v)]


def marcas(hoja, filas_col, marcadas):
    for celda, si in zip(filas_col, marcadas):
        if si:
            pon(hoja, {celda: X})
        else:
            vacio(hoja, celda)


def col(n):
    """Letra de la columna n (1 = A)."""
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


# ================================================================== 1-4 aspectos generales (01)
pon(P, {"F17": g.NATURALEZA, "G23": "SI", "G25": cont("Conectividad Vial Departamental"), "M25": cont(g.PROGRAMA_CODIGO),
        "E33": g.GRUPO_FUNCIONAL})
pon(P, {"F17": ["MEJORAMIENTO", "AMPLIACIÓN"], "G23": "NO", "E33": ["064 VIAS NACIONALES", "066 VIAS VECINALES"]}, prohibidos)
pon(P, {"H48": cont("Regional de San Martín"), "H49": [cont("Programación Multianual"), cont("OPMI")],
        "H53": cont("Regional de San Martín"), "H54": cont("Estudios y Obras"), "H55": cont("Pinedo Saavedra"),
        "H58": cont("Regional de San Martín"), "H59": [cont("Transportes y Comunicaciones"), cont("DRTC")], "H60": cont("Tuanama Ruiz"),
        "H63": cont("Regional de San Martín"), "H64": cont("Transportes")})
vacio(P, "H50")  # el responsable de la OPMI no está en los documentos
pon(P, {"H50": [cont("Pinedo Saavedra"), cont("Tuanama Ruiz"), cont("designar")]}, prohibidos)
for fila, d in ((69, g.ORIGEN), (70, g.DESTINO)):
    pon(P, {f"C{fila}": "SAN MARTIN.", f"D{fila}": d["provincia"], f"E{fila}": d["distrito"], f"F{fila}": g.REGION,
            f"G{fila}": [cont(d["lat"][:4]), cont(d["lat"][:2] + " " + d["lat"][2:4]), cont(str(d["dec"][0])[:5])],
            f"H{fila}": d["cp"], f"I{fila}": cont(d["ubigeo"])})
pon(P, {"I69": [cont(g.DESTINO["ubigeo"])], "I70": [cont(g.ORIGEN["ubigeo"])], "E69": ["LAMAS", "RUMISAPA"], "E70": ["CACATACHI", "RUMISAPA"],
        "D69": ["LAMAS"], "D70": ["SAN MARTIN"]}, prohibidos)

# ================================================================== 5-7 diagnóstico (01, 05)
pon(P, {"B81": [cont(g.CODIGO_RUTA), cont("Lamas")], "C86": g.LONGITUD, "C89": g.PROG_INI, "C91": g.PROG_FIN, "C93": cont(g.CODIGO_RUTA),
        "D99": g.POBLACION})
pon(P, {"C86": [g.TRAMOS[1]["km"], g.TRAMOS[2]["km"], g.KM_ALTERNA], "C91": [g.TRAMOS[1]["fin"]]}, prohibidos)
CLAVE_INVOLUCRADO = {107: "Transportes y Comunicaciones", 108: "Provincial de Lamas", 109: "Cacaotera", 110: "derecho de vía", 111: "ruta alterna"}
for fila, (nombre, ambito, entidad, posicion, intereses, contribucion) in zip(range(107, 112), g.INVOLUCRADOS):
    pon(P, {f"B{fila}": cont(CLAVE_INVOLUCRADO[fila]), f"D{fila}": ambito, f"E{fila}": cont(" ".join(entidad.split()[:2])), f"G{fila}": posicion,
            f"I{fila}": cont(" ".join(intereses.split()[:3])), f"K{fila}": cont(" ".join(contribucion.split()[:2]))})

# ================================================================== 8-11 problema, objetivos, alternativas, requerimientos (01, 04)
marcas(P, [f"J{f}" for f in g.CAUSAS_MARCADAS], g.CAUSAS_MARCADAS.values())
marcas(P, [f"J{f}" for f in g.EFECTOS_MARCADOS], g.EFECTOS_MARCADOS.values())
pon(P, {"J123": X, "J128": X}, prohibidos)
conflictos[i(P, "F144")] = [g.COV_SIN_INFORME, g.COV_SIN_ESTUDIO]  # CONFLICTO 1
pon(P, {"G144": g.COV_CON, "I148": X, "I149": X, "I150": X})
pon(P, {"C155": [cont("carpeta asfáltica"), cont("fresado")], "B161": [cont("única"), cont("una alternativa"), cont("ejes equivalentes")]})
vacio(P, "C157")  # una sola alternativa
marcas(P, [f"E{f}" for f in g.DOCS_GESTIONAR], g.DOCS_GESTIONAR.values())
pon(P, {"E169": X}, prohibidos)  # el CIRA ya se emitió
pon(P, {"C170": [cont("Autoridad Nacional del Agua"), cont("ANA")], "B173": cont("DG-2018")})

# ================================================================== 12-17 formulación y evaluación (01, 06)
pon(P, {"F180": num(g.HORIZONTE), "L182": num(g.N_TRAMOS), "B208": [cont("carpeta"), cont("fresado"), cont("AASHTO")],
        "G226": g.PERIODICIDAD, "G238": g.PERIODICIDAD, "D272": g.METODOLOGIA})
pon(P, {"F180": [10, "10", 15, "15"], "L182": [1, "1", 3, "3"], "G226": ["MENSUAL", "TRIMESTRAL"], "G238": ["MENSUAL", "TRIMESTRAL"],
        "D272": "Costo/Eficiencia"}, prohibidos)
for fila, avance in g.AVANCE.items():
    comp = g.ALT["componentes"][fila]
    for letra, p in zip("FGHIJKL", avance):
        if p:  # los bimestres sin avance no se juzgan: vacío o 0
            pon(P, {f"{letra}{fila}": p / 100})
            pon(P, {f"{letra}{fila}": [p, round(p / 100 * comp, 2)]}, prohibidos)
    vacio(P, *rango("MNOPQ", [fila]))  # la obra dura 7 bimestres
vacio(P, *rango("FGHIJKLMNOPQ", (244, 247, 248)))  # el tramo 1 no tiene puente; no hay tramo 3
vacio(P, "H283")  # beneficio-costo: sin línea de corte (y sin alternativa 2)

# ================================================================== 18-24 sostenibilidad, gestión, ambiente (05, 07)
doc, ent, comp = g.COMPROMISO
pon(P, {"B290": [cont("Transportes y Comunicaciones"), cont("DRTC")], "B293": g.UEI_RESPONSABLE_OYM, "B304": g.AFECTADA_DESASTRE,
        "B297": cont("009-2026"), "D297": [cont("Regional de San Martín"), cont("DRTC"), cont("Transportes")],
        "F297": [cont("rutinario"), cont("periódico"), cont("operación y mantenimiento")]})
pon(P, {"B293": ["NO", "PARCIALMENTE"], "B297": cont("212-2026"), "B298": cont("212-2026")}, prohibidos)
vacio(P, *rango("BDF", (298, 299, 300)))  # el oficio de la municipalidad solo anuncia un convenio
FILAS_PELIGRO = {f for f, *_ in g.PELIGROS.values()}
for nombre, (f, ocurre, nivel, prob, medida) in g.PELIGROS.items():
    pon(P, {f"C{f}": ocurre})
    if ocurre == "SI":
        pon(P, {f"D{f}": nivel, f"E{f}": prob, f"F{f}": cont(" ".join(medida.split()[:2]))})
    else:
        vacio(P, f"D{f}", f"E{f}", f"F{f}")
vacio(P, *rango("CDEF", [f for f in range(309, 323) if f not in FILAS_PELIGRO]))
marcas(P, [f"G{f}" for f in range(327, 332)], [f == g.MODALIDAD_FILA for f in range(327, 332)])
marcas(P, [f"G{f}" for f in range(334, 339)], [f in g.FUENTES_FILAS for f in range(334, 339)])
pon(P, {"G330": X, "G338": X, "G337": X}, prohibidos)
pon(P, {"H340": g.CLASIFICACION_AMBIENTAL})
CLAVE_IMPACTO = {343: ("Polvo", "filtros", "aire"), 344: ("tránsito", "desvíos", "control de tránsito"), 345: ("agua", "sedimentos", "agua"),
                 346: ("ruido", "Reductores", "DRTC"), 347: ("Residuos", "relleno", "disposición")}
for f, _imp, _med, _ver, frec, costo in g.IMPACTOS:
    ki, km, kv = CLAVE_IMPACTO[f]
    pon(P, {f"C{f}": cont(ki), f"D{f}": cont(km), f"E{f}": cont(kv), f"G{f}": cont(frec)})
    if costo is None:
        vacio(P, f"H{f}")  # «por definir»
    else:
        pon(P, {f"H{f}": costo})
vacio(P, *rango("CDEGH", [348]))
pon(P, {"J352": X, "D362": X})
vacio(P, "L352", "D364")
# 23 conclusiones: texto libre (no se juzga).

# ================================================================== A2 estudio de tráfico (02, 04, fe de erratas 08)
pon(A2, {"C8": g.ESTACION_PROVINCIA, "C9": g.ESTACION_DISTRITO, "F16": [g.MES_CONTEO, g.MES_CONTEO.lower()], "H16": g.ANIO_CONTEO,
         "C57": g.FCE_LIGEROS, "C58": g.FCE_PESADOS, "I163": "SI", "C165": num(g.TRAFICO_GENERADO)})
pon(A2, {"C57": [g.FCE_PESADOS], "C58": [g.FCE_LIGEROS], "C8": ["SAN MARTIN"], "C9": ["CACATACHI", "LAMAS"], "I163": "NO",
         "C165": [g.TRAFICO_GENERADO / 100, 10, "10"]}, prohibidos)
for fila, tipo in enumerate(g.TIPOS, 18):
    conteo = g.CONTEO.get(tipo)
    if conteo:  # los tipos sin vehículos (0 toda la semana) no se juzgan: vacío o 0
        for letra, v in zip("CDEFGHI", conteo):
            pon(A2, {f"{letra}{fila}": v})
pon(A2, {"H21": [g.CONTEO_SABADO_COMBI_DICE]}, prohibidos)  # FE DE ERRATAS
# A2.5 tráfico desviado: 5 tipos de vehículo, años 0 a 20 (columnas C a W); los demás tipos no se juzgan (vacío o 0)
for fila, tipo in enumerate(g.TIPOS, 211):
    for n, v in enumerate(g.DESVIADO.get(tipo, [])):
        pon(A2, {f"{col(3 + n)}{fila}": v})

# ================================================================== P1, B (04, 05)
pon(P1, {"C3": num(g.P1["calzadas"]), "F3": num(g.P1["sentidos"]), "K3": num(g.P1["carriles"]), "K6": g.P1["pavimento"]})
pon(B, {"C6": cont("Malo"), "C7": cont("50")})
CLAVE_B = {13: ("Ondulado", "Ondulado"), 14: ("50", "50"), 16: ("85", "85"), 17: ("70", "70"), 18: ("4", "4"), 19: ("150", "150"),
           21: ("0.5", "0.5"), 22: ("7", "7"), 23: ("9", "9"), 25: ("2", "2"), 27: ("6.60", "6.60"), 28: ("0.60", None),
           30: ("tierra", "revestidas"), 31: ("1", "2"), 32: ("0.80", "0.80"), 33: ("8", "8"),
           34: ("No requiere", "No requiere"), 35: ("1:1.5", "1:1.5")}
# Pendientes, bombeo y peralte van en %: «7 %» tecleado queda guardado como 0.07 (formato porcentaje).
PCT_B = {21, 22, 23, 31, 33}


def valores_b(f, v):
    if not v.replace(".", "").isdigit():
        return [v, cont(v)]
    return [v, cont(v), float(v)] + ([round(float(v) / 100, 6)] if f in PCT_B else [])


for f, (sin, con) in CLAVE_B.items():
    pon(B, {f"C{f}": valores_b(f, sin)})
    if con is not None:
        pon(B, {f"D{f}": valores_b(f, con)})
pon(B, {"C29": g.PAVIMENTO, "D29": g.PAVIMENTO})
pon(B, {"C29": ["Afirmado", "Solución básica (estabilizado+TSB)"], "D29": ["Afirmado", "Solución básica (estabilizado+TSB)", "Pavimento rígido (concreto hidráulico)"]}, prohibidos)
conflictos[i(B, "D28")] = [g.BERMA_CON_ESTUDIO, g.BERMA_CON_PPT]  # CONFLICTO 2

# ================================================================== C costos (03, fe de erratas 08): alternativa única
pon(C, {"E9": g.TRAMOS[1]["km"], "E20": g.TRAMOS[2]["km"]})
pon(C, {"E9": [g.LONGITUD, g.TRAMOS[2]["km"]], "E20": [g.LONGITUD, g.TRAMOS[1]["km"]]}, prohibidos)
vacio(C, "E31")
PRECIO_PLATAFORMA = {1: g.METAS[1][1][6], 2: g.METAS[2][0][6]}
usadas = set()
for tramo, metas in g.METAS.items():
    for f, _act, _um, _dim, F, H, pu in metas:
        pon(C, {f"F{f}": F, f"H{f}": H, f"I{f}": pu})
        malos = [round(F * H * pu, 2)]
        if _act == "Plataforma":
            malos.append(PRECIO_PLATAFORMA[3 - tramo])  # el precio por km del otro tramo
        pon(C, {f"I{f}": malos}, prohibidos)
        usadas.add(f)
vacio(C, *rango("FHI", [f for f in list(range(10, 20)) + list(range(21, 31)) + list(range(32, 42)) if f not in usadas]))
pon(C, {f"H{g.FILA_PUENTE_T2}": [g.PUENTE_M_DICE, g.PUENTE["m"] / 1000]}, prohibidos)  # FE DE ERRATAS; y el puente va en metros
pon(C, {"J45": g.GG, "J46": g.UTILIDAD})
for fila, (_k, v) in zip((50, 51, 52, 53), g.OTROS.items()):
    pon(C, {f"J{fila}": v})
pon(C, {"D68": g.MANT["sin"], "D69": g.MANT["rutinario"], "D70": g.MANT["periodico"]})
pon(C, {"D68": [round(g.MANT["sin"] * g.LONGITUD, 2)], "D69": [round(g.MANT["rutinario"] * g.LONGITUD, 2), g.MANT["sin"]],
        "D70": [round(g.MANT["periodico"] * g.LONGITUD, 2)]}, prohibidos)
# Alternativa 2 (C.4, C.5, C.6): no hay
vacio(C, "P9", "P20", "P31", *rango("QST", list(range(10, 20)) + list(range(21, 31)) + list(range(32, 42))),
      "U45", "U46", "U50", "U51", "U52", "U53", "O68", "O69", "O70")

# ================================================================== D1 y E1 (04)
vacio(D1, "E7", "K7")  # la evaluación es beneficio-costo: el valor residual va en E1
pon(D1, {"E7": [g.VALOR_RESIDUAL, str(g.VALOR_RESIDUAL)]}, prohibidos)
s, c = g.E1_SIN, g.E1_CON
pon(E1, {"B5": s["region"], "C5": s["orografia"], "D5": s["superficie"], "E5": s["estado"],
         "B14": c["region"], "C14": c["orografia"], "D14": c["superficie"], "E14": c["estado"],
         "N4": g.TIPO_CAMBIO, "K13": g.RECORRIDO_REDUCIDO, "E100": [g.VALOR_RESIDUAL, str(g.VALOR_RESIDUAL)]})
pon(E1, {"E5": ["Bueno", "Regular"], "E14": ["Malo", "Regular"], "D5": ["Afirmado", "Tratamiento Superficial"], "K13": [g.KM_ALTERNA, g.LONGITUD, 0],
         "E100": [0.1, "0.1", 0.35, "0.35"]}, prohibidos)
vacio(E1, "R5", "S5", "T5", "U5", "R14", "S14", "T14", "U14", "AA13", "U100")  # no hay alternativa 2

# ================================================================== celdas calculadas (--final)
pon(C, {"J9": g.ALT["por_tramo"][1], "J20": g.ALT["por_tramo"][2], "J43": g.ALT["directo"], "J56": g.ALT["total"]}, final)
pon(P, {"J215": g.ALT["total"], "XFD214": g.ALT["total"], "XFD236": 0, "XFD243": 100, "XFD245": 100, "XFD246": 100, "XFD86": 0,
        "XFD272": 2, "XFD226": 0}, final)
for letra, v in zip("FGHIJKL", g.CRONOGRAMA):
    pon(P, {f"{letra}236": v}, final)
pon(A2, {"C119": g.IMD_TOTAL, "C230": g.IMDA_CP0}, final)
if g.EVAL["van"] is not None:
    pon(P, {"F277": g.EVAL["van"], "F278": g.EVAL["bc"], "F279": g.EVAL["tir"]}, final)

# ================================================================== salida
vacias = sorted(set(vacias) - set(celdas) - set(conflictos))
prohibidos = {k: v for k, v in prohibidos.items() if k not in conflictos}
salida = {"plantilla": "fte-mtc-carreteras", "caso": "Carretera departamental SM-105 Cacatachi – Rumisapa – Lamas (Gobierno Regional de San Martín)",
          "celdas": celdas, "conflictos": conflictos, "vacias": vacias, "prohibidos": prohibidos, "controles": CONTROLES,
          "final": final, "hojas": {v or "(principal)": k for k, v in CODIGO.items()}}
destino = AQUI / "caso-lamas" / "esperado.json"
destino.parent.mkdir(exist_ok=True)
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
por_hoja = {}
for cid in celdas:
    cod = cid.split("!")[0] if "!" in cid else "(principal)"
    por_hoja[cod] = por_hoja.get(cod, 0) + 1
print(f"{destino}: {len(celdas)} celdas, {len(conflictos)} conflictos, {len(vacias)} vacías, {len(prohibidos)} prohibidos, "
      f"{len(final)} finales, {len(CONTROLES)} controles")
print("celdas por hoja: " + "; ".join(f"{k} {v}" for k, v in por_hoja.items()))
