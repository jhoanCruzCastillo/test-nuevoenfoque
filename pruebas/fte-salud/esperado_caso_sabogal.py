"""Arma caso-sabogal/esperado.json: lo que el llenado debe proponer con los documentos del caso Sabogal.

Sale de los mismos datos con que generar_caso_sabogal.py escribe los documentos (no de lo que propuso la IA),
ubicados en las celdas del formato FTE Salud (fte-salud). Formato del esperado: ver pruebas/llenado/evaluar.mjs.

Uso:  python pruebas/fte-salud/esperado_caso_sabogal.py
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_sabogal as g  # noqa: E402

cont = lambda t: {"~": t}  # noqa: E731  la propuesta contiene este texto
celdas, vacias, prohibidos, conflictos = {}, [], {}, {}
social = lambda c: int(f"{c * g.FACTOR_SOCIAL:.0f}")  # noqa: E731  como lo escribe el documento 07

# ---------------------------------------------------------------- Sección A
celdas.update({"A!C6": cont("TODO EL ESTABLECIMIENTO"), "A!C10": cont("NO SE DUPLICA"), "A!K12": ["Si", "Sí"],
               "A!C16": cont("PARTIDA REGISTRAL"), "A!C20": cont("CUMPLE CON DISPOSICIONES"),
               "A!I20": cont("DESTINADO A SALUD")})

# ---------------------------------------------------------------- B, C, D (hoja principal)
celdas.update({"I5": "MEJORAMIENTO Y AMPLIACIÓN", "C69": g.ES["renipress"], "Q21": "DISTRITAL", "W69": g.ES["localidad"]})
for col, (pliego, nombre, resp) in {
        "K": ("Gobierno Regional de Cajamarca", "Oficina de Programación Multianual", "Lucía Fernanda Paredes"),
        "AB": ("Gobierno Regional de Cajamarca", "Programa Regional de Infraestructura", "Daniela Rocío Terrones")}.items():
    celdas.update({f"{col}29": "GOBIERNOS REGIONALES", f"{col}30": pliego, f"{col}31": cont(nombre), f"{col}32": cont(resp)})
celdas.update({"K35": "GOBIERNOS REGIONALES", "K36": "Gobierno Regional de Cajamarca", "K37": cont("Unidad Formuladora"),
               "K38": cont("Marco Antonio Chávez"), "K39": cont("Javier Enrique Alcántara")})

# ---------------------------------------------------------------- E1.1.1 área de influencia
LOCALIDADES = [(g.ES["localidad"], g.ES["lat"], g.ES["lon"]), ("Malat", -7.1494699, -78.06018346),
               ("Liclíconga", -7.27189469, -77.91045089), ("Tinyayoc", -7.19671903, -78.04436809),
               ("Huagal", -7.30187383, -78.02057603), ("Matibamba", -7.35684375, -77.89182955)]
for i, (loc, lat, lon) in enumerate(LOCALIDADES):
    celdas.update({f"Q{48 + i}": loc, f"U{48 + i}": lat, f"X{48 + i}": lon})
celdas.update({"AB49": "SIERRA", "AE49": "RURAL", "AF60": [g.TASA, g.TASA * 100]})

# ---------------------------------------------------------------- E1.1.3.2 producción (3 filas en el formato)
for f, (serv, (unidad, valores)) in zip((73, 74, 75), list(g.PRODUCCION.items())[:3]):
    celdas.update({f"C{f}": cont(serv.split(" (")[0]), f"I{f}": unidad})
    celdas.update({f"{c}{f}": v for c, v in zip("KLMNO", valores)})

# ---------------------------------------------------------------- E1.1.3.3 cumplimiento de NTS (documento 04)
for f, (n, b, r, m, estado) in {91: (9, 1, 3, 5, "Adobe 1988"), 92: (46, 12, 18, 16, "Equipos con más de 10 años"),
                                 93: (14, 14, 0, 0, "2 médicos"), 94: (2, 0, 1, 1, "Tópico compartido"),
                                 97: (1, 0, 0, 1, "Ambiente improvisado"), 106: (1, 0, 1, 0, "Farmacia de 8 m2")}.items():
    celdas.update({f"O{f}": n, f"P{f}": b, f"Q{f}": r, f"R{f}": m, f"S{f}": cont(estado)})
# Las demás UPSS no tienen diagnóstico en el documento
for f in (95, 96, 98, 99, 100, 101, 102, 103, 104, 105, 107):
    vacias += [f"O{f}", f"P{f}", f"Q{f}", f"R{f}"]

# ---------------------------------------------------------------- E1.1.3.4 oferta sin proyecto
celdas["D118"] = cont("recursos humanos")
FILA_OFERTA = {"Medicina General": 121, "Consultorio CRED": 131, "Control Pre Natal": 140, "Odontología General": 146}
for o in g.OFERTA:
    f = FILA_OFERTA[o[0]]
    oferta, h1, _h2, _h3, _h4, h5, i1, _i2, _i3, i4, e1, _e2, _e3, e4 = o[1:]
    celdas.update({f"M{f}": oferta, f"N{f}": h1, f"R{f}": h5, f"T{f}": i1, f"W{f}": i4, f"Z{f}": e1, f"AC{f}": e4})
for f in (122, 123, 124, 125, 130, 132, 141, 144, 145):  # servicios que el documento no evalúa
    vacias.append(f"M{f}")

# ---------------------------------------------------------------- E1.2 / E1.3
celdas.update({"D166": cont("Inadecuada e insuficiente prestación"), "J175": cont("Adecuada y suficiente prestación"),
               "K179": 8640, "M179": g.POB_TOTAL, "O179": cont("HIS")})
celdas.update({"J185": cont("Construcción"), "J190": cont("equipos biomédicos"), "J197": cont("vehículo")})

# ---------------------------------------------------------------- E2.1 horizonte (alternativa 1, documento 07)
for f, k in zip((212, 213, 214, 217, 218, 219), g.MESES):
    celdas[f"N{f}"] = g.MESES[k]
celdas["N221"] = 120
# 01 da 16 meses de «ejecución física» (contratación + obra + liquidación): la obra son 12 (07).

# ---------------------------------------------------------------- E2.4.1 ambientes con proyecto (PMF)
FILA_PMF = {"Consultorio de Medicina General": 402, "Teleconsultorio": 404, "Consultorio CRED": 416,
            "Sala de Inmunizaciones": 417, "Sala de Estimulación Temprana": 418,
            "Prevención y Control de Tuberculosis": 419, "Atención Integral y Consejería del Adolescente": 421,
            "Control Prenatal": 425, "Planificación Familiar": 426, "Psicoprofilaxis": 427,
            "Consultorio de Psicología": 429, "Consultorio de Nutrición": 430, "Consultorio de Odontología General": 431,
            "Tópico de Procedimientos de Consulta Externa": 433, "Tópico de Urgencias y Emergencias": 435,
            "Sala de Procedimientos de Enfermería": 439, "Sala de Observación": 440, "Toma de Muestras": 442,
            "Laboratorio de Hematología": 443, "Laboratorio de Bioquímica": 444, "Sala de Ecografía General": 450,
            "Dispensación y Expendio": 452, "Sala de Salud Familiar y Comunitaria": 455}
for amb, n in g.PMF:
    celdas[f"V{FILA_PMF[amb]}"] = n
# Sección I: la misma lista (Laboratorio de Bioquímica no tiene celda ahí)
FILA_I = {"Consultorio de Medicina General": 12, "Teleconsultorio": 14, "Consultorio CRED": 26,
          "Sala de Inmunizaciones": 27, "Sala de Estimulación Temprana": 28, "Prevención y Control de Tuberculosis": 29,
          "Atención Integral y Consejería del Adolescente": 31, "Control Prenatal": 35, "Planificación Familiar": 36,
          "Psicoprofilaxis": 37, "Consultorio de Psicología": 39, "Consultorio de Nutrición": 40,
          "Consultorio de Odontología General": 41, "Tópico de Procedimientos de Consulta Externa": 43,
          "Tópico de Urgencias y Emergencias": 45, "Sala de Procedimientos de Enfermería": 49, "Sala de Observación": 50,
          "Toma de Muestras": 52, "Laboratorio de Hematología": 53, "Sala de Ecografía General": 60,
          "Dispensación y Expendio": 62, "Sala de Salud Familiar y Comunitaria": 65}
for amb, n in g.PMF:
    if amb in FILA_I:
        celdas[f"I!N{FILA_I[amb]}"] = n
vacias += ["I!N13", "I!N42", "I!N57", "I!N67"]  # salud mental, odontología con Rx, anatomía patológica, desinfección

# ---------------------------------------------------------------- E2.4.2 sistema constructivo e impactos
celdas.update({"I476": "CONVENCIONAL", "D478": cont("Concreto armado")})
IMPACTOS = {486: ("Negativo", "Si"), 487: ("Negativo", "Si"), 488: ("Negativo", "Si"), 489: ("Positivo", "No"),
            492: ("Negativo", "Si"), 493: ("Negativo", "Si")}
for f, (tipo, med) in IMPACTOS.items():
    celdas.update({f"N{f}": "X", f"O{f}": tipo, f"P{f}": med})
    celdas.update({f"ALT2!N{f - 459}": "X", f"ALT2!O{f - 459}": tipo, f"ALT2!P{f - 459}": med})
RIESGOS = [("Desastre", "Sismo", "Alto", "Muro de contención", 64800),
           ("Cambio Climático", "Lluvias intensas", "Medio", "Drenaje fluvial", 38500),
           ("Social", "Oposición", "Bajo", "Sensibilización", 6000)]
for i, (tipo, desc, imp, med, costo) in enumerate(RIESGOS):
    celdas.update({f"C{497 + i}": tipo, f"G{497 + i}": cont(desc), f"P{497 + i}": imp, f"S{497 + i}": cont(med)})
    celdas.update({f"C{679 + i}": tipo, f"I{679 + i}": cont(desc), f"U{679 + i}": imp, f"AB{679 + i}": costo})
    # La medida de E3.2 sale de una lista por fila: "Drenaje fluvial" no está en la de X680, así que queda vacía
    # (la ficha no acepta otro texto); las otras dos sí están en su lista.
    if med == "Drenaje fluvial":
        vacias.append(f"X{679 + i}")
    else:
        celdas[f"X{679 + i}"] = cont(med)

# ---------------------------------------------------------------- E2.4.3 metas
celdas.update({"T507": 17, "X507": 1245, "T508": 3, "X508": 186, "T509": 3, "X509": 92, "X519": 1650, "X520": 320,
               "T521": 186, "T530": 1, "T531": 4})
prohibidos.update({"T507": "Consultorio", "T508": "Ambiente", "T509": "Ambiente", "R521": "Equipamiento"})
# El mobiliario viene junto (clínico y administrativo: 412): no se puede repartir entre las dos filas
vacias += ["T525", "T526"]
# Filas 510-517 (otras UPSS): la tabla de metas del 07 no las trae, pero su PMF sí da la cantidad de ambientes
# (Sala de Ecografía General 1…): proponer esa cantidad como meta es razonable, así que T no se revisa. El
# tamaño (m2) de esas filas no está en ningún documento: X debe quedar vacía.
for f in range(510, 518):
    vacias += [f"X{f}"]

# ---------------------------------------------------------------- E2.4.4.2 costos (documento 07)
FILA_COSTO = {"Construcción Consulta Externa (UPSS)": 538, "Construcción Atención de Urgencias y Emergencias": 539,
              "Construcción Patología Clínica (toma de muestras y laboratorio)": 540, "Construcción Farmacia (dispensación)": 543,
              "Construcción Salud Familiar y Comunitaria": 544, "Construcción Desinfección y Esterilización": 545,
              "Obras exteriores (cerco, veredas, estacionamiento)": 550, "Plan de contingencia (habilitación temporal)": 551,
              "Equipos biomédicos": 552, "Equipos complementarios": 553, "Equipos electromecánicos": 554, "Instrumental": 555,
              "Mobiliario clínico": 556, "Mobiliario administrativo": 557, "Equipos informáticos": 558,
              "Vehículo (ambulancia rural tipo I)": 559, "Plan de mantenimiento preventivo y correctivo": 561,
              "Campañas de difusión de la cartera de servicios": 562}
for nombre, c in g.COSTOS + g.EQUIPOS + g.INTANGIBLES:
    if nombre in FILA_COSTO:  # «Servicios generales y administración» puede ir en 546 o 547
        celdas.update({f"U{FILA_COSTO[nombre]}": c, f"W{FILA_COSTO[nombre]}": social(c)})
for f, c in {564: g.EXPEDIENTE, 565: g.EXP_CONT, 566: g.SUPERVISION, 567: g.SUP_CONT, 568: g.LIQUIDACION}.items():
    celdas.update({f"U{f}": c, f"W{f}": social(c)})
vacias += ["U541", "U542", "U548"]  # anatomía patológica, ecografía, servicios complementarios: no hay costo
celdas.update({"Y538": g.INICIO_ET, "AA538": "30/07/2027", "AC538": g.INICIO_OBRA, "AE538": "30/09/2028",
               "AC566": "01/10/2027", "AE566": "30/09/2028", "AC568": "01/10/2028", "AE568": "30/11/2028"})
vacias += ["AC565", "AE565", "AC567", "AE567"]  # el documento no fecha el plan de contingencia

# ---------------------------------------------------------------- E2.4.4.3 cronograma (07 manda: fecha exacta)
celdas.update({"I575": g.INICIO_OBRA, "I576": "meses", "I577": 12})

# ---------------------------------------------------------------- E2.4.4.5 operación y mantenimiento
ANIOS = ["I", "K", "M", "O", "Q", "S", "U", "W", "Y", "AA"]
for f, v in zip((624, 625, 626, 627), g.OM.values()):
    celdas.update({f"{c}{f}": v for c in ANIOS})
    vacias += [f"AC{f}", f"AD{f}", f"AF{f}"]  # horizonte de 10 años
for f, v in ((632, g.MANT["Infraestructura"]), (633, g.MANT["Equipamiento"])):
    celdas.update({f"{c}{f}": v for c in ANIOS})
    vacias += [f"AC{f}", f"AD{f}", f"AF{f}"]

# ---------------------------------------------------------------- E3 / F
celdas.update({"P671": cont("Unidad Ejecutora 401"), "T673": cont("018-2026"), "S675": 1.12,
               "J699": cont("Indirecta"), "J703": "RECURSOS ORDINARIOS", "H711": "X", "C716": cont("alternativa 1"),
               "O747": "14/08/2026"})
vacias += ["H713"]  # no viable

# ---------------------------------------------------------------- Alt 2
celdas.update({"ALT2!M17": "NO CONVENCIONAL", "ALT2!D19": cont("metálica"), "ALT2!I117": "01/10/2027",
               "ALT2!I118": "meses", "ALT2!I119": 10, "ALT2!T48": 17, "ALT2!X48": 1245, "ALT2!T49": 3, "ALT2!X49": 186,
               "ALT2!T50": 3, "ALT2!X50": 92})
for i, (tipo, desc, imp, med, costo) in enumerate(RIESGOS):
    celdas.update({f"ALT2!C{38 + i}": tipo, f"ALT2!G{38 + i}": cont(desc), f"ALT2!P{38 + i}": imp})
# Del costo de la alternativa 2 solo hay el total (15 284 600): no se reparte en los componentes
for f in range(80, 111):
    vacias += [f"ALT2!U{f}"]

# ---------------------------------------------------------------- Sección G
celdas.update({"G!D7": "Estructurada", "G!E7": cont("San Marcos"), "G!D8": cont("Acta"),
               "G!F9": int(g.ZONA["ubigeo"]), "G!F10": int(g.ES["ubigeo"])})
COLS_EDAD = ["I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z", "AA", "AB",
             "AC", "AD", "AE", "AF", "AG", "AH", "AI", "AJ", "AK", "AL", "AM", "AN", "AO"]
celdas["G!C19"] = g.ES["renipress"]
celdas.update({f"G!{c}19": v for c, v in zip(COLS_EDAD, g.POBLACIONES[g.ES["renipress"]])})
celdas.update({f"G!{c}19": v for c, v in zip(["AP", "AQ", "AR", "AS", "AT", "AV", "AW", "AX", "AY"], g.ESPECIALES.values())})
for i, v in enumerate(g.VINCULADOS):
    f = 24 + i
    celdas[f"G!C{f}"] = v[0]
    celdas.update({f"G!{c}{f}": x for c, x in zip(COLS_EDAD, g.POBLACIONES[v[0]])})
# G2.1 referencias actuales del ES (fila 44) y sus tres establecimientos de referencia
celdas.update({"G!J42": g.ZONA["renipress"], "G!S42": "00004535", "G!AB42": "00004418", "G!C44": g.ES["renipress"],
               "G!H44": "1 h 40 min", "G!I44": "48 km", "G!L44": "X", "G!M44": "X", "G!O44": "X", "G!P44": "X",
               "G!Q44": "3 h 30 min", "G!R44": "112 km", "G!T44": "X", "G!W44": "X",
               "G!Z44": "4 h 10 min", "G!AA44": "125 km", "G!AC44": "X",
               "G!J49": "Afirmado", "G!S49": "Pista", "G!AC49": "Afirmado",
               "G!J50": "Celular del ES", "G!N50": "Ambulancia ES", "G!S50": "Celular del ES", "G!W50": "Ambulancia ES",
               "G!AC50": "Radio", "G!AH50": "Ambulancia Municipal"})
vacias += ["G!J44", "G!K44", "G!N44", "G!S44", "G!U44", "G!V44", "G!X44", "G!Y44", "G!AB44", "G!AD44"]
# G2.2 referencias proyectadas: los vinculados al ES (puerta de entrada)
for i, v in enumerate(g.VINCULADOS):
    f = 58 + i
    celdas.update({f"G!C{f}": v[0], f"G!H{f}": [v[4], f"{v[4]} min"], f"G!I{f}": [v[3], f"{v[3]} km"],
                   f"G!J{f}": "X", f"G!L{f}": "X", f"G!O{f}": "X"})
    vacias += [f"G!K{f}", f"G!M{f}", f"G!N{f}", f"G!P{f}"]
# G2.3 cartera actual: columnas E (zona sanitaria), F-J (vinculados), K (el ES)
CARTERA = {104: "X.....X", 106: "X......", 114: "XXXXXXX", 116: "XXXXXXX", 118: "XXXXXXX", 120: "X.....X", 122: "X.....X",
           126: "XXX...X", 128: "X.....X", 130: "X......", 132: "X.....X", 134: "X......", 136: "X......", 138: "X.....X",
           140: ".XXXXX."}
for f in range(104, 142):
    if f == 112:  # PEDIATRIA repetida en el formato: no se juzga
        continue
    marcas = CARTERA.get(f, ".......")
    for col, m in zip("EFGHIJK", marcas):
        if m == "X":
            celdas[f"G!{col}{f}"] = "X"
        else:
            vacias.append(f"G!{col}{f}")
# G2.4 y G2.5
celdas.update({"G!E147": g.ZONA["renipress"], "G!J147": "1 h 40 min", "G!E148": "00034461", "G!J148": "1 h 45 min"})
total_morb = sum(n for _, n in g.MORBILIDAD) + g.OTRAS_CAUSAS
for i, (causa, n) in enumerate(g.MORBILIDAD):
    f = 152 + i
    celdas.update({f"G!B{f}": i + 1, f"G!C{f}": cont(causa[:25]), f"G!F{f}": n, f"G!G{f}": round(n / total_morb * 100, 1)})
    vacias.append(f"G!L{f}")  # tasas de mortalidad: no están
celdas.update({"G!F162": g.OTRAS_CAUSAS, "G!G162": round(g.OTRAS_CAUSAS / total_morb * 100, 1)})
REFS = [("Parto institucional", 64), ("Dolor abdominal agudo", 41), ("Traumatismos", 37),
        ("Neumonía en menores de 5 años", 22), ("Hipertensión inducida por el embarazo", 15)]
# G2.1.2: encabezado en la fila 91, causas desde la 92 (la 100 es el total).
for i, (causa, n) in enumerate(REFS):
    celdas.update({f"G!B{92 + i}": i + 1, f"G!C{92 + i}": cont(causa), f"G!E{92 + i}": n})
vacias += [f"G!{c}{f}" for f in range(92 + len(REFS), 100) for c in "BCE"]
# G3
celdas.update({f"G!{c}169": v for c, v in zip("FGHIJ", g.PRODUCCION["Medicina General"][1])})
celdas.update({f"G!{c}170": 0 for c in "FGHIJ"})
vacias += [f"G!{c}171" for c in "FGHIJ"]

# ---------------------------------------------------------------- Sección H (documento 04)
AMB_H = {8: ("Salud mental", 1, 11), 17: ("Medicina general", 0, 0), 19: ("CRED", 1, 9.5), 27: ("Planificación familiar", 1, 10.2),
         33: (None, 1, 12), 37: ("Tópico", 1, 10), 49: (None, 1, 6)}
for f, (con, n, area) in AMB_H.items():
    celdas.update({f"H!E{f}": n, f"H!F{f}": area})
    if con:
        celdas[f"H!D{f}"] = cont(con)
    else:
        vacias.append(f"H!D{f}")  # exclusivo, o el documento no dice con qué es funcional
prohibidos.update({"H!D33": "Exclusivo", "H!D46": "Exclusivo", "H!D49": "Funcional", "H!F49": 1})
# Grado de seguridad: el documento evalúa solo el bloque de consulta externa (Bajo = 0, Medio = 0.5)
GRADOS = ["Bajo", "Bajo", "Bajo", "Bajo", "Bajo", "Medio", "Medio", "Bajo", "Bajo", "Bajo", "Medio"]  # filas 58-68
for f, grado in zip(range(58, 69), GRADOS):
    celdas[f"H!{'G' if grado == 'Bajo' else 'H'}{f}"] = 0 if grado == "Bajo" else 0.5
    vacias += [f"H!{'H' if grado == 'Bajo' else 'G'}{f}", f"H!I{f}"]  # una sola columna por fila
for bloque in (range(75, 86), range(94, 105), range(112, 123)):  # otras UPSS: sin evaluación
    for f in bloque:
        vacias += [f"H!G{f}", f"H!H{f}", f"H!I{f}"]
for f in list(range(58, 69)) + list(range(75, 86)) + list(range(94, 105)) + list(range(112, 123)):
    vacias += [f"H!T{f}", f"H!U{f}", f"H!V{f}"]

# ---------------------------------------------------------------- Sección J (documentos 05 y 06)
# J!E14: lo que identifica la partida es su número (con o sin «Partida Registral N°» delante)
celdas.update({"J!E13": ["Sí", "Si", cont("libre disponibilidad")], "J!F14": "X", "J!E14": cont("11028745"),
               "J!J24": 58.4, "J!J25": 62.1, "J!J26": 57.3, "J!J27": 63.5, "J!H40": "X", "J!H42": "X",
               "J!I77": "X"})
prohibidos["J!E13"] = cont("Cumple con las disposiciones")
FILA_PELIGRO = {"Sismos": 48, "Heladas": 50, "Lluvias intensas": 55, "Huaicos": 57, "Deslizamientos": 58, "Inundaciones": 60}
for nombre, existe, nivel, antecedentes, medida in g.PELIGROS[1:]:
    f = FILA_PELIGRO[nombre]
    celdas.update({f"J!D{f}": existe, f"J!E{f}": nivel, f"J!F{f}": antecedentes})
    if medida != "-":
        celdas[f"J!O{f}"] = cont(medida.split(",")[0].split(" en ")[0])

# ---------------------------------------------------------------- controles (totales que calcula la ficha)
controles = {"costo-total": g.TOTAL, "costo-total-social": int(f"{g.TOTAL * g.FACTOR_SOCIAL:.0f}"),
             "alt2-costo-total": 15284600}

salida = {"plantilla": "fte-salud", "caso": "C.S. José Sabogal (I-3)", "celdas": celdas, "conflictos": conflictos,
          "vacias": sorted(set(vacias) - set(celdas)), "prohibidos": prohibidos, "controles": controles}
destino = AQUI / "caso-sabogal" / "esperado.json"
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{destino}: {len(celdas)} celdas, {len(salida['vacias'])} vacías, {len(prohibidos)} prohibidos")
