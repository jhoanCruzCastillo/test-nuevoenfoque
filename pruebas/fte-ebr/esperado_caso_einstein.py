"""Lo que la herramienta debe proponer para el caso Einstein (pruebas/fte-ebr/caso-einstein/esperado.json).

Sale de los mismos datos con los que generar_caso_einstein.py arma los documentos, no de lo que proponga la
herramienta: así la prueba es independiente. Lo usa pruebas/llenado/evaluar.mjs.

Valores: un número o texto exacto; "*" = cualquier valor no vacío; {"~": "texto"} = contiene ese texto (sin tildes
ni mayúsculas); una lista = cualquiera de esos valores.
Uso:  <venv>/bin/python pruebas/fte-ebr/esperado_caso_einstein.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generar_caso_einstein as g  # noqa: E402

COLS = "GHIKLMNOPQ"  # periodos 1 a 10 de las tablas de la ficha (la columna J está oculta)
celdas, vacias, conflictos, prohibidos = {}, [], {}, {}


def fila(f, valores, cols=COLS):
    for c, v in zip(cols, valores):
        celdas[f"{c}{f}"] = v


def cont(txt):
    return {"~": txt}


def corto(nombre, palabras=4):
    """Las primeras palabras de un nombre largo (antes de la primera coma), para buscarlo con «contiene»."""
    return cont(" ".join(nombre.split(",")[0].split(" (")[0].split()[:palabras]))


# 1-3. Datos generales e institucionalidad (PDF 01)
opmi, uf, uei = g.INSTITUCIONES
celdas.update({
    "H100": g.COD_LOCAL, "L18": "MEJORAMIENTO", "N20": "X", "G31": g.GRUPO_FUNCIONAL,
    "I39": "Gobierno Nacional", "I40": cont("Ministerio de Educación"),
    "I41": [cont("Programación Multianual"), cont("OPMI")], "I42": cont(opmi[4].split(". ", 1)[1]),
    "I47": "Gobierno Nacional", "I48": cont("Ministerio de Educación"),
    "I49": cont("Unidad Gerencial de Estudios y Obras"), "I50": cont(uf[4].split(". ", 1)[1]),
    "I55": "Gobierno Nacional", "I56": cont("Ministerio de Educación"),
    "I57": [cont("Programa Nacional de Infraestructura Educativa"), cont("PRONIED")],
    "I58": cont(uei[4].split(". ", 1)[1]),
    # 3.4: la UEP es el PRONIED (1253); la UGEL 05 solo asume la operación (18.4)
    "I63": [cont("1253"), cont("Programa Nacional de Infraestructura Educativa"), cont("PRONIED")],
})
prohibidos["I63"] = cont("UGEL")
vacias += ["L20", "L23"]
# 4.1: primaria, secundaria y básica alternativa, solo brecha de calidad
celdas.update({"K71": "X", "K72": "X", "K73": "X", "P70": "X"})
vacias += ["K70", "P72"]
# 4.2 y 4.3: filas 81 (primaria), 82 (secundaria) y 83 (básica alternativa); inicial y cobertura no aplican
for f, (_, _, v, c) in zip((81, 82, 83), g.BRECHAS):
    celdas.update({f"I{f}": g.ESPACIO_BRECHA, f"L{f}": g.ANIO_BRECHA, f"M{f}": [v, round(v / 100, 4)], f"O{f}": c})
vacias += ["I80", "L80", "M80", "O80"] + [f"{c}{f}" for c in "ILMO" for f in range(88, 92)]
# 5.2 (una sola I.E. en el local) y 5.3: los 4 códigos modulares se intervienen; no hay 5.º ítem
celdas["L106"] = "Sí"
vacias += ["L107", "L108", "K122", "L122"]
for f in (118, 119, 120, 121):
    celdas.update({f"K{f}": g.ALTITUD, f"L{f}": "Sí"})
# 6.1: tres localidades del mismo distrito (la 4.ª no cabe; la fila 147 es solo para OTRO distrito), 6.2 y 7.1
celdas.update({"N144": cont("Las Flores de Primavera"), "N145": cont("Canto Chico"), "N146": cont("15 de Enero"),
               "D152": "*", "F161": "*"})
vacias += ["D147", "G147", "I147", "L147", "N147"]

# 8.1 servicios básicos (PDF 07): todo con red pública y conexión, salvo el gas natural
for f in range(178, 185):
    celdas.update({f"E{f}": "Sí", f"G{f}": "Sí"})
    vacias.append(f"M{f}")  # con conexión no hay tipo alternativo
celdas.update({"E185": "Sí", "G185": "No", "K185": "Sí", "M185": "(1) Balón de Gas"})
vacias += [f"{c}{f}" for f in range(178, 186) for c in "HI"]  # una sola institución educativa
# 8.2.1 y 8.2.2 terreno y suelos (PDF 07; el área, corregida por la fe de erratas del correo 09)
celdas.update({"F203": "Sí", "L203": g.AREA_TOPO, "N203": g.AREA_UTIL, "P203": [g.PERIMETRO, cont("328.8")],
               "F209": "Sí", "L212": g.UTM_X, "O212": g.UTM_Y, "F216": "(1) Si cuenta - completo",
               "F222": "(2) Irregular", "M219": "X", "F231": "SI", "L232": "X", "F237": g.CAPACIDAD_PORTANTE,
               "H241": cont(g.PROF_EMS[0].split(". ", 1)[1]), "P241": cont(g.PROF_EMS[1])})
prohibidos["L203"] = [g.AREA_TOPO_ERRADA, g.AREA_REGISTRAL]
# 8.2.3 condiciones por especialidad y 8.2.6 mobiliario y equipo (textos)
celdas.update({"F251": "*", "F275": "*", "F276": "*", "F277": "*", "F331": "*", "F332": "*"})
# 8.2.4 activos EXISTENTES: total / no requieren intervención / a demoler (+ 4 SS.HH. a remodelar)
for f, _, tot, no, _, dem, _ in g.ACTIVOS_HOY:
    celdas.update({f"G{f}": tot, f"I{f}": no, f"O{f}": dem})
celdas["M308"] = g.SSHH_REMODELADOS
prohibidos.update({"G289": g.AULAS_PRI, "G296": g.AULAS_SEC})  # aulas del proyecto, no las existentes
# 8.2.5 activos complementarios: hoy / ¿se interviene?; la losa con cobertura es del proyecto (hoy no existe)
for f, cuenta, interv in [(321, "Sí", "Sí"), (322, "No", "No"), (323, "Sí", "Sí"), (324, "No", "Sí"),
                          (325, "Sí", "Sí"), (326, "Sí", "Sí")]:
    celdas.update({f"G{f}": cuenta, f"I{f}": interv})
celdas.update({"O323": "X", "K324": "X"})
prohibidos["G324"] = "Sí"
# 8.3 peligros (solo en la FOTO 05)
FILA_83 = {"Sismos": 339, "Tsunamis": 340, "Heladas": 341, "Friajes": 342, "Flujos de lodo (huaycos)": 348,
           "Deslizamientos": 349, "Inundaciones": 351, "Radiación solar": 355}
for peligro, existe, nivel, ant, anio, afecto, mitiga in g.PELIGROS:
    f = FILA_83[peligro]
    celdas[f"E{f}"] = existe
    if existe == "Sí":
        celdas.update({f"F{f}": nivel, f"G{f}": ant, f"K{f}": afecto, f"L{f}": mitiga})
        if anio.isdigit():
            celdas[f"H{f}"] = int(anio)
celdas["Q349"] = "No"  # no fue afectado por el Fenómeno El Niño
vacias += ["Q351", "Q354"]

# 9 saneamiento (ESCANEADO 06; el área del levantamiento sale del 07 corregido por el 09)
celdas.update({"H364": "Sí", "F372": "Sí", "K372": cont("Lima"), "M372": g.AREA_REGISTRAL,
               "F380": g.AREA_TOPO, "M380": "No", "O380": "Sí", "F387": "Sí", "H387": g.MARGESI, "K387": "No",
               "E401": "Sí", "I401": "Sí", "K401": "No", "E410": "No", "H410": "Sí", "I410": "Sí",
               "K410": cont("rectificaci"), "L410": "Sí", "M410": "DISAFIL", "N410": "No", "P410": "Sí",
               "D428": "Sí", "G433": "Sí", "G435": "Sí"})
conflictos["H372"] = [g.PARTIDA, g.PARTIDA_07]  # partida escaneada vs mal copiada en el 07
prohibidos["F380"] = [g.AREA_TOPO_ERRADA, g.AREA_REGISTRAL]
vacias += ["F401", "F410", "G410", "O410"]  # el MINEDU es el titular; no hay problema de titularidad ni acta
# 10 involucrados (PDF 01, en orden); los firmantes de actas, correos e informes no lo son
CLAVES_10 = [("Estudiantes", cont("1181")), ("APAFA", cont("APAFA")), ("UGEL 05", cont("Lima Metropolitana")),
             ("PRONIED", [cont("Ministerio de Educación"), cont("MINEDU")])]
for f, (inv, amb, _, pos, _, _), (k_inv, k_ent) in zip(range(442, 446), g.INVOLUCRADOS, CLAVES_10):
    celdas.update({f"D{f}": cont(k_inv), f"F{f}": amb, f"G{f}": k_ent, f"I{f}": pos, f"L{f}": "*", f"N{f}": "*"})
vacias += ["D446", "G446", "I446"]
# 11.2 causas y efectos, 12.2 medios y fines (Word 03): sin baja cobertura; 12.3 alternativa única
celdas.update({"G457": "X", "G458": "X", "G459": "X", "O457": "X", "O458": "X",
               "G473": "X", "G474": "X", "G475": "X", "O473": "X", "O474": "X"})
vacias += ["O459", "O475", "F479"]
# 13 plazos (PPTX 04)
for f, (_, m) in zip((489, 490, 491), g.FASES_ET):
    celdas[f"L{f}"] = m
for f, (_, m) in zip((496, 497, 498), g.FASES_OBRA):
    celdas[f"L{f}"] = m
vacias += ["L492", "L499"]
# 14.1 fuentes, parámetros y supuestos (Word 03)
celdas.update({"F510": "*", "F513": "*", "F516": "X", "F517": "X", "F518": "X", "F519": "X", "F520": cont("CEBA")})

# 14.2.2 primaria y 14.2.3 secundaria: oferta (0) y demanda de los periodos 1 a 10 (Word 03); inicial no
for i, gr in enumerate(g.GRADOS_PRI):
    fila(554 + 3 * i, [g.OFERTA_OPT * g.MAX_AULA] * 10)
    fila(555 + 3 * i, g.PROY_PRI[gr][1:])
for i, gr in enumerate(g.GRADOS_SEC):
    fila(579 + 3 * i, [g.OFERTA_OPT * g.MAX_AULA] * 10)
    fila(580 + 3 * i, g.PROY_SEC[gr][1:])
vacias += ["G538", "G539"]
# 14.3: unidad de medida; básica alternativa se escribe a mano (primaria y secundaria salen de 14.2)
celdas.update({"H604": "Estudiantes", "H605": "Estudiantes", "H606": "Estudiantes",
               "K606": g.BEN["Básica Alternativa"][0], "N606": g.BEN["Básica Alternativa"][1]})
vacias += ["H602", "H603"]  # no hay beneficiarios de inicial
# 14.4 capacidad: matrícula de primaria en conflicto (SIAGIE 650 / nómina 662); el total del local no va
conflictos["F616"] = [g.PRI_2025, g.PRI_NOMINA]
celdas.update({
    "H616": g.OFERTA_OPT, "I616": g.MAX_AULA, "L616": sum(g.SECC_PRI.values()), "M616": g.MAX_AULA,
    "F617": g.SEC_2025, "H617": g.OFERTA_OPT, "I617": g.MAX_AULA, "L617": sum(g.SECC_SEC.values()), "M617": g.MAX_AULA,
    "F618": g.EBA_2025, "H618": g.OFERTA_OPT, "I618": g.MAX_AULA, "L618": g.SECC_EBA, "M618": g.MAX_AULA,
})
prohibidos.update({"F616": [g.TOTAL_NOMINA, g.TOTAL_2025], "F617": [g.TOTAL_NOMINA, g.TOTAL_2025]})
vacias += ["F614", "F615", "L614", "L615"]
# 15.1 tamaño: aulas optimizadas 0, máximo 30, 2 secciones en la mañana (secundaria: solo en la IMAGEN del 03)
for c in "EGILNP":
    celdas.update({f"{c}647": g.OFERTA_OPT, f"{c}649": g.MAX_AULA, f"{c}651": g.TURNO_MANANA})
for c in "EGILN":
    celdas.update({f"{c}661": g.OFERTA_OPT, f"{c}663": g.MAX_AULA, f"{c}665": g.TURNO_MANANA})
vacias += ["E670"] + [f"{c}{f}" for c in "EGILNP" for f in (633, 635, 637)]  # no es JEC; no hay inicial

# 16.1 otros costos y control concurrente (PPTX 04); 16.2 (inicio en conflicto: PPTX abril / Excel mayo)
celdas.update({"K801": g.OTROS["gestion"], "K802": g.OTROS["et"], "K803": g.OTROS["sup"], "K804": g.OTROS["liq"],
               "K812": g.CCC, "H823": "trimestres", "H824": g.TRIMESTRES})
conflictos["H822"] = [g.INICIO_PPTX_FECHA, g.INICIO_XLSX]
# 16.4 operación y mantenimiento (PPTX 04), horizonte de 10 años; 17.2 sin alternativa 2
celdas.update({"I872": g.INICIO_OPERACION_FECHA, "I873": g.HORIZONTE})
fila(878, [g.OP_SIN] * 10)
fila(879, [g.MANT_SIN] * 10)
fila(881, [g.OP_CON] * 10)
fila(882, [g.MANT_CON] * 10)
vacias += ["I902"]
# 18.2 riesgos (PPTX 04), 18.4-18.6 sostenibilidad (acta ESCANEADA 10)
for f, (_, afecta, peligro, vul, riesgo, _, pres) in zip((931, 947), g.RIESGOS_18_2):
    celdas.update({f"E{f}": afecta, f"F{f}": peligro, f"G{f}": vul, f"H{f}": riesgo, f"P{f}": pres})
celdas.update({"K931": cont("030"), "K947": cont("aislamiento"),
               "M957": cont("UGEL 05"), "C964": cont("018-2026"), "G964": cont("UGEL 05")})
vacias += ["M959"]
# 19 por contrata (ET y obra), 20 recursos ordinarios, 21.1 FTE por administración directa, 23.1 viable
celdas.update({"K975": "X", "M975": "X", "K984": "X", "K995": "X", "F1022": "X"})
prohibidos["K996"] = "X"
vacias += ["K974", "M974", "K976", "M976", "K988", "F1024"]
for f, (nom, dni, _, col) in zip(range(1001, 1004), g.PROFESIONALES):  # filas: arquitecto, economista, ing. civil
    celdas.update({f"C{f}": cont(nom.split(". ", 1)[1]), f"G{f}": int(dni), f"N{f}": col})
vacias += ["C1004", "G1004", "C1011", "G1011", "K1011", "N1011"]  # nadie más; sin consultora

# Anexo 01: fuente, fecha, % indirectos y costo unitario total de cada activo (Excel 08)
FILA_A1 = {"Aula de Educación Primaria": 26, "Aula de Educación Secundaria": 27, "Aula de Innovación Pedagógica": 29,
           "Laboratorios y/o Talleres": 32, "Biblioteca Escolar": 33, "Sala de Usos Múltiples": 35,
           "Espacios de circulación interior": 36, "Espacios de circulación interior (escalera)": 37,
           "Ambiente de Administración y/o Gestión Pedagógica": 39,
           "Ambiente de preparación y expendio de alimentos": 40, "Ambientes de Servicios Generales": 41,
           "Depósito": 42, "SS.HH. y/o vestidores (SS.HH.)": 44}
celdas.update({"A1!B13": cont("PRONIED"), "A1!B19": g.FECHA_CU, "A1!I15": g.GG_A1, "A1!I17": g.UT_A1,
               "A1!I19": g.IGV})
for act, cu in g.CU_TOTAL.items():
    celdas[f"A1!F{FILA_A1[act]}"] = cu
vacias += ["A1!F25", "A1!F28"]  # no hay ambientes de inicial
# Anexo 02: edificaciones, gastos generales (en soles) y utilidad (fracción) de obras, contingencia y mobiliario
celdas.update({"A2!O19": len(g.EDIFICACIONES), "A2!J728": g.GG_INFRA, "A2!J730": g.UT_INFRA,
               "A2!K728": g.GG_CONT, "A2!K730": g.UT_CONT, "A2!M728": g.GG_ME, "A2!M730": g.UT_ME})
# Anexo 03: cantidad de kits (I40-I52 mobiliario, I59-I71 equipamiento) y transporte
ORDEN_KITS = ["Aula de Educación Inicial", "Aula de Educación Primaria", "Aula de Educación Secundaria",
              "Sala de psicomotricidad", "Aula de Innovación Pedagógica", "Laboratorio", "Taller creativo",
              "Taller de arte", "Taller de EPT", "Cocina", "Tópico", "Espacios deportivos", "Otros Espacios"]
for kit, n in g.KITS.items():
    tipo, amb = kit.removeprefix("Kit de ").split(" de ", 1)
    celdas[f"A3!I{(40 if tipo == 'Mobiliario' else 59) + ORDEN_KITS.index(amb)}"] = n
# Los kits que el cuadro de kits del proyecto no trae quedan vacíos: el tópico («2 AIP, biblioteca, administración y
# tópico» en el PPTX 04) va en otros espacios, no tiene kit propio.
vacias += [f"A3!I{r}" for r in [*range(40, 53), *range(59, 72)] if f"A3!I{r}" not in celdas]
celdas["A3!F78"] = g.TRANSPORTE
# Anexo 05: parámetros de la alternativa 1; no hay alternativa 2
celdas.update({"A5!F7": g.TSD, "A5!D8": g.FC_INV, "A5!F8": g.VR, "A5!D9": g.FC_OM})
vacias += ["A5!J18", "A5!L18"]

# Tablas de los anexos 02 y 03 (filas en cualquier orden); A2.otros vacía: no hay intangibles
niv = lambda n: n.replace("/", "")  # noqa: E731  "P/S" se escribe "PS" en la lista del formato
tablas = {
    "A2.edif": [{"O": cont(n.split(" - ")[0]), "M": p, "N": niv(nv)} for _, n, p, nv in g.EDIFICACIONES],
    "A2.amb": [{"C": e, "D": p, "E": nat, "F": corto(n, 5), "H": m2, "J": a, "L": niv(nv)}
               for e, p, nat, n, m2, a, nv in g.AMBIENTES],
    "A2.ext": [{"B": "1", "D": corto(n), "H": q, "I": um, "J": a, "L": "PS", "M": cu} for n, um, q, cu, a in g.EXTERIORES],
    "A2.prov": [{"B": "1", "D": corto(n), "H": q, "I": um, "J": "otros", "L": "PS", "M": cu}
                for n, um, q, cu in g.PROVISIONALES],
    "A2.cont": [{"D": corto(n), "H": c, "I": u, "J": m, "K": um, "L": "PS", "M": cu}
                for n, c, u, m, um, cu in g.CONTINGENCIA],
    "A2.otros": [],
    "A3.det": [{"B": t, "D": corto(a), "E": e, "F": me, "G": n, "I": q, "K": pu} for t, a, e, me, n, q, pu in g.MOB_EQ],
}
controles = {"costo-total": g.TOTAL}

salida = {"plantilla": "fte-ebr", "caso": "Einstein (I.E. N° 1181 Albert Einstein, San Juan de Lurigancho)",
          "celdas": celdas, "conflictos": conflictos, "vacias": sorted(set(vacias)), "prohibidos": prohibidos,
          "tablas": tablas, "controles": controles}
destino = g.SALIDA / "esperado.json"
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{destino}: {len(celdas)} celdas, {len(set(vacias))} vacías, {len(conflictos)} conflictos, "
      f"{len(prohibidos)} prohibidos, {sum(len(v) for v in tablas.values())} filas de tablas")
