"""Arma caso-manchay/esperado.json: lo que el llenado debe proponer con los documentos del caso Manchay.

Sale de los mismos datos con que generar_caso_manchay.py escribe los documentos (no de lo que propuso la IA),
ubicados en las celdas del formato FTE Salud (fte-salud). Formato del esperado: ver pruebas/llenado/evaluar.mjs.

  celdas      lo que debe proponer (la 1ª opción). La fe de erratas (remuneraciones de O&M) va aquí con el valor
              corregido.
  conflictos  los 3 conflictos puestos a propósito: deben salir marcados, con las dos opciones.
  vacias      lo que los documentos no dan (filas o columnas de tablas que no aplican, alternativa 1 sin
              contingencia, precio social de la alternativa 2, bloques de seguridad no evaluados…).
  prohibidos  las trampas: una parte tomada por total, actual vs con proyecto, rótulos copiados en cantidades.

Uso:  python pruebas/fte-salud/esperado_caso_manchay.py
"""
import json
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_manchay as g  # noqa: E402

cont = lambda t: {"~": t}  # noqa: E731  la propuesta contiene este texto
minutos = lambda n: [n, f"{n} min"]  # noqa: E731
km = lambda n: [n, f"{n} km"]  # noqa: E731
celdas, vacias, prohibidos, conflictos = {}, [], {}, {}


def sin_tildes(t):
    return unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()


def nombre(resp):
    """«Econ. Carmen Rosa Villanueva Ibárcena» -> «Carmen Rosa Villanueva» (sin título ni 2º apellido)."""
    return " ".join(resp.split(". ", 1)[1].split()[:3])


# ---------------------------------------------------------------- Sección A (resumen 01)
celdas.update({"A!C6": "SE INCREMENTARA LA CAPACIDAD DE ATENCIÓN EN MÁS DEL 20%",
               "A!C10": "LA INVERSIÓN NO SE DUPLICA CON OTRO PI O IOARR", "A!K12": ["Si", "Sí"],
               "A!C16": "ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE TRANSFERENCIA",
               "A!C20": "CUMPLE CON CRITERIOS DE LOCALIZACIÓN DE TERRENO NUEVO",
               "A!I20": "SE PREVÉ PROPUESTA DE ZONIFICACIÓN URBANA"})
# Es transferencia (no cesión en uso) y la partida sigue a nombre de la municipalidad (no del MINSA)
prohibidos.update({"A!C16": ["ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE CESIÓN EN USO",
                             "PARTIDA REGISTRAL A NOMBRE DEL GOBIERNO REGIONAL O DEL MINSA"],
                   "A!I20": "TERRENO DESTINADO A SALUD"})

# ---------------------------------------------------------------- B, C, D (hoja principal, 01)
celdas.update({"I5": "AMPLIACIÓN", "C69": g.ES["renipress"], "Q21": "LOCAL", "W69": cont(g.ES["localidad"])})
for col, (pliego, organo, resp) in {"K": g.OPMI, "AB": g.UEI}.items():
    celdas.update({f"{col}29": "SALUD", f"{col}30": cont(pliego), f"{col}31": cont(organo.split(" – ")[0].replace(" del MINSA", "")),
                   f"{col}32": cont(nombre(resp))})
celdas.update({"K35": "SALUD", "K36": cont(g.UF[0]), "K37": cont("Unidad Formuladora"), "K38": cont(nombre(g.UF[2])),
               "K39": cont(nombre(g.FORMULADOR))})

# ---------------------------------------------------------------- E1.1.1 área de influencia y E1.1.2 tasa
LOCALIDADES = [(g.ES["localidad"], g.ES["lat"], g.ES["lon"])] + [(v[3], v[4], v[5]) for v in g.VINCULADOS]
for i, (loc, lat, lon) in enumerate(LOCALIDADES):
    celdas.update({f"Q{48 + i}": cont(loc), f"U{48 + i}": lat, f"X{48 + i}": lon})
vacias += ["Q53", "U53", "X53"]  # solo 5 localidades
celdas.update({"AB49": "LIMA y CALLAO", "AE49": "URBANA"})
prohibidos["AB49"] = "COSTA"
# CONFLICTO 1: INEI (01) vs DIRIS (03)
conflictos["AF60"] = [[g.TASA_INEI, g.TASA_INEI * 100], [g.TASA_DIRIS, g.TASA_DIRIS * 100]]

# ---------------------------------------------------------------- E1.1.3.2 producción: las 3 UPSS del ES (no los vinculados)
for f, (serv, (unidad, valores)) in zip((73, 74, 75), g.PRODUCCION_ES.items()):
    celdas.update({f"C{f}": cont(serv.split(" (")[0]), f"I{f}": unidad})
    celdas.update({f"{c}{f}": v for c, v in zip("KLMNO", valores)})

# ---------------------------------------------------------------- E1.1.3.3 cumplimiento de NTS (05)
FILA_NTS = {("UPSS Consulta Externa", "Infraestructura"): 91, ("UPSS Consulta Externa", "Equipamiento"): 92,
            ("UPSS Consulta Externa", "Recursos humanos"): 93, ("Atención de Urgencia y Emergencia", "Infraestructura"): 94,
            ("Atención de Urgencia y Emergencia", "Equipamiento"): 95,
            ("Actividad de pruebas rápidas y toma de muestras", "Infraestructura"): 97,
            ("Actividad de atención con medicamentos", "Infraestructura"): 106}
for upss, factor, n, b, r, m, _estado, clave in g.NTS:
    f = FILA_NTS[(upss, factor)]
    celdas.update({f"O{f}": n, f"P{f}": b, f"Q{f}": r, f"R{f}": m, f"S{f}": cont(clave)})
for f in range(91, 115):  # las demás filas (UPSS / factores) no tienen diagnóstico
    if f not in FILA_NTS.values():
        vacias += [f"O{f}", f"P{f}", f"Q{f}", f"R{f}", f"S{f}"]

# ---------------------------------------------------------------- E1.1.3.4 oferta sin proyecto (05)
celdas["D118"] = cont(g.FACTOR_OPTIMIZADO)
FILA_OFERTA = {"Medicina General": 121, "Medicina Familiar": 123, "Control Pre Natal": 140, "Odontología General": 146,
               "Tópico de Urgencias y Emergencias": 149}
for o in g.OFERTA:
    f = FILA_OFERTA[o[0]]
    oferta, h1, _h2, _h3, _h4, h5, i1, _i2, _i3, i4, e1, _e2, _e3, e4 = o[1:]
    celdas.update({f"M{f}": oferta, f"N{f}": h1, f"R{f}": h5, f"T{f}": i1, f"W{f}": i4, f"Z{f}": e1, f"AC{f}": e4})
vacias += [f"M{f}" for f in range(121, 158) if f not in FILA_OFERTA.values()]  # servicios sin oferta en el documento

# ---------------------------------------------------------------- E1.2 / E1.3 (01)
celdas.update({"D166": cont("Limitada capacidad resolutiva"), "J175": cont("Adecuada capacidad resolutiva"),
               "C179": g.INDICADOR[0], "K179": g.INDICADOR[1], "M179": g.INDICADOR[2], "O179": cont("HIS"),
               "K203": cont("terreno nuevo"), "T203": cont("terreno actual")})
celdas.update({"J185": "Construcción de infraestructura en terreno nuevo", "J186": "Construcción de cerco perimétrico",
               "U185": "Construcción de infraestructura en terreno actual",
               "U186": "Habilitación o adecuacion temporal (contingencia)"})
vacias += ["J187", "J188", "J189", "U187", "U188", "U189"]
EQUIPAMIENTO = ["Adquisición de equipos biomédicos", "Adquisición de equipos complementarios",
                "Adquisición de equipos electromecánicos", "Adquisición de instrumental", "Adquisición de mobiliario clínico",
                "Adquisición de mobiliario administrativo", "Adquisición de equipos informáticos"]
for i, accion in enumerate(EQUIPAMIENTO):  # la alternativa 2 tiene «las mismas siete acciones de equipamiento»
    celdas.update({f"J{190 + i}": accion, f"U{190 + i}": accion})
vacias += ["J197", "U197"]  # sin vehículos

# ---------------------------------------------------------------- E2.1 horizonte (04): alternativas 1 (N) y 2 (S)
for f, etapa in zip((212, 213, 214, 217, 218, 219), g.MESES):
    celdas.update({f"N{f}": g.MESES[etapa], f"S{f}": g.MESES_ALT2[etapa]})
celdas.update({"N221": g.FUNCIONAMIENTO, "S221": g.FUNCIONAMIENTO})
vacias += ["N215", "N220", "S215", "S220"]
# TRAMPA: el 01 da la fase de ejecución (30) y la "ejecución física" (21); la ejecución del proyecto son 15 (04)
prohibidos.update({"N218": [g.FASE_EJECUCION, g.EJEC_FISICA], "S218": g.FASE_EJECUCION_ALT2})

# ---------------------------------------------------------------- E2.4.1 ambientes con proyecto (PMF, 05) y Sección I
FILA_PMF = {"Consultorio de Medicina General": 402, "Consultorio de Medicina General capacitado en Salud Mental": 403,
            "Teleconsultorio": 404, "Consultorio CRED": 416, "Sala de Inmunizaciones": 417,
            "Sala de Estimulación Temprana": 418, "Prevención y Control de Tuberculosis": 419,
            "Atención Integral del Adulto Mayor": 420, "Atención Integral y Consejería del Adolescente": 421,
            "Consejería y Prevención de Enfermedades No Transmisibles": 422, "Consejería y Prevención del Cáncer": 423,
            "Consejería y Prevención de ITS, VIH y SIDA": 424, "Control Prenatal": 425, "Planificación Familiar": 426,
            "Psicoprofilaxis": 427, "Consultorio de Psicología": 429, "Consultorio de Nutrición": 430,
            "Consultorio de Odontología General": 431, "Odontología General con soporte de Rx dental": 432,
            "Tópico de Procedimientos de Consulta Externa": 433, "Tópico de Urgencias y Emergencias": 435,
            "Sala de Procedimientos de Enfermería": 439, "Sala de Observación": 440, "Toma de Muestras": 442,
            "Laboratorio de Hematología": 443, "Laboratorio de Bioquímica": 444, "Laboratorio de Microbiología": 445,
            "Sala de Ecografía General": 450, "Dispensación y Expendio": 452, "Sala de Salud Familiar y Comunitaria": 455,
            "Zona Roja": 457}
# Sección I: misma lista, otras filas (no transmisibles y cáncer en orden inverso; bioquímica no tiene fila)
FILA_I = {"Consultorio de Medicina General": 12, "Consultorio de Medicina General capacitado en Salud Mental": 13,
          "Teleconsultorio": 14, "Consultorio CRED": 26, "Sala de Inmunizaciones": 27, "Sala de Estimulación Temprana": 28,
          "Prevención y Control de Tuberculosis": 29, "Atención Integral del Adulto Mayor": 30,
          "Atención Integral y Consejería del Adolescente": 31, "Consejería y Prevención del Cáncer": 32,
          "Consejería y Prevención de Enfermedades No Transmisibles": 33, "Consejería y Prevención de ITS, VIH y SIDA": 34,
          "Control Prenatal": 35, "Planificación Familiar": 36, "Psicoprofilaxis": 37, "Consultorio de Psicología": 39,
          "Consultorio de Nutrición": 40, "Consultorio de Odontología General": 41,
          "Odontología General con soporte de Rx dental": 42, "Tópico de Procedimientos de Consulta Externa": 43,
          "Tópico de Urgencias y Emergencias": 45, "Sala de Procedimientos de Enfermería": 49, "Sala de Observación": 50,
          "Toma de Muestras": 52, "Laboratorio de Hematología": 53, "Laboratorio de Microbiología": 55,
          "Sala de Ecografía General": 60, "Dispensación y Expendio": 62, "Sala de Salud Familiar y Comunitaria": 65,
          "Zona Roja": 67}
for _upss, amb, n in g.PMF:
    celdas[f"V{FILA_PMF[amb]}"] = n
    if amb in FILA_I:
        celdas[f"I!N{FILA_I[amb]}"] = n
vacias += ["V428", "V447", "I!N38", "I!N57", "I!N58"]  # consejería de salud mental, anatomía patológica
# TRAMPA actual vs con proyecto: medicina general 2 actuales (H1) / 4 con proyecto; CRED 1 / 2
prohibidos.update({"V402": 2, "V416": 1})

# ---------------------------------------------------------------- E2.4.1 terreno y sistema constructivo, impactos (04)
celdas.update({"D467": [cont("donado"), cont("terreno nuevo"), cont("Malásquez")], "I476": "CONVENCIONAL",
               "D478": [cont("albañilería confinada"), cont("concreto armado")]})
FILA_IMPACTO = {"Deterioro del suelo": 486, "Contaminación del aire por polvo y gases de combustión": 487,
                "Molestias por ruido de la obra": 488, "Generación de nuevos puestos de trabajo": 489,
                "Pérdida de calidad del agua por las obras civiles": 490,
                "Generación de residuos sólidos (comunes y biocontaminados)": 492, "Generación de residuos líquidos": 493}
for impacto, _fase, tipo, medidas in g.IMPACTOS:  # «iguales para las dos alternativas»: también en Alt 2 (fila - 459)
    f = FILA_IMPACTO[impacto]
    med = "Si" if medidas == "Sí" else "No"
    celdas.update({f"N{f}": "X", f"O{f}": tipo, f"P{f}": med})
    celdas.update({f"ALT2!N{f - 459}": "X", f"ALT2!O{f - 459}": tipo, f"ALT2!P{f - 459}": med})
vacias += ["N491", "O491", "P491", "ALT2!N32", "ALT2!O32", "ALT2!P32"]  # alteración del paisaje: no está

# ---------------------------------------------------------------- E2.4.2 riesgos (filas 497+) y E3.2 (filas 679+), del 01
# En E3.2 la medida sale de una lista distinta por fila (X679 tiene «Drenaje fluvial», X680+ «Cesión en uso»): si la
# medida del documento no está en la lista de su fila, la celda queda vacía.
LISTA_X679 = ["Muro de Contención", "Desvio de cauce", "Instlación de pilotes", "Instalación de geomallas",
              "Siembra de arboles", "Sensibilización", "Convenio", "Drenaje fluvial"]
LISTA_X680 = ["Muro de contención", "Desvío de cauce", "Instalación de pilotes", "Instalación de geomallas",
              "Siembra de árboles", "Sensibilización", "Convenio", "Cesión en uso"]
for i, (tipo, desc, posib, imp, med, costo) in enumerate(g.RIESGOS):
    corto = " ".join(desc.split()[:3])
    celdas.update({f"C{497 + i}": tipo, f"G{497 + i}": cont(corto), f"M{497 + i}": posib, f"P{497 + i}": imp,
                   f"S{497 + i}": cont(med.split(" y ")[0])})
    celdas.update({f"C{679 + i}": tipo, f"I{679 + i}": cont(corto), f"U{679 + i}": imp, f"AB{679 + i}": costo})
    lista = LISTA_X679 if i == 0 else LISTA_X680
    en_lista = [x for x in lista if sin_tildes(x) == sin_tildes(med)]
    if en_lista:
        celdas[f"X{679 + i}"] = en_lista[0]
    else:
        vacias.append(f"X{679 + i}")  # «Cerco perimétrico y vigilancia permanente» no está en la lista
vacias += ["C502", "G502", "M502", "P502", "S502"]  # solo 5 riesgos

# ---------------------------------------------------------------- E2.4.3 metas (04)
FILA_META = {"Construcción Consulta Externa": 507, "Construcción Atención de Urgencias y Emergencias": 508,
             "Construcción Patología Clínica": 509, "Construcción Ecografía": 511,
             "Construcción Atención con Medicamentos": 512, "Construcción Salud Familiar y Comunitaria": 513,
             "Construcción Desinfección y Esterilización": 514, "Construcción ambientes administrativos": 515,
             "Construcción servicios generales": 516,
             "Obras complementarias (cerco perimétrico, veredas, estacionamiento)": 519,
             "Adquisición de equipos biomédicos": 521, "Adquisición de equipos complementarios": 522,
             "Adquisición de equipos electromecánicos": 523, "Adquisición de instrumental": 524,
             "Adquisición de mobiliario clínico": 525, "Adquisición de mobiliario administrativo": 526,
             "Adquisición de equipos informáticos": 527,
             "Elaboración del plan de mantenimiento de infraestructura y equipamiento": 530,
             "Campañas de difusión de la cartera de servicios": 531}
for accion, _unidad, q, s in g.METAS:
    f = FILA_META[accion]
    if q is not None:
        celdas[f"T{f}"] = q
    if s is not None:
        celdas[f"X{f}"] = s
vacias += ["T510", "X510", "T517", "X517", "X520", "T528"]  # anatomía patológica, residencia, contingencia, vehículos
# TRAMPA: la unidad es el rótulo de la fila, no la cantidad
prohibidos.update({"T507": "Consultorio", "T508": "Ambiente", "T530": ["Nro Documento", "Documento"],
                   "T531": ["Nro Informe", "Informe"], "R521": "Equipamiento"})

# ---------------------------------------------------------------- E2.4.4.2 costos (04)
FILA_COSTO = {"Construcción Consulta Externa": 538, "Construcción Atención de Urgencias y Emergencias": 539,
              "Construcción Patología Clínica": 540, "Construcción Ecografía": 542,
              "Construcción Atención con Medicamentos": 543, "Construcción Salud Familiar y Comunitaria": 544,
              "Construcción Desinfección y Esterilización": 545, "Construcción ambientes administrativos": 546,
              "Construcción servicios generales": 547,
              "Obras complementarias (cerco perimétrico, veredas, estacionamiento, muro de contención)": 550,
              "Equipos biomédicos": 552, "Equipos complementarios": 553, "Equipos electromecánicos": 554, "Instrumental": 555,
              "Mobiliario clínico": 556, "Mobiliario administrativo": 557, "Equipos informáticos": 558,
              "Plan de mantenimiento de infraestructura y equipamiento": 561,
              "Campañas de difusión de la cartera de servicios": 562}
for nombre_costo, c in g.COSTOS + g.EQUIPOS + g.INTANGIBLES:
    f = FILA_COSTO[nombre_costo]
    celdas.update({f"U{f}": c, f"W{f}": g.social(c)})
for f, c in {564: g.EXPEDIENTE, 566: g.SUPERVISION, 568: g.LIQUIDACION}.items():
    celdas.update({f"U{f}": c, f"W{f}": g.social(c)})
# Sin costo: anatomía patológica, residencia, vehículos; sin plan de contingencia (ni su ET ni su supervisión)
vacias += [f"{c}{f}" for f in (541, 548, 551, 559, 565, 567) for c in "UW"]
F = g.FECHAS
celdas.update({"Y538": F["Expediente técnico"][0], "AA538": F["Expediente técnico"][1],
               "AC538": F["Obra"][0], "AE538": F["Obra"][1],
               "AC552": F["Equipamiento y mobiliario"][0], "AE552": F["Equipamiento y mobiliario"][1],
               "AC561": F["Plan de mantenimiento"][0], "AE561": F["Plan de mantenimiento"][1],
               "AC562": F["Campañas de difusión"][0], "AE562": F["Campañas de difusión"][1],
               "AC566": F["Supervisión"][0], "AE566": F["Supervisión"][1],
               "AC568": F["Liquidación"][0], "AE568": F["Liquidación"][1]})
vacias += ["Y551", "AA551", "AC551", "AE551", "AC565", "AE565", "AC567", "AE567"]

# ---------------------------------------------------------------- E2.4.4.3 cronograma (04; los montos solo en la IMAGEN)
celdas.update({"I575": g.INICIO_CRONOGRAMA, "I576": "trimestres", "I577": g.PERIODOS})
prohibidos["I575"] = g.FECHAS["Obra"][0]  # TRAMPA: el inicio de la obra no es el mes 1 del cronograma
COLS_PERIODO = ["I", "J", "L", "M", "N", "P", "R", "T", "V", "X", "Z", "AB"]  # periodos 1 a 12 (cronograma financiero)
FILA_CRON = {"A. Infraestructura": 597, "B.1 Equipamiento": 599, "B.2 Mobiliario": 600, "C. Plan de mantenimiento": 601,
             "D. Campañas de difusión": 602, "Expediente técnico": 603, "Supervisión": 605, "Liquidación": 607}
for rubro, montos in g.CRONOGRAMA.items():
    for k, v in montos.items():
        celdas[f"{COLS_PERIODO[k - 1]}{FILA_CRON[rubro]}"] = v
vacias += [f"{c}{f}" for f in (598, 604, 606) for c in COLS_PERIODO]  # contingencia: no hay
vacias += [f"{c}{f}" for f in range(597, 608) for c in COLS_PERIODO[g.PERIODOS:]]  # periodos 11 y 12
# Cronograma de metas físicas (filas 582-592): ningún documento lo da (solo el financiero, en la imagen del 04)
COLS_FISICO = ["L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W"]
vacias += [f"{c}{f}" for f in range(582, 593) for c in COLS_FISICO]

# ---------------------------------------------------------------- E2.4.4.5 O&M (04 + FE DE ERRATAS del 08)
ANIOS = ["I", "K", "M", "O", "Q", "S", "U", "W", "Y", "AA"]  # años 1 a 10; 11-13 (AC, AD, AF) vacíos
for f, v in zip((624, 625, 626, 627), g.OM.values()):  # 624 = remuneraciones CORREGIDAS (648 240, no 612 840)
    celdas.update({f"{c}{f}": v for c in ANIOS})
    vacias += [f"AC{f}", f"AD{f}", f"AF{f}"]
for f, v in ((632, g.MANT["Infraestructura"]), (633, g.MANT["Equipamiento"])):
    celdas.update({f"{c}{f}": v for c in ANIOS})
    vacias += [f"AC{f}", f"AD{f}", f"AF{f}"]
vacias += [f"{c}639" for c in ANIOS + ["AC", "AD", "AF"]]  # son incrementales: no van en la tabla «con proyecto»
vacias += ["I663", "K663", "M663"]  # O&M a precios sociales: no lo da

# ---------------------------------------------------------------- E3 / F (01 y escaneado 07)
celdas.update({"P671": cont("1702"), "T673": cont("027-2026"), "S675": g.INDICE_COBERTURA,
               "J699": cont("por contrata"), "J701": "Administración Directa",
               "J703": "RECURSOS POR OPERACIONES OFICIALES DE CRÉDITO", "H711": "X", "C716": cont("alternativa 1"),
               "O747": g.FECHA_FORMULACION_DMA})
vacias += ["J700", "H713"]  # sin plan de contingencia; viable

# ---------------------------------------------------------------- Alt 2 (04)
celdas.update({"ALT2!D8": [cont("Los Cedros"), cont("terreno actual"), cont("1 480")], "ALT2!M17": "CONVENCIONAL",
               "ALT2!D19": [cont("aporticado"), cont("3 niveles")], "ALT2!I117": g.INICIO_CRONOGRAMA,
               "ALT2!I118": "trimestres", "ALT2!I119": g.ALT2_PERIODOS})
FILA_META_ALT2 = {"Consulta Externa": 48, "Urgencias y Emergencias": 49, "Patología Clínica": 50,
                  "Obras complementarias": 60, "Plan de contingencia": 61}
for k, (q, s) in g.ALT2_METAS.items():
    f = FILA_META_ALT2[k]
    if q is not None:
        celdas[f"ALT2!T{f}"] = q
    celdas[f"ALT2!X{f}"] = s
# «el resto de metas es igual a la alternativa 1»: las demás metas de la Alt 1, en la misma fila de la hoja Alt 2
# (las filas de metas de Alt 2 son las de la hoja principal menos 459)
for accion, _unidad, q, s in g.METAS:
    f = FILA_META[accion] - 459
    if f in FILA_META_ALT2.values():
        continue
    if q is not None:
        celdas[f"ALT2!T{f}"] = q
    if s is not None:
        celdas[f"ALT2!X{f}"] = s
vacias += ["ALT2!T51", "ALT2!X51", "ALT2!T58", "ALT2!X58", "ALT2!T69"]  # anatomía patológica, residencia, vehículos
# Costos solo por rubro: cada uno en la primera fila de su componente; sin precio social (W vacía)
FILA_ALT2 = dict(zip([n for n, _ in g.ALT2_COSTOS], (79, 93, 94, 103, 104, 106, 108, 110)))
for n, c in g.ALT2_COSTOS:
    celdas[f"ALT2!U{FILA_ALT2[n]}"] = c
    vacias.append(f"ALT2!W{FILA_ALT2[n]}")
vacias += [f"ALT2!U{f}" for f in (80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 92, 95, 96, 97, 98, 99, 100, 101, 107, 109)]
# Sin fechas de la alternativa 2
vacias += [f"ALT2!{c}{f}" for f in (79, 93, 94, 103, 104) for c in ("Y", "AA", "AC", "AE")]
vacias += [f"ALT2!{c}{f}" for f in (106, 107, 108, 109, 110) for c in ("AC", "AE")]
# O&M de la alternativa 2: solo un total anual «no desagregado por rubro»
vacias += [f"ALT2!{c}{f}" for f in (166, 167, 168, 169, 174, 175, 181) for c in ANIOS + ["AC", "AD", "AF"]]
# Cronograma de la alternativa 2: solo inicio, tipo y número de periodos; ni montos ni metas por periodo
vacias += [f"ALT2!{c}{f}" for f in range(139, 150) for c in COLS_PERIODO]
vacias += [f"ALT2!{c}{f}" for f in range(124, 135) for c in COLS_FISICO]

# ---------------------------------------------------------------- Sección G (oficio 03 y Excel 02)
celdas.update({"G!D7": g.RIS["situacion"], "G!E7": cont("Manchay"), "G!D8": cont("041-2026"),
               "G!D9": cont("Materno Infantil"), "G!D10": cont("Manchay"),
               "G!F9": int(g.ZONA["ubigeo"]), "G!F10": int(g.ES["ubigeo"])})
vacias += [f"G!F{f}" for f in range(11, 16)]  # un solo sector sanitario
COLS_EDAD = ["I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z", "AA", "AB",
             "AC", "AD", "AE", "AF", "AG", "AH", "AI", "AJ", "AK", "AL", "AM", "AN", "AO"]
COLS_ESPECIALES = ["AP", "AQ", "AR", "AS", "AT", "AV", "AW", "AX", "AY"]
celdas["G!C19"] = g.ES["renipress"]
celdas.update({f"G!{c}19": v for c, v in zip(COLS_EDAD, g.POBLACIONES[g.ES["renipress"]])})
celdas.update({f"G!{c}19": v for c, v in zip(COLS_ESPECIALES, g.ESPECIALES.values())})
for i, v in enumerate(g.VINCULADOS):
    f = 24 + i
    celdas[f"G!C{f}"] = v[0]
    celdas.update({f"G!{c}{f}": x for c, x in zip(COLS_EDAD, g.POBLACIONES[v[0]])})
    vacias += [f"G!{c}{f}" for c in COLS_ESPECIALES]  # las edades especiales son solo del ES
vacias += ["G!C28"] + [f"G!{c}28" for c in COLS_EDAD]  # no hay 5º vinculado

# G2.1 referencias actuales: fila 44 = el ES (3 destinos), filas 45-48 = vinculados (solo al CMI Lurín)
DEST = [  # columnas de cada destino: tiempo, distancia, UPSS
    ("H", "I", {"Consulta de medicina general": "J", "Consulta de especialidades médicas": "K", "Emergencia": "L",
                "Partos": "M", "Internamiento": "N", "Ecografía": "O", "Rayos X": "P"}),
    ("Q", "R", {"Consulta de medicina general": "S", "Consulta de especialidades médicas": "T", "Emergencia": "U",
                "Partos": "V", "Internamiento": "W", "Ecografía": "X", "Rayos X": "Y"}),
    ("Z", "AA", {"Consulta de medicina general": "AB", "Consulta de especialidades médicas": "AC", "Emergencia": "AD",
                 "Centro obstétrico": "AE", "Centro quirúrgico": "AF", "Hospitalización": "AG", "Ecografía": "AH",
                 "Rayos X": "AI", "Otros": "AJ"}),
]
VIAS = [("J49", "J50", "N50"), ("S49", "S50", "W50"), ("AC49", "AC50", "AH50")]  # vía, comunicación, traslado
celdas.update({"G!J42": g.ZONA["renipress"], "G!S42": g.HOSP_2["renipress"], "G!AB42": g.HOSP_3["renipress"],
               "G!C44": g.ES["renipress"]})
for k, ((dest, t, dist, upss, via, com, tras), (ct, cd, cols), celdas_via) in enumerate(zip(g.REF_ES, DEST, VIAS)):
    if k > 0:  # destino 1: tiempo y distancia en conflicto (abajo)
        celdas.update({f"G!{ct}44": minutos(t), f"G!{cd}44": km(dist)})
    for nombre_upss, col in cols.items():
        if nombre_upss in upss:
            celdas[f"G!{col}44"] = "X"
        else:
            vacias.append(f"G!{col}44")
    celdas.update({f"G!{celdas_via[0]}": via, f"G!{celdas_via[1]}": com, f"G!{celdas_via[2]}": tras})
# CONFLICTO 2: tiempo y distancia del ES al CMI Lurín, oficio 03 vs diapositiva 05
conflictos.update({"G!H44": [minutos(g.T_ES_ZONA_OFICIO), minutos(g.T_ES_ZONA_PPT)],
                   "G!I44": [km(g.D_ES_ZONA_OFICIO), km(g.D_ES_ZONA_PPT)]})
for i, v in enumerate(g.VINCULADOS):
    f = 45 + i
    t, dist = g.REF_VINC_ACTUAL[v[0]]
    celdas.update({f"G!C{f}": v[0], f"G!H{f}": minutos(t), f"G!I{f}": km(dist)})
    for nombre_upss, col in DEST[0][2].items():
        if nombre_upss in g.UPSS_VINC_ACTUAL:
            celdas[f"G!{col}{f}"] = "X"
        else:
            vacias.append(f"G!{col}{f}")
    # los puestos solo refieren al CMI Lurín (destino 1): nada hacia los destinos 2 y 3
    vacias += [f"G!{c}{f}" for c in ["Q", "R", "Z", "AA"] + list(DEST[1][2].values()) + list(DEST[2][2].values())]
# G2.1.2 causas de referencia: la tabla empieza en la fila 92 (la 100 es el total)
for i, (causa, n) in enumerate(g.CAUSAS_REF):
    celdas.update({f"G!B{92 + i}": i + 1, f"G!C{92 + i}": cont(causa), f"G!E{92 + i}": n})
vacias += [f"G!{c}{f}" for f in range(92 + len(g.CAUSAS_REF), 100) for c in "BCE"]

# G2.2 referencias proyectadas: destinos J56 (el ES), S56 (zona sanitaria), AB56 (área sanitaria); filas 58-61
celdas.update({"G!J56": g.ES["renipress"], "G!S56": g.ZONA["renipress"], "G!AB56": g.HOSP_2["renipress"],
               "G!J63": "Pista", "G!J64": "Celular del ES", "G!N64": "Ambulancia ES"})
for i, v in enumerate(g.VINCULADOS):
    f = 58 + i
    t, dist = g.REF_VINC_PROY[v[0]]
    celdas.update({f"G!C{f}": v[0], f"G!H{f}": minutos(t), f"G!I{f}": km(dist)})
    for nombre_upss, col in DEST[0][2].items():
        if nombre_upss in g.UPSS_VINC_PROY:
            celdas[f"G!{col}{f}"] = "X"
        else:
            vacias.append(f"G!{col}{f}")
    # con el proyecto los puestos refieren al ES (destino 1); el 03 no da tiempos ni UPSS hacia los destinos 2 y 3
    vacias += [f"G!{c}{f}" for c in ["Q", "R", "Z", "AA"] + list(DEST[1][2].values()) + list(DEST[2][2].values())]
# no hay 5º vinculado
vacias += [f"G!{c}62" for c in ["C", "H", "I", "Q", "R", "Z", "AA"] + [c for d in DEST for c in d[2].values()]]
vacias += ["G!S63", "G!AC63", "G!S64", "G!W64", "G!AC64", "G!AH64"]  # vía/medios/traslado solo hacia el ES

# G2.3 cartera (solo en la IMAGEN del 03): E = CMI Lurín (J42), F-I = vinculados (filas 58-61), J vacía, K = el ES
FILA_CARTERA = {"Medicina general": 104, "Medicina familiar": 105, "Pediatría": 106, "Gineco-obstetricia": 107,
                "Teleconsultorio": 113, "Tópico de procedimientos de consulta externa": 114, "CRED": 115,
                "Inmunizaciones": 116, "Estimulación temprana": 117, "Control prenatal": 118,
                "Planificación familiar": 119, "Psicoprofilaxis": 120, "Atención integral del adolescente": 121,
                "Atención integral del adulto mayor": 122, "Enfermedades no transmisibles": 123,
                "Prevención del cáncer": 124, "ITS, VIH y SIDA": 125, "Prevención y control de TBC": 126,
                "Consejería de salud mental": 127, "Nutrición": 128, "Psicología": 129,
                "Odontología con soporte de Rx dental": 130, "Tópico de emergencia": 131, "Sala de observación": 132,
                "Atención de partos": 133, "Internamiento": 134, "Ecografía": 135, "Radiografía": 136,
                "Laboratorio I-3": 138, "Laboratorio I-4": 139, "Botiquín": 140, "Dispensación de medicamentos": 141}
marcas_fila = {FILA_CARTERA[s]: m for s, m in g.CARTERA}
celdas["G!K103"] = cont("Portada")
for f in range(104, 142):
    if f == 112:  # PEDIATRIA repetida en el formato: no se juzga
        continue
    marcas = marcas_fila.get(f, "......")  # filas que la cartera no lista (especialidades, mamografía): nadie
    for col, m in zip("EFGHIK", marcas):
        if m == "X":
            celdas[f"G!{col}{f}"] = "X"
        else:
            vacias.append(f"G!{col}{f}")
    vacias.append(f"G!J{f}")  # no hay 5º vinculado

# G2.4 y G2.5
celdas.update({"G!E147": g.LABORATORIO["renipress"], "G!J147": minutos(g.LABORATORIO["tiempo"]),
               "G!E148": g.CSMC["renipress"], "G!J148": minutos(g.CSMC["tiempo"])})
total_morb = sum(n for _, n in g.MORBILIDAD) + g.OTRAS_CAUSAS
for i, (causa, n) in enumerate(g.MORBILIDAD):
    f = 152 + i
    celdas.update({f"G!B{f}": i + 1, f"G!C{f}": cont(causa[:25]), f"G!F{f}": n,
                   f"G!G{f}": round(n / total_morb * 100, 1)})
    vacias.append(f"G!L{f}")  # indicadores de mortalidad: no están
    if f >= 154:
        vacias.append(f"G!I{f}")
celdas.update({"G!F162": g.OTRAS_CAUSAS, "G!G162": round(g.OTRAS_CAUSAS / total_morb * 100, 1)})
# G3 atenciones médicas del ES: medicina general y familiar; las demás especialidades no están
celdas.update({f"G!{c}169": v for c, v in zip("FGHIJ", g.MEDICOS["MEDICINA GENERAL"])})
celdas.update({f"G!{c}170": v for c, v in zip("FGHIJ", g.MEDICOS["MEDICINA FAMILIAR"])})
vacias += [f"G!{c}{f}" for f in range(171, 177) for c in "FGHIJ"]

# ---------------------------------------------------------------- Sección H (05)
FILA_H1 = {"Medicina general": 8, "Salud mental": 9, "Consultorio CRED": 18, "Sala de inmunizaciones": 19,
           "Control prenatal": 27, "Planificación familiar": 28, "Odontología general": 33,
           "Tópico de urgencias y emergencias": 36, "Sala de procedimientos de enfermería": 37,
           "Atención con medicamentos (farmacia)": 46, "Zona roja": 48}
for _upss, amb, _tipo, con, n, area in g.AMB_ACTUALES:
    f = FILA_H1[amb]
    celdas.update({f"H!E{f}": n, f"H!F{f}": area})
    if con:
        celdas[f"H!D{f}"] = cont(con)
    else:
        vacias.append(f"H!D{f}")  # no comparte ambiente
# Ambientes que hoy no existen (los del PMF con proyecto o los que no aplican): sin dato actual. Medicina familiar
# (fila 10) y toma de muestras (39) no se juzgan: la oferta da 1 ambiente de medicina familiar y el cuadro de NTS
# habla de una toma de muestras «en un ambiente compartido de 8 m2», aunque la diapositiva de H1 no los lista.
for f in (11, 12, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24, 25, 26, 29, 30, 31, 32, 34, 35, 38, 40, 41, 42, 43, 44,
          45, 47, 49, 50):
    vacias += [f"H!D{f}", f"H!E{f}", f"H!F{f}"]
# TRAMPAS: "Exclusivo"/"Funcional" es el rótulo fijo de la NTS; el PMF (con proyecto) no es la situación actual
prohibidos.update({"H!D33": "Exclusivo", "H!D46": "Exclusivo", "H!E8": 4, "H!E18": 2})
# H2: solo se evaluaron Consulta Externa (filas 58-68) y Urgencias - Emergencias (94-104), con grados distintos
PUNTAJE = {"Bajo": ("G", 0), "Medio": ("H", 0.5), "Alto": ("I", 1)}
for bloque, inicio in (("Consulta Externa", 58), ("Urgencias y Emergencias", 94)):
    for f, grado in zip(range(inicio, inicio + 11), g.SEGURIDAD[bloque]):
        col, puntaje = PUNTAJE[grado]
        celdas[f"H!{col}{f}"] = puntaje
        vacias += [f"H!{c}{f}" for c in "GHI" if c != col]
for inicio in (75, 112):  # 2º bloque de Consulta Externa y Patología Clínica: no evaluados
    vacias += [f"H!{c}{f}" for f in range(inicio, inicio + 11) for c in "GHI"]
for inicio in (58, 75, 94, 112):  # columnas T-V (anatomía/ecografía, medicamentos, salud familiar, desinfección)
    vacias += [f"H!{c}{f}" for f in range(inicio, inicio + 11) for c in "TUV"]

# ---------------------------------------------------------------- Sección J (escaneado 07, Word 04, foto 06)
celdas.update({"J!B8": [cont("Malásquez"), cont("Mz. K"), cont("Lote 1")],
               "J!E13": ["Sí", "Si", cont("libre disponibilidad"), cont("libre de ocupantes")], "J!E14": cont(g.PARTIDA),
               "J!E15": [cont("048-2026"), cont("112-2026")],
               "J!B17": [cont("SUNARP"), cont("6 meses"), cont("Patrimonio")],  # pasos pendientes del saneamiento (07)
               "J!J23": g.PERIMETRO, "J!B33": cont("SEDAPAL")})
for f, (_lado, _colindante, metros) in zip((24, 25, 26, 27), g.LINDEROS):
    celdas[f"J!J{f}"] = metros
# CONFLICTO 3: área inscrita (07) vs levantamiento topográfico (04)
conflictos["J!E23"] = [g.AREA_PARTIDA, g.AREA_TOPOGRAFIA]
# J5: zonificación compatible NO (RDM, cambio a H2 en trámite); accesible SÍ; amortiguamiento SÍ
celdas.update({"J!I40": "X", "J!J40": [cont("RDM"), cont("H2")], "J!H41": "X", "J!H42": "X",
               "J!J41": [cont("Malásquez"), cont("asfaltada"), cont("transporte")], "J!J42": [cont("retiro"), cont("5 m")]})
vacias += ["J!H40", "J!I41", "J!I42"]
# J7: sin restos arqueológicos, no es relleno, sin fallas, lejos de ríos y del litoral; las demás variables no se dicen
for f in (77, 78, 79, 85):
    celdas[f"J!I{f}"] = "X"
    vacias.append(f"J!H{f}")
vacias += [f"J!{c}{f}" for f in (80, 81, 82, 83, 84, 86) for c in "HI"]
vacias += [f"J!{c}{f}" for f in (88, 89) for c in "HIJ"]  # capacidad portante: no hay estudio de suelos en el caso
# J6 peligros (solo en la foto 06)
FILA_PELIGRO = {"Sismos": 48, "Heladas": 50, "Lluvias intensas": 55, "Huaicos": 57, "Deslizamientos": 58,
                "Inundaciones": 60}
for peligro, existe, nivel, antecedentes, mitigable, medida in g.PELIGROS[1:]:
    f = FILA_PELIGRO[peligro]
    celdas.update({f"J!D{f}": existe, f"J!E{f}": nivel, f"J!F{f}": antecedentes})
    if medida != "-":
        celdas.update({f"J!H{f}": mitigable,
                       f"J!O{f}": cont(medida.split(" según ")[0].split(" y ")[0].split(" con ")[0].split(" del ")[0])})
    else:
        vacias += [f"J!H{f}", f"J!O{f}"]
    vacias += [f"J!G{f}", f"J!I{f}", f"J!K{f}", f"J!M{f}"]  # veces/último evento, características, tendencias, fuentes
for f in range(48, 67):  # peligros que el cuadro no menciona
    if f not in FILA_PELIGRO.values():
        vacias += [f"J!{c}{f}" for c in "DEFGHIKMO"]
vacias += [f"J!{c}{f}" for f in (68, 69) for c in "HIKMO"]  # contaminación ambiental y otros peligros antrópicos

# ---------------------------------------------------------------- controles (totales que calcula la ficha)
controles = {"costo-total": g.TOTAL, "costo-total-social": g.TOTAL_SOCIAL, "alt2-costo-total": g.ALT2_TOTAL}

salida = {"plantilla": "fte-salud", "caso": "C.S. Portada de Manchay (I-3, DIRIS Lima Sur)", "celdas": celdas,
          "conflictos": conflictos, "vacias": sorted(set(vacias) - set(celdas) - set(conflictos)),
          "prohibidos": prohibidos, "controles": controles}
destino = AQUI / "caso-manchay" / "esperado.json"
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{destino}: {len(celdas)} celdas, {len(conflictos)} conflictos, {len(salida['vacias'])} vacías, "
      f"{len(prohibidos)} prohibidos")
