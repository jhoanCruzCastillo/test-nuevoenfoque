"""Lo que la herramienta debe proponer para el caso Cajaruro (pruebas/fte-ebr/caso-cajaruro/esperado.json).

Sale de los mismos datos con los que generar_caso_cajaruro.py arma los documentos, no de lo que proponga la
herramienta: así la prueba es independiente. Lo usa pruebas/llenado/evaluar.mjs.

Valores: un número o texto exacto; "*" = cualquier valor no vacío; {"~": "texto"} = contiene ese texto (sin tildes
ni mayúsculas); una lista = cualquiera de esos valores.
Uso:  <venv>/bin/python pruebas/fte-ebr/esperado_caso_cajaruro.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generar_caso_cajaruro as g  # noqa: E402

COLS = "GHIKLMNOPQ"  # periodos 1 a 10 de las tablas de la ficha (la columna J está oculta)
celdas, vacias, conflictos = {}, [], {}


def fila(f, valores, cols=COLS):
    for c, v in zip(cols, valores):
        celdas[f"{c}{f}"] = v


def cont(txt):
    return {"~": txt}


# 1-3. Datos generales e institucionalidad (doc 01)
celdas.update({
    "H100": "012574", "L18": "MEJORAMIENTO Y AMPLIACIÓN", "N20": "X",
    "I39": "Gobierno Local", "I40": cont("Municipalidad Provincial de Utcubamba"),
    "I41": cont("Oficina de Programación Multianual de Inversiones"), "I42": cont("Rosa Elvira Campos Delgado"),
    "I47": "Gobierno Local", "I48": cont("Municipalidad Provincial de Utcubamba"),
    "I49": cont("Sub Gerencia de Estudios y Proyectos"), "I50": cont("Carlos Enrique Vílchez Saldaña"),
    "I55": "Gobierno Local", "I56": cont("Municipalidad Provincial de Utcubamba"),
    "I57": cont("Gerencia de Infraestructura y Desarrollo Urbano"), "I58": cont("Óscar Raúl Gonzales Pérez"),
    # 3.4: la UEP del proyecto es la municipalidad (la UGEL es la que asume la O&M, eso va en 18.4)
    "I63": cont("Municipalidad Provincial de Utcubamba"),
})
vacias += ["L20"]
# 4.1: inicial (calidad y cobertura) y primaria (calidad)
celdas.update({"K70": "X", "K71": "X", "P70": "X", "P72": "X"})
vacias += ["K72", "K73"]
# 4.2: valor de los indicadores; el documento no dice el espacio geográfico ni el año base, y 4.3 no está
celdas.update({"M80": [61.4, 0.614], "M81": [54.2, 0.542]})
vacias += ["I80", "I81", "L80", "L81", "O80", "O81"]
# 5.3: altitud del local para los dos códigos modulares
celdas.update({"K118": 520, "K119": 520, "L118": "Sí", "L119": "Sí"})
# 6.1 localidades (las 3 primeras filas; la 4.ª no cabe en el mismo distrito) y 6.2
# «caserío Nuevo Horizonte» también vale (es la misma localidad con su categoría)
celdas.update({"N144": cont("Nuevo Horizonte"), "N145": cont("San Juan de la Libertad"), "N146": cont("El Porvenir"), "D152": "*"})
celdas["F161"] = "*"  # 7.1: conflicto 205 (nómina) / 210 (SIAGIE), en texto

# 8.1 servicios básicos (solo en la imagen escaneada del 04)
for f, loc, ie, otro, tipo in [
    (178, "No", "No", "Sí", "(1) Pozo Propio"),
    (179, "No", "No", "Sí", "(3) Zanja de Filtración"),
    (180, "Sí", "Sí", None, None),
    (181, "Sí", "No", None, None),
    (182, "No", "No", "Sí", "(2) Señal de Celular"),
    (183, "No", "No", None, None),
    (184, "No", "No", "Sí", "(1) Recolección y quemado en la IE"),
    (185, "No", "No", "Sí", "(1) Balón de Gas"),
]:
    celdas[f"E{f}"], celdas[f"G{f}"] = loc, ie
    if otro:
        celdas[f"K{f}"], celdas[f"M{f}"] = otro, tipo
    vacias += [f"H{f}", f"I{f}"]  # una sola institución educativa
vacias += ["M180", "M181", "M183"]
# 8.2.1 y 8.2.2 terreno (texto del 04)
celdas.update({"F203": "Sí", "L203": 2356.8, "P203": [196.4, cont("196.4")], "M219": "X",
               "F231": ["Sí", "SI"], "L234": "X", "F237": 0.95})
vacias += ["N203"]  # área útil: no la da
# 8.2.4 activos existentes: total / no requieren intervención / a demoler
for f, tot, no, dem in [(285, 1, 0, 1), (289, 6, 4, 2), (303, 1, 0, 1), (304, 1, 0, 1), (308, 1, 1, 0)]:
    celdas.update({f"G{f}": tot, f"I{f}": no, f"O{f}": dem})
# 8.2.5 activos complementarios
for f in (321, 323, 325, 326):
    celdas.update({f"G{f}": "Sí", f"I{f}": "Sí"})
# Hoy no hay losa con cobertura ni depósito: los trae el programa del proyecto (Excel 09), no el diagnóstico
vacias += ["G306"]
# La losa sin cobertura se reemplaza por una con cobertura (Excel 09): se construye la con cobertura, no la sin cobertura
celdas["K324"] = "X"
vacias += ["K323"]
# 8.3 peligros (solo en la foto 05)
for f, existe, nivel, ant, anio, afecto in [
    (339, "Sí", "Alto", "Sí", 2021, "Sí"), (346, "Sí", "Alto", "Sí", 2023, "Sí"),
    (351, "Sí", "Medio", "Sí", 2023, "No"), (352, "Sí", "Medio", "Sí", 2022, "No"),
    (349, "Sí", "Bajo", "No", None, "No"),
]:
    celdas.update({f"E{f}": existe, f"F{f}": nivel, f"G{f}": ant, f"K{f}": afecto})
    if anio:
        celdas[f"H{f}"] = anio
# Q351 (peligro de mayor afectación): la lista del formato no tiene «Sismos», así que queda vacía
celdas.update({"E341": "No", "E342": "No", "Q349": "No"})
# Zonas afectadas (cuadro lateral, Q339-Q346): solo las aulas («el sismo desplazó las aulas de madera», texto del 04);
# que el cerco o las redes exteriores existan y se reemplacen no es estar afectados
celdas["Q339"] = "Sí"
vacias += [f"Q{f}" for f in range(340, 347)]

# 9 saneamiento (solo en el escaneado 07; área del levantamiento en el 04)
celdas.update({"F380": 2356.8, "K387": "Sí", "E401": "No", "F401": "(C) Privados", "I401": "No", "E410": "Sí",
               "G410": "Inscripción y/o aclaración de dominio"})
vacias += ["H372", "M372"]  # no inscrito: no hay partida ni área registrada (2,400 m2 es el área de la minuta)
vacias += ["H364"]  # ningún documento dice si se adjunta el informe técnico del saneamiento: lo decide quien presenta
vacias += ["L107", "L108"]  # 5.2: una sola institución educativa en el local (fila 1)
vacias += ["A2!M728", "A2!M730"]  # el Word 08 da el mobiliario y el equipo «inc. IGV», sin GG ni utilidad (los % del 09 son de los costos unitarios de obra)
# Deducciones sin respaldo: «no inscrito» no dice nada de la disponibilidad física del predio (la escuela funciona ahí)
prohibidos = {"D428": "No", "G435": "No", "G324": "Sí"}
# 10 involucrados (doc 01, en orden)
for f, (inv, amb, ent, pos) in zip(range(442, 447), [
    ("Niños", "Local", "16327", "Beneficiario"), ("APAFA", "Local", "APAFA", "Cooperante"),
    ("Municipalidad Provincial de Utcubamba", None, "Municipalidad Provincial de Utcubamba", "Cooperante"),
    ("Obras por Impuestos", "Regional", "Agroindustrial del Marañón", "Cooperante"),
    ("UGEL Utcubamba", None, "Dirección Regional de Educación Amazonas", "Cooperante"),
]):
    celdas.update({f"D{f}": cont(inv), f"G{f}": cont(ent), f"I{f}": pos, f"L{f}": "*", f"N{f}": "*"})
    if amb:
        celdas[f"F{f}"] = amb
# 11.2 causas (Word 08)
celdas.update({"G457": "X", "O457": "X", "G458": "X", "G459": "X", "O459": "X"})
vacias += ["O458"]
celdas.update({"F510": "*", "F513": "*"})

# 14.2.1 inicial (solo en la IMAGEN del Word 03) y 14.2.2 primaria: oferta y demanda de los periodos 1 a 10
for i, e in enumerate(g.EDADES):
    fila(538 + 3 * i, [g.OFERTA_INI[e] * g.MAX_INI] * 10)
    fila(539 + 3 * i, g.PROY_INI[e][1:])
for i, gr in enumerate(g.GRADOS):
    fila(554 + 3 * i, [g.OFERTA_PRI[gr] * g.MAX_PRI] * 10)
    fila(555 + 3 * i, g.PROY_PRI[gr][1:])
# 14.4 capacidad: matriculados / aulas optimizadas / máximo / aulas con proyecto (nuevas + existentes) / máximo
celdas.update({
    "F615": g.INI_2025, "H615": 0, "I615": g.MAX_INI, "L615": sum(g.SECC_INI.values()), "M615": g.MAX_INI,
    "F616": g.PRI_2025, "H616": sum(g.OFERTA_PRI.values()), "I616": g.MAX_PRI, "L616": sum(g.SECC_PRI.values()),
    "M616": g.MAX_PRI,
})
# 15.1 tamaño: inicial 3, 4 y 5 años en las columnas (4), (5), (6) (imagen del 03); primaria 1° a 6°
for c, e in zip("LNP", g.EDADES):
    celdas.update({f"{c}633": g.OFERTA_INI[e], f"{c}635": g.MAX_INI, f"{c}637": g.SECC_INI[e]})
vacias += [f"{c}{f}" for c in "EGI" for f in (633, 635, 637)]  # inicial ciclo I: no se interviene
for c, gr in zip("EGILNP", g.GRADOS):
    celdas.update({f"{c}647": g.OFERTA_PRI[gr], f"{c}649": g.MAX_PRI, f"{c}651": g.SECC_PRI[gr]})

# 16.1 costos de la alternativa 1 (Word 08) y 16.2 (inicio en conflicto: Word junio / Excel julio)
celdas.update({"K801": g.C1["gestion"], "K802": g.C1["et"], "K803": g.C1["sup"], "K804": g.C1["liq"],
               "K812": g.C1["ccc"], "H823": "trimestres", "H824": -(-g.N_PERIODOS // 3)})  # 17 meses no caben en las 12 columnas: 6 trimestres
conflictos["H822"] = ["01/06/2027", "01/07/2027"]
# 16.4 operación y mantenimiento (Word 08), horizonte de 10 años
celdas.update({"I872": "01/03/2029", "I873": g.HORIZONTE})
fila(878, [g.OP_SIN] * 10)
fila(879, [g.MANT_SIN] * 10)
fila(881, [g.OP_CON] * 10)
fila(882, [g.MANT_CON] * 10)
celdas["I902"] = g.C2["total"]  # 17.2: costo de inversión de la alternativa 2
# 18.2 riesgos y 18.4 sostenibilidad (acta escaneada del 11)
celdas.update({"E931": "Sí", "F931": "Alto", "E938": "Sí", "F938": "Alto", "E941": "Sí", "F941": "Bajo",
               "E943": "Sí", "F943": "Medio", "M957": cont("Utcubamba"), "C964": cont("041-2026"),
               "G964": cont("UGEL")})
# 19, 20, 21: Obras por Impuestos (ET y obra), recursos determinados, FTE por administración directa
celdas.update({"K976": "X", "M976": "X", "K988": "X", "K995": "X"})
for f, (nom, dni, esp, col) in zip(range(1001, 1004), g.PROFESIONALES):
    celdas.update({f"C{f}": cont(nom.split(". ", 1)[1]), f"G{f}": int(dni), f"N{f}": col})
celdas["F1022"] = "X"
vacias += ["F1024"]

# Anexo 01: fuente, fecha, utilidad y costo unitario total de cada activo (Excel 09)
k = (1 + g.GG + g.UT) * (1 + g.IGV)
fila_cu = {"Aula de Educación Inicial": 25, "Aula de Educación Primaria": 26, "Espacios de circulación interior": 36,
           "Ambiente de Administración y/o Gestión Pedagógica": 39, "Ambiente de preparación y expendio de alimentos": 40,
           "Depósito": 42, "SS.HH. y/o vestidores (SS.HH.)": 44}
celdas.update({"A1!B13": cont("Utcubamba"), "A1!B19": "30/09/2026", "A1!I17": g.UT})
for act, cu in g.CU_DIRECTO.items():
    celdas[f"A1!F{fila_cu[act]}"] = round(cu * k, 2)
# Anexo 03: cantidad de kits (I40-I52 mobiliario, I59-I71 equipamiento); los que el cuadro de kits no trae, vacíos
ORDEN_KITS = ["Aula de Educación Inicial", "Aula de Educación Primaria", "Aula de Educación Secundaria",
              "Sala de psicomotricidad", "Aula de Innovación Pedagógica", "Laboratorio", "Taller creativo",
              "Taller de arte", "Taller de EPT", "Cocina", "Tópico", "Espacios deportivos", "Otros Espacios"]
for kit, n in g.KITS.items():
    tipo, amb = kit.removeprefix("Kit de ").split(" de ", 1)
    celdas[f"A3!I{(40 if tipo == 'Mobiliario' else 59) + ORDEN_KITS.index(amb)}"] = n
vacias += [f"A3!I{r}" for r in [*range(40, 53), *range(59, 72)] if f"A3!I{r}" not in celdas]
# Anexo 05: parámetros de evaluación
celdas.update({"A5!D8": g.FC_PS, "A5!F8": g.VR, "A5!K8": g.FC_PS, "A5!M8": g.VR, "A5!D9": g.FC_OM,
               "A5!K9": g.FC_OM, "A5!J18": g.OP_SIN + g.MANT_SIN, "A5!L18": g.MANT_CON})

# Tablas de los anexos 02 y 03 (filas en cualquier orden)
niv = lambda n: n.replace("/", "")  # noqa: E731  "I/P" se escribe "IP" en la lista del formato
tablas = {
    "A2.edif": [{"O": cont(n.split(" - ")[0]), "M": p, "N": niv(nv)} for _, n, p, nv in g.EDIFICACIONES],
    "A2.amb": [{"C": e, "D": p, "F": cont(n.split(" (")[0]), "H": m2, "J": a, "L": niv(nv)}
               for e, p, n, m2, a, nv in g.AMBIENTES],
    "A2.ext": [{"B": 1, "D": cont(n), "H": q, "I": um, "J": a, "M": cu} for n, um, q, cu, a in g.EXTERIORES],
    "A2.prov": [{"B": 5 if n.startswith("Demolición") else 1, "D": cont(n), "H": q, "I": um, "M": cu}
                for n, um, q, cu in g.PROVISIONALES],
    "A2.cont": [{"D": cont(n), "H": c, "I": u, "J": m, "K": um, "M": cu} for n, c, u, m, um, cu in g.CONTINGENCIA],
    "A2.otros": [{"H": round(g.INTANGIBLE * 1.18, 2)}],
    "A3.det": [{"B": t, "D": cont(a), "E": e, "F": me, "G": n, "I": q, "K": pu} for t, a, e, me, n, q, pu in g.MOB_EQ],
}
controles = {"costo-total": g.C1["total"]}

salida = {"plantilla": "fte-ebr", "caso": "Cajaruro (I.E. N° 16327)", "celdas": celdas, "conflictos": conflictos,
          "vacias": sorted(set(vacias)), "prohibidos": prohibidos, "tablas": tablas, "controles": controles}
destino = g.SALIDA / "esperado.json"
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{destino}: {len(celdas)} celdas, {len(vacias)} vacías, {sum(len(v) for v in tablas.values())} filas de tablas")
