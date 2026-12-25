"""Motor de los casos de prueba de la FTE de Centros de Salud Mental Comunitaria (MINSA; plantilla conocimiento/plantillas/fte-salud-mental).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Cada sección escribe su parte en el
documento y anota las celdas a las que corresponde. Los formatos de documento son los del motor de saneamiento rural. Los
códigos RENIPRESS son del padrón público que trae el formato (para que la ficha encuentre nombre y ubicación); todo lo demás es inventado.

Uso:  python pruebas/fte-salud-mental/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import importlib.util
import json
from pathlib import Path

_e = importlib.util.spec_from_file_location("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
rural = importlib.util.module_from_spec(_e)
_e.loader.exec_module(rural)
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE SALUD MENTAL COMUNITARIA (no es un documento oficial)"
Bloques, F, cont, inicio, pct = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.pct

_P = Path(__file__).resolve().parents[2] / "conocimiento/plantillas/fte-salud-mental"
_A = json.loads((_P / "anexos.json").read_text(encoding="utf-8"))
_C = {c["id"]: c for c in [*json.loads((_P / "campos.json").read_text(encoding="utf-8")), *(c for h in _A["hojas"] for c in h["campos"])]}
HOJAS = {"(principal)": "FTE Sección B-F", **{h["codigo"]: h["hoja"] for h in _A["hojas"]}}
UBIGEO = {" | ".join(f.split(" | ")[1:]): f.split(" | ")[0] for f in _A["catalogos"]["ubigeo"]}
lista = lambda cid: _C[cid]["validacion"]["valores"]  # noqa: E731
rot = lambda cid: _C[cid]["etiqueta"].split(": ", 1)[-1]  # noqa: E731
SI = lambda v: "Sí" if v else "No"  # noqa: E731
EDADES = [*[f"{k} año{'s' if k != 1 else ''}" for k in range(20)], *[f"{a}-{a + 4}" for a in range(20, 80, 5)], "80 y más"]
COLS = "I J K L M N O P Q R S T U V W X Y Z AA AB AC AD AE AF AG AH AI AJ AK AL AM AN AO".split()
ESPECIAL = dict(zip("AP AQ AR AS AT AV AW AX AY".split(), ["Menores de 28 días", "0 a 5 meses", "6 a 11 meses", "Nacimientos", "Población femenina", "Mujeres de 10 a 14", "Mujeres de 15 a 19", "Mujeres de 20 a 49", "Gestantes esperadas"]))
SERVICIOS = {r: rot(f"M{r}") if ":" in _C[f"M{r}"]["etiqueta"] else _C[f"M{r}"]["etiqueta"] for r in range(122, 143)}
SERVICIOS |= {125: "Consultorio de medicina familiar - niñas, niños y adolescentes", 126: "Consultorio de medicina familiar - adulto y adulto mayor", 127: "Consultorio de medicina familiar - adicciones"}
UPSS = ["UPSS Consulta Externa", "UPSS Centro de Rehabilitación Psicosocial", "Atención de Urgencia y Emergencia", "Pruebas rápidas y toma de muestra", "UPSS Farmacia", "Desinfección y Esterilización", "Salud Familiar y Comunitaria"]
FACTOR = ["Infraestructura", "Equipamiento", "Recursos humanos"]
PRODUCE = {75: "Consulta externa", 76: "Centro de Rehabilitación Psicosocial", 77: "Atención de urgencia y emergencia", 78: "Toma de muestras", 79: "Atención de medicamentos", 89: "Desinfección y esterilización", 90: "Salud familiar y comunitaria"}
CRITERIOS = ["Materiales constructivos", "Zonificación sísmica", "Antigüedad", "Tipo de cimentación", "Bioseguridad", "Pertinencia y ubicación", "Zonificación", "Estado de conservación", "Confort", "Espacios para personas con discapacidad", "Servicios generales"]
MODULOS = {"Consultorios de consulta externa": (37, "G H I"), "Rehabilitación psicosocial": (37, "T U V"), "Salas de consulta externa (acogida, seguimiento, evaluación)": (54, "G H I"), "Farmacia": (54, "T U V"),
           "Urgencias y emergencias": (73, "G H I"), "Salud familiar y comunitaria": (73, "T U V"), "Toma de muestras": (91, "G H I"), "Desinfección y esterilización": (91, "T U V")}
IMPACTOS = [rot(f"N{r}") for r in range(440, 448)]
METAS = {461: "Consulta externa", 462: "Centro de Rehabilitación Psicosocial", 463: "Urgencias y emergencias", 464: "Farmacia", 465: "Salud familiar y comunitaria", 466: "Administración y gestión de la información",
         467: "Servicios generales (transporte, casa de fuerza, almacén)", 468: "Residencia para personal", 470: "Obras complementarias (cerco, veredas, estacionamiento)", 471: "Plan de contingencia", 472: "Equipos complementarios",
         473: "Equipos electromecánicos", 474: "Instrumental", 475: "Mobiliario clínico", 476: "Mobiliario administrativo", 477: "Equipos informáticos", 478: "Vehículos", 479: "Equipos biomédicos",
         481: "Plan de mantenimiento de infraestructura y equipamiento", 482: "Campañas de difusión de la cartera de servicios"}
COSTO = {**{489 + k: "Construcción: " + METAS[461 + k][0].lower() + METAS[461 + k][1:] for k in range(8)}, 498: METAS[470], 499: "Plan de contingencia", 500: "Adquisición de equipos complementarios", 501: "Adquisición de equipos electromecánicos",
         502: "Adquisición de instrumental", 503: "Adquisición de mobiliario clínico", 504: "Adquisición de mobiliario administrativo", 505: "Adquisición de equipos informáticos", 506: "Adquisición de vehículos", 507: "Adquisición de equipos biomédicos",
         509: METAS[481], 510: METAS[482], 512: "Expediente técnico", 513: "Expediente técnico del plan de contingencia", 514: "Supervisión", 515: "Supervisión del plan de contingencia", 516: "Liquidación"}
COMPONENTES = {0: ("Infraestructura", [*range(489, 497), 498], "m2"), 1: ("Plan de contingencia", [499], "m2"), 2: ("Equipamiento", [500, 501, 502, 505, 506, 507], "equipos"), 3: ("Mobiliario", [503, 504], "muebles"),
               4: ("Plan de mantenimiento", [509], "documento"), 5: ("Campañas de difusión", [510], "campañas"), 6: ("Expediente técnico", [512], "documento"), 7: ("Expediente técnico de contingencia", [513], "documento"),
               8: ("Supervisión", [514], "informe"), 9: ("Supervisión del plan de contingencia", [515], "informe"), 10: ("Liquidación", [516], "informe")}
CORRELATIVO = {0: [*range(461, 469), 470], 1: [471], 2: [472, 473, 474, 477, 478, 479], 3: [475, 476], 4: [481], 5: [482]}
PERSONAL = ["Médico psiquiatra", "Médico de familia y comunitaria", "Enfermera(o)", "Psicólogo(a)", "Químico farmacéutico", "Tecnólogo médico en terapia de lenguaje", "Tecnólogo médico en terapia ocupacional",
            "Tecnólogo médico en laboratorio clínico", "Técnico(a) en enfermería", "Técnico(a) en farmacia", "Técnico(a) en laboratorio", "Trabajador(a) social", "Personal administrativo"]
FJ2, FJ4 = [28, 29, *range(31, 41), 43], [70, 71, *range(73, 83), 85]
PELIGRO = {**{48 + k: n for k, n in enumerate(["Sismos", "Tsunamis", "Heladas", "Friajes", "Erupciones volcánicas", "Sequías", "Granizadas", "Lluvias intensas", "Avalanchas", "Huaycos", "Deslizamientos", "Erosión", "Inundaciones",
                                                "Desborde por corrientes", "Desborde por fuerzas erosivas", "Vientos fuertes", "Incendios urbanos", "Incendios forestales", "Radiación solar"])}, 68: "Contaminación ambiental", 69: "Otros peligros antrópicos"}
TERRENO = {40: "¿La zonificación es compatible con salud?", 41: "¿El terreno es accesible por la vía existente?", 42: "¿Prevé áreas de amortiguamiento y mitigación?", 77: "¿Hay restos arqueológicos?", 78: "¿El suelo proviene de relleno sanitario o basural?",
           79: "¿Hay fallas geológicas?", 80: "¿El suelo presenta licuefacción?", 81: "¿Está próximo a un volcán?", 82: "¿Está a menos de 50 m de un grifo?", 83: "¿Está a menos de 100 m de una envasadora de GLP?",
           84: "¿Está cerca de edificaciones con gran concentración de personas?", 85: "¿Está cerca del borde de un río, lago o del litoral?", 86: "¿Está próximo a líneas de alta tensión, aeropuertos o industrias?",
           88: "¿La capacidad portante del suelo es buena?", 89: "¿La capacidad portante del suelo es baja?"}
CARTERA = {r: rot(f"G!E{r}") for r in [*range(102, 111), *range(112, 123), 124, *range(126, 133), *range(134, 139), 140, 142, 143, 144]}
ANEXO = {r: rot(f"W{r}") for r in [*range(687, 693), *range(694, 705)]}
HORIZONTE = {219: "Contratación del expediente técnico", 220: "Elaboración del expediente técnico", 221: "Revisión y aprobación del expediente técnico", 224: "Contratación de la ejecución", 225: "Ejecución del proyecto", 226: "Recepción y liquidación"}
PER = ("I J L M N P R T V X Y AA".split(), "I J L M N P R T V X Z AB".split())  # columnas del cronograma financiero, alternativas 1 y 2
FIS = "L M N O P Q R S T U V W".split()
AN1 = "I K M O Q S U W Y Z AB AC AE".split()
SOCIAL = {**{r: .7872 for r in range(489, 500)}, **{r: .8475 for r in range(500, 508)}, 509: .8475, 510: .8475, **{r: .9091 for r in range(512, 517)}}


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "fte-salud-mental", "hojas": HOJAS}


def ubi(d):
    return UBIGEO[" | ".join(x.upper() for x in d)]


def reparto(total, pesos, dec=2):
    """Reparte un total por periodos; el último con dato lleva el redondeo."""
    v = [round(total * p / sum(pesos), dec) for p in pesos]
    k = max(i for i, p in enumerate(pesos) if p)
    v[k] = round(total - sum(x for i, x in enumerate(v) if i != k), dec)
    return [int(x) if dec == 0 or float(x).is_integer() else x for x in v]


def alt(n, r):
    """(hoja, fila) de una fila de la alternativa 1 en la alternativa n: en Alt 2 todo está 413 filas más arriba."""
    return ("", r) if n == 0 else ("ALT2", r - 413)


# ================================================================== secciones: (caso, documento, esperado)
def s_general(c, D, E):
    D.h("Datos generales del proyecto")
    D.p(f"Nombre del proyecto: {c.PROYECTO}.")
    D.p(f"Naturaleza de la intervención: {c.NATURALEZA.lower()}. Espacio geográfico de la unidad productora: {c.ESPACIO.lower()}.")
    E.pon("", {"I5": c.NATURALEZA, "Q21": c.ESPACIO})
    D.t("Institucionalidad", ["Rol", "Sector", "Pliego", "Nombre", "Responsable"], [[r, *x] for r, x in (("OPMI", c.OPMI), ("Unidad Formuladora (UF)", c.UF[:4]), ("Unidad Ejecutora de Inversiones (UEI)", c.UEI))])
    D.p(f"Responsable de la formulación del proyecto: {c.UF[4]}.")
    for col, f, x in (("K", 30, c.OPMI), ("AA", 30, c.UEI), ("K", 37, c.UF)):
        E.pon("", {f"{col}{f}": x[0], f"{col}{f + 1}": inicio(x[1], 9), f"{col}{f + 2}": inicio(x[2], 9), f"{col}{f + 3}": inicio(x[3], 9)})
    E.pon("", {"K41": inicio(c.UF[4], 9)})


def s_previo(c, D, E):
    D.h("Análisis previo de la intervención")
    D.t("", ["Criterio", "Resultado"], [[n, lista(f"A!{q}")[k].strip().capitalize()] for n, q, k in zip(("Alcance de la intervención", "Otras inversiones", "Tenencia legal del terreno", "Criterios de localización", "Zonificación"), ("C6", "C10", "C14", "C18", "I18"), c.PREVIO)])
    E.pon("A", {q: lista(f"A!{q}")[k] for q, k in zip(("C6", "C10", "C14", "C18", "I18"), c.PREVIO)})


def s_ris(c, D, E):
    D.h("Red Integrada de Salud")
    a, b, d, e, z, zd, sec, dist = c.RIS
    D.p(f"El CSMC pertenece a la {b}, que está {a.lower()} según {e} ({d.lower() if d else 'vigente'}).")
    D.p(f"La zona sanitaria es {z}, en el distrito de {zd[0]}, provincia de {zd[1]}, departamento de {zd[2]}. Los sectores sanitarios del ámbito son: {sec}.")
    D.t("Distritos de los sectores sanitarios", ["Distrito", "Provincia", "Departamento"], [list(x) for x in dist])
    E.pon("G", {"D7": a, "E7": cont(" ".join(b.split()[1:])), "E8": cont(" ".join(e.split()[2:4])), "D9": inicio(z, 2), "F9": ubi(zd), "D10": cont(sec.split(",")[0].split(" de ")[0].replace("sectores ", ""))})
    for k, x in enumerate(dist):
        E.pon("G", {f"F{10 + k}": ubi(x)})
    E.vacio("G", "F", range(10 + len(dist), min(12 + len(dist), 16)))


def s_ubicacion(c, D, E):
    D.h("Ubicación de los establecimientos")
    fil = [c.CSMC, *c.REFIEREN]
    D.t("Localización y coordenadas geográficas", ["Establecimiento", "RENIPRESS", "Localidad", "Latitud", "Longitud"], [[n, cod, loc, *map(str, xy)] for cod, n, loc, xy, _ in fil])
    for k, (cod, _, loc, xy, _) in enumerate(fil):
        E.pon("", {f"Q{50 + k}": inicio(loc), f"U{50 + k}": xy[0], f"X{50 + k}": xy[1]})
        E.pon("G", {"C19" if k == 0 else f"C{23 + k}": cod})
    E.pon("", {"C71": c.CSMC[0], "W71": inicio(c.CSMC[2]), "AA51": c.REGION, "AD51": c.ZONA, "AE62": pct(c.TASA)})
    E.vacio("", "Q U X", range(50 + len(fil), 56))
    E.vacio("G", "C", range(23 + len(fil), 29))
    D.p(f"El proyecto está en la región natural {c.REGION.lower()}, zona {c.ZONA.lower()}. La población del ámbito crece a una tasa anual de {pct(c.TASA)}.")


def poblacion(total, k):
    """Población asignada verosímil por edades: suma el total."""
    w = [*[1.02 - .004 * ((i * 7 + k) % 9) for i in range(20)], *[4.6, 4.5, 4.2, 3.9, 3.6, 3.2, 2.8, 2.4, 2.0, 1.6, 1.2, .8, 1.0]]
    v = reparto(total, w, 0)
    muj = round(total * .507)
    return v, [round(v[0] * .08), round(v[0] * .5), v[0] - round(v[0] * .5), round(v[0] * 1.03), muj, round(sum(v[10:15]) * .49), round(sum(v[15:20]) * .5), round(sum(v[20:26]) * .51), round(v[0] * 1.3)]


def s_poblacion(c, D, E):
    D.h("Población asignada de los establecimientos que refieren al CSMC")
    ps = [poblacion(x[4], k) for k, x in enumerate(c.REFIEREN)]
    noms = [f"{x[1]} ({x[0]})" for x in c.REFIEREN]
    if c.POBLACION_EN_FILAS:
        for a, b in ((0, 10), (10, 20), (20, 33)):
            D.t(f"Población por edades ({EDADES[a]} a {EDADES[b - 1]})", ["Establecimiento", *EDADES[a:b]], [[n, *p[0][a:b]] for n, p in zip(noms, ps)])
        D.t("Grupos especiales", ["Establecimiento", *ESPECIAL.values()], [[n, *p[1]] for n, p in zip(noms, ps)])
    else:
        D.t("Población por edades", ["Edad", *noms], [[e, *[p[0][i] for p in ps]] for i, e in enumerate(EDADES)] + [["Total", *[sum(p[0]) for p in ps]]])
        D.t("Grupos especiales (no se suman a los anteriores)", ["Grupo", *noms], [[e, *[p[1][i] for p in ps]] for i, e in enumerate(ESPECIAL.values())])
    for k, p in enumerate(ps):
        E.fila("G", 24 + k, " ".join([*COLS, *ESPECIAL]), [*p[0], *p[1]])
    D.p("El CSMC no tiene población asignada: atiende la que le refieren los establecimientos del cuadro.")


def s_produccion(c, D, E):
    D.h("Producción del CSMC")
    D.t("Atenciones de los últimos cinco años", ["Servicio", *map(str, c.ANIOS)], [[PRODUCE[r], *v] for r, v in c.PRODUCCION.items()])
    for r in PRODUCE:
        E.fila("", r, "K L M N O", c.PRODUCCION[r]) if r in c.PRODUCCION else E.vacio("", "K O", [r])
    D.t("Atenciones de los consultorios médicos", ["Consultorio", *map(str, c.ANIOS)], [[n, *v] for n, v in zip(("Psiquiatría", "Medicina familiar"), c.MEDICOS)])
    for k, v in enumerate(c.MEDICOS):
        E.fila("G", 172 + k, "F G H I J", v)


def s_upss(c, D, E):
    D.h("Estado de los factores productivos")
    filas = []
    for u, tres in c.ESTADO.items():
        for j, x in enumerate(tres):
            r = 95 + 3 * u + j
            if x is None:
                E.vacio("", "N R", [r])
                continue
            n, b, reg, m, txt = x if j < 2 else (x[0], None, None, None, x[1])
            filas.append([UPSS[u], FACTOR[j], n, "" if j == 2 else b, "" if j == 2 else reg, "" if j == 2 else m, txt])
            E.pon("", {f"N{r}": n, f"R{r}": inicio(txt)})
            if j < 2:
                E.pon("", {f"O{r}": b, f"P{r}": reg, f"Q{r}": m})
            else:
                E.vacio("", "O P Q", [r])
    D.t("Cumplimiento de las normas técnicas por UPSS", ["UPSS", "Factor", "Cantidad", "Bueno", "Regular", "Malo", "Estado situacional"], filas)


def s_oferta(c, D, E):
    D.h("Oferta sin proyecto")
    D.t("Parámetros de la oferta por servicio", ["Servicio", "Personal (H1)", "Atenciones/hora (H5)", "Ambientes (I1)", "Rendimiento del ambiente/hora (I4)", "Ambientes equipados (E1)", "Rendimiento del equipo/hora (E4)", "Oferta sin proyecto (atenciones/año)"],
        [[SERVICIOS[r], *x] for r, x in c.OFERTA.items()])
    for r in SERVICIOS:
        E.fila("", r, "N R T W Z AC M", c.OFERTA[r]) if r in c.OFERTA else E.vacio("", "N M", [r])
    D.p(f"El factor productivo que limita la oferta es {c.LIMITANTE.lower()}.")
    E.pon("", {"D119": cont(c.LIMITANTE.split()[-1])})


def s_ambientes(c, D, E):
    D.h("Ambientes actuales del CSMC")
    D.t("Diagnóstico de infraestructura", ["Ambiente", "Condición", "Funcional con", "Cantidad", "Área (m2)"], [[c.AMBIENTE.get(r, rot(f"H!C{r}")), x[0], x[1] or "-", x[2], x[3]] for r, x in c.AMBIENTES.items()])
    for r in range(8, 29):
        if r in c.AMBIENTES:
            a, b, n, m = c.AMBIENTES[r]
            E.pon("H", {f"C{r}": a, f"D{r}": inicio(b, 2), f"E{r}": n, f"F{r}": m})
            if not b:
                E.vacio("H", "D", [r])
        else:
            E.vacio("H", "C E F", [r])


def s_seguridad(c, D, E):
    D.h("Grado de seguridad de la infraestructura")
    for m, niveles in c.SEGURIDAD.items():
        r0, cols = MODULOS[m]
        if c.SEGURIDAD_CON_X:
            D.t(m, ["Criterio", "Bajo", "Medio", "Alto"], [[t, *["X" if k == n else "" for k in range(3)]] for t, n in zip(CRITERIOS, niveles)])
        else:
            D.t(m, ["Criterio", "Grado de seguridad"], [[t, ("Bajo", "Medio", "Alto")[n]] for t, n in zip(CRITERIOS, niveles)])
        for k, n in enumerate(niveles):
            q = cols.split()
            E.pon("H", {f"{q[n]}{r0 + k}": (0, .5, 1)[n]})
            E.vacio("H", " ".join(x for i, x in enumerate(q) if i != n), [r0 + k])
    for m, (r0, cols) in MODULOS.items():
        if m not in c.SEGURIDAD:
            E.vacio("H", cols, [r0, r0 + 4])


def s_involucrados(c, D, E):
    D.h("Matriz de involucrados")
    D.t("", ["Agente", "Posición", "Problemas percibidos", "Intereses", "Contribución"], [list(x) for x in c.INVOLUCRADOS])
    E.tabla("", 161, 165, "C F I L O", [(inicio(a), b, inicio(p), inicio(i), inicio(k)) for a, b, p, i, k in c.INVOLUCRADOS])


def s_problema(c, D, E):
    D.h("Problema, objetivo e indicador")
    D.p(f"Problema central: {c.PROBLEMA}")
    D.p(f"Objetivo central: {c.OBJETIVO}")
    n, a, b, f = c.INDICADOR
    D.t("Indicador del objetivo central", ["Indicador", "Línea base", "Al final del proyecto", "Fuente de verificación"], [[n, a, b, f]])
    E.pon("", {"D173": inicio(c.PROBLEMA, 4), "J182": inicio(c.OBJETIVO, 4), "C186": n, "K186": a, "M186": b, "O186": inicio(f, 2)})


def s_alternativas(c, D, E):
    D.h("Alternativas de solución")
    for n, (cA, cB) in enumerate((("J", "Q"), ("U", "AA"))):
        filas = []
        for r0, tope, k, xs in ((192, 196, "infraestructura", c.ACCIONES[n][0]), (197, 204, "equipamiento", c.ACCIONES[n][1])):
            for i, (a, cl) in enumerate(xs):
                op = lista(f"{cA}{r0}")[a]
                filas.append([f"{'AB'[r0 == 197]}{i + 1}", op.strip(), cl])
                E.pon("", {f"{cA}{r0 + i}": op, f"{cB}{r0 + i}": cl})
            E.vacio("", f"{cA} {cB}", range(r0 + len(xs), min(r0 + len(xs) + 2, tope + 1)))
        D.t(f"Acciones de la alternativa {n + 1}", ["N°", "Acción", "Clasificación"], filas)
        D.p(f"Descripción de la alternativa {n + 1}: {c.DESCRIPCION[n]}")
    E.pon("", {"K210": inicio(c.DESCRIPCION[0], 4), "T210": inicio(c.DESCRIPCION[1], 4)})


def s_horizonte(c, D, E):
    D.h("Horizonte del proyecto")
    D.t("Duración de cada actividad (meses)", ["Actividad", "Alternativa 1", "Alternativa 2"], [[HORIZONTE[r], *x] for r, x in c.HORIZONTE.items() if r != 228])
    for r, x in c.HORIZONTE.items():
        if r != 228:
            E.pon("", {f"N{r}": x[0], f"S{r}": x[1]})
    E.vacio("", "N S", [222, 227])
    a, b = c.HORIZONTE[228]
    D.p(f"La fase de funcionamiento es de {a} años en la alternativa 1 y de {b} años en la alternativa 2.")
    E.pon("", {"N228": cont(str(a)), "S228": cont(str(b))})


def s_pmf(c, D, E):
    D.h("Programa Médico Funcional")
    D.p("Ambientes que tendrá el CSMC con el proyecto, según el PMF aprobado por la autoridad sanitaria.")
    D.t("", ["Ambiente", "Cantidad"], [[rot(f"V{r}"), n] for r, n in c.PMF.items()])
    for r in (346, 348, 352, 354, 358, 377, 378, 380, 381, 382, 384, 385, 390, 394, 395, 397, 404, 408):
        E.pon("", {f"V{r}": c.PMF[r]}) if r in c.PMF else E.vacio("", "V", [r])


def s_tecnica(c, D, E):
    D.h("Aspectos técnicos de las alternativas")
    for n, x in enumerate(c.TECNICA):
        D.p(f"Alternativa {n + 1}. Terreno: {x['terreno'].lower()}. {x['descripcion']} Sistema constructivo {x['sistema'].lower()}: {x['tecnologia']}")
        E.pon(*(("", {"I418": x["terreno"], "D421": inicio(x["descripcion"]), "I430": x["sistema"], "D432": inicio(x["tecnologia"])}) if n == 0 else
                ("ALT2", {"D5": x["terreno"], "D8": inicio(x["descripcion"]), "M17": x["sistema"], "D19": inicio(x["tecnologia"])})))


def s_impactos(c, D, E):
    D.h("Impactos ambientales")
    for n, xs in enumerate(c.IMPACTO):
        if n and xs is c.IMPACTO[0]:
            D.p("Los impactos ambientales de la alternativa 2 son los mismos que los de la alternativa 1, con las mismas medidas.")
        else:
            D.t(f"Impactos de la alternativa {n + 1}", ["Impacto", "Tipo", "¿Tiene medidas de mitigación?", "Precisiones"], [[IMPACTOS[k], "Positivo" if p else "Negativo", SI(m), t] for k, (p, m, t) in xs.items()])
        for k in range(8):
            h, r = alt(n, 440 + k)
            if k in xs:
                p, m, t = xs[k]
                E.pon(h, {f"N{r}": "X", f"O{r}": "Positivo" if p else "Negativo", f"P{r}": SI(m).replace("í", "i"), f"Q{r}": inicio(t)})
            else:
                E.vacio(h, "N O", [r])


def s_riesgos(c, D, E):
    D.h("Riesgos de la ejecución")
    for n, xs in enumerate(c.RIESGOS):
        D.t(f"Alternativa {n + 1}", ["Tipo de riesgo", "Descripción", "Posibilidad de ocurrencia", "Impacto", "Medidas de mitigación"], [list(x) for x in xs])
        h, r = alt(n, 451)
        E.tabla(h, r, r + 5, "C G M P S", [(inicio(a), inicio(b), p, i, inicio(m)) for a, b, p, i, m in xs])


def s_metas(c, D, E):
    D.h("Metas físicas")
    for n, m in enumerate(c.METAS):
        D.t(f"Ambientes y obras de la alternativa {n + 1}", ["Componente", "Ambientes", "Área (m2)"], [[METAS[r], x[0] if isinstance(x, tuple) else "", x[1] if isinstance(x, tuple) else x] for r, x in m.items() if r < 472])
        D.t(f"Equipamiento e intangibles de la alternativa {n + 1}", ["Componente", "Cantidad"], [[METAS[r], x] for r, x in m.items() if r >= 472])
        for r in METAS:
            h, f = alt(n, r)
            if r not in m:
                E.vacio(h, "X" if r in (470, 471) else "T", [f])
            elif r < 469:
                E.pon(h, {f"T{f}": m[r][0], f"X{f}": m[r][1]})
            else:
                E.pon(h, {f"{'X' if r < 472 else 'T'}{f}": m[r]})


def precio_social(r, v):
    return round(v * SOCIAL[r], 2)


def s_costos(c, D, E):
    D.h("Costos de inversión")
    for n, cs in enumerate(c.COSTOS):
        tm, ts = sum(cs.values()), round(sum(precio_social(r, v) for r, v in cs.items()), 2)
        D.t(f"Presupuesto de la alternativa {n + 1} (S/)", ["Concepto", "Precio de mercado", "Precio social"], [[COSTO[r], v, precio_social(r, v)] for r, v in cs.items()] + [["COSTO TOTAL DE INVERSIÓN", round(tm, 2), ts]])
        for r in COSTO:
            h, f = alt(n, r)
            E.pon(h, {f"U{f}": cs[r], f"W{f}": precio_social(r, cs[r])}) if r in cs else E.vacio(h, "U W", [f])
        eq = round(sum(v for r, v in cs.items() if 500 <= r <= 507), 2)
        E.controles |= {"costo-total": round(tm, 2), "costo-total-social": ts, "costo-equipamiento": eq} if n == 0 else {"alt2-costo-total": round(tm, 2), "alt2-costo-total-social": ts}


def s_fechas(c, D, E):
    D.h("Fechas del expediente técnico y de la ejecución")
    nom = {489: "Infraestructura", 499: "Plan de contingencia", 500: "Equipamiento y mobiliario", 509: "Plan de mantenimiento", 510: "Campañas de difusión", 512: "Expediente técnico", 513: "Expediente técnico de contingencia", 514: "Supervisión", 515: "Supervisión de contingencia", 516: "Liquidación"}
    for n, fs in enumerate(c.FECHAS):
        col = ("Y Z AB AD", "Y AA AC AE")[n].split()
        D.t(f"Alternativa {n + 1}", ["Componente", "Expediente: inicio", "Expediente: término", "Ejecución: inicio", "Ejecución: término"], [[nom[r], *[x or "-" for x in v]] for r, v in fs.items()])
        for r, v in fs.items():
            h, f = alt(n, r)
            E.pon(h, {f"{q}{f}": x for q, x in zip(col, v)})


def s_cronograma(c, D, E):
    D.h("Cronograma de ejecución")
    for n, cr in enumerate(c.CRONOGRAMA):
        tipo, num, ini, pesos = cr
        h, r = alt(n, 523)
        D.p(f"Alternativa {n + 1}: el cronograma empieza el {ini.strftime('%d/%m/%Y')} y se programa en {num} {tipo}.")
        agr = num > 12  # la ficha tiene 12 columnas: los meses se juntan en trimestres
        E.pon(h, {f"I{r}": ini, f"I{r + 1}": "trimestres" if agr else tipo, f"I{r + 2}": (num + 2) // 3 if agr else num})
        cab = [f"{tipo[:-2] if tipo == 'meses' else tipo[:-1]} {k + 1}".capitalize() for k in range(num)]
        fis, fin = [], []
        for k, p in pesos.items():
            nom, filas, u = COMPONENTES[k]
            cant = 1 if k not in CORRELATIVO else round(sum((x[1] if isinstance(x, tuple) else x) for q, x in c.METAS[n].items() if q in CORRELATIVO[k]), 2)
            a, b = reparto(cant, p, 2 if k < 2 or cant == 1 else 0), reparto(sum(c.COSTOS[n].get(q, 0) for q in filas), p)
            fis.append([f"{nom} ({u})", *[x or "" for x in a], cant])
            fin.append([nom, *[x or "" for x in b], round(sum(b), 2)])
            junta = lambda v: [round(sum(v[i:i + 3]), 2) for i in range(0, num, 3)] if agr else v  # noqa: E731
            for q, v, f0 in ((FIS, junta(a), 530), (PER[n], junta(b), 545)):
                hh, f = alt(n, f0 + k)
                for col, x in zip(q, v):
                    E.pon(hh, {f"{col}{f}": x}) if x else E.vacio(hh, col, [f])
        D.t(f"Cronograma físico, alternativa {n + 1}", ["Componente", *cab, "Meta"], fis)
        D.t(f"Cronograma financiero, alternativa {n + 1} (S/)", ["Componente", *cab, "Total"], fin)


def s_oym(c, D, E):
    D.h("Operación y mantenimiento actual (sin proyecto)")
    ope, man = c.OYM
    nom = ["Remuneraciones", "Servicios (luz, agua, internet, limpieza)", "Insumos", "Otros gastos"]
    D.t("Costo anual a precios de mercado (S/)", ["Rubro", "Costo anual"], [[nom[k], v] for k, v in enumerate(ope) if v] + [["Mantenimiento de infraestructura", man[0]], ["Mantenimiento de equipamiento", man[1]]])
    D.p("El gasto en mantenimiento se mantiene igual en los 13 años del horizonte.")
    for k, v in enumerate(ope):
        E.pon("", {f"I{572 + k}": v}) if v else E.vacio("", "I", [572 + k])
    for k, v in enumerate(man):
        E.pon("", {f"{q}{580 + k}": v for q in AN1})


def s_sostenible(c, D, E):
    D.h("Beneficios y sostenibilidad")
    D.p("Beneficios sociales del proyecto:")
    for t in c.BENEFICIOS:
        D.p(f"- {t}")
    E.tabla("", 621, 626, "D", [(inicio(t),) for t in c.BENEFICIOS])
    for n, (uep, doc, ind) in enumerate(c.SOSTENIBLE):
        D.p(f"{'Alternativa ' + str(n + 1) + ': la' if len(c.SOSTENIBLE) > 1 else 'La'} unidad ejecutora presupuestal responsable de la operación y mantenimiento es {uep}. Compromiso: {doc}. Índice de cobertura de los costos incrementales: {pct(ind)}.")
        E.pon(*(("", {"P631": inicio(uep), "T633": cont(" ".join(doc.split()[:3])), "S635": pct(ind)}) if n == 0 else ("ALT2", {"P206": inicio(uep), "T208": cont(" ".join(doc.split()[:3])), "S210": pct(ind)})))
        if c.MITIGA[n]:
            D.t(f"Riesgos para la sostenibilidad, alternativa {n + 1}", ["Tipo", "Descripción", "Impacto", "Medida", "Costo (S/)"], [list(x) for x in c.MITIGA[n]])
        h, r, q = ("", 639, "C I U X AA") if n == 0 else ("ALT2", 214, "C I U X AB")
        E.tabla(h, r, r + 4, q, [(a, inicio(b), i, m, v) for a, b, i, m, v in c.MITIGA[n]])


def s_gestion(c, D, E):
    D.h("Modalidad de ejecución y financiamiento")
    ops = lista("J659")
    rotulo = {0: "por administración directa", 1: "por administración indirecta (contrata)", 2: "mediante asociación público privada", 3: "mediante obras por impuestos"}
    D.p("; ".join(f"{n}, {rotulo[k]}" for n, k in zip(("Infraestructura", "Plan de contingencia", "Equipamiento"), c.MODALIDAD) if k is not None) + f". Fuente de financiamiento: {c.FUENTE.lower()}.")
    E.pon("", {**{f"J{659 + i}": ops[k] for i, k in enumerate(c.MODALIDAD) if k is not None}, "J663": c.FUENTE})
    if c.MODALIDAD[1] is None:
        E.vacias.append("J660")


def s_acta(c, D, E):
    for t in c.ACTA:
        D.p(t)


def s_conclusion(c, D, E):
    D.h("Conclusiones y recomendaciones")
    for t in c.CONCLUSIONES:
        D.p(t)
    E.pon("", {"H671": "X", "C676": "*"})
    E.vacias.append("H673")


def s_anexos(c, D, E):
    D.h("Documentos que se adjuntan")
    D.t("", ["Documento", "¿Se adjunta?"], [[ANEXO[r], "Sí" if r not in c.NO_ADJUNTA else "No"] for r in ANEXO])
    for r in ANEXO:
        E.pon("", {f"W{r}": "-" if r in c.NO_ADJUNTA else "X"})
    D.p(f"La formulación culminó el {c.CULMINA.strftime('%d/%m/%Y')}.")
    E.pon("", {"O707": c.CULMINA})


UPSS_REF = ["Medicina general", "Psiquiatría", "Psicología", "Laboratorio", "Hospitalización psiquiátrica", "Emergencia"]


def s_referencias(c, D, E):
    nom = {x[0]: x[1] for x in (c.CSMC, *c.REFIEREN, *c.DESTINOS)}
    for sec, r0, x, que in ((41, 43, c.REF_ACTUAL, "actuales"), (54, 56, c.REF_PROYECTADA, "proyectadas (con el proyecto)")):
        dest, orig, vias = x
        D.h(f"Referencias {que}")
        E.pon("G", {f"{q}{sec}": d for q, d in zip(("J", "S", "AB"), dest)})
        E.vacio("G", " ".join(("J", "S", "AB")[len(dest):]), [sec])
        filas = []
        for k, (o, porDest) in enumerate(orig):
            E.pon("G", {f"C{r0 + k}": o})
            for d, dato in porDest.items():
                tiempo, dist, us = dato
                filas.append([f"{nom[o]} ({o})", f"{nom[dest[d]]} ({dest[d]})", tiempo, dist, *["X" if u in us else "" for u in range(6)]])
                qt, qd, qs = (("H", "I", "JKLMNO"), ("Q", "R", "STUVWX"), ("Z", "AA", None))[d]
                qs = list(qs) if qs else [None, "AB", "AD", "AE", "AF", "AG"]
                E.pon("G", {f"{qt}{r0 + k}": [tiempo, *(tiempo.split()[0] + u for u in (" min", " minutos"))], f"{qd}{r0 + k}": [dist, float(dist.split()[0])], **{f"{qs[u]}{r0 + k}": "X" for u in us if qs[u]}})
                E.vacio("G", " ".join(q for u, q in enumerate(qs) if q and u not in us), [r0 + k])
        E.vacio("G", "C H I", range(r0 + len(orig), min(r0 + len(orig) + 2, r0 + 5)))
        D.t(f"Flujo de referencias {que}", ["Origen", "Destino", "Tiempo", "Distancia", *UPSS_REF], filas)
        for d, (via, com, tras) in vias.items():
            a, b = (("J", "N"), ("S", "W"), ("AC", "AH"))[d]
            D.p(f"Al {nom[dest[d]]} se llega por {via[1]}; la comunicación es por {com[1]} y el traslado, en {tras[1]}.")
            E.pon("G", {f"{a}{sec + 7}": via[0], f"{a}{sec + 8}": com[0], f"{b}{sec + 8}": tras[0]})


VIA = {"pista": ("Pista", "pista asfaltada"), "afirmado": ("Afirmado", "carretera afirmada"), "trocha": ("Trochas", "trocha")}
COM = {"radio": ("Radio", "radio"), "fijo": ("Telefono fijo del ES", "el teléfono fijo del establecimiento"), "celular": ("Celular del ES", "el celular del establecimiento"), "personal": ("Celular personal", "los celulares personales")}
TRAS = {"es": ("Ambulancia ES", "la ambulancia del establecimiento"), "muni": ("Ambulancia Municipal", "la ambulancia de la municipalidad"), "samu": ("Ambulancia Samu", "la ambulancia del SAMU"), "publico": ("Transporte Publico", "transporte público"),
        "privado": ("Transporte Privado", "transporte privado")}


def s_causas(c, D, E):
    D.h("Principales causas de referencia")
    D.t("", ["N°", "Causa", "Referencias"], [[k + 1, *x] for k, x in enumerate(c.CAUSAS)])
    E.tabla("G", 90, 97, "C E", [(inicio(a), n) for a, n in c.CAUSAS])


def s_morbilidad(c, D, E):
    D.h("Perfil epidemiológico")
    D.t("Diez primeras causas de morbilidad", ["N°", "Causa (CIE-10)", "Casos"], [[k + 1, *x] for k, x in enumerate(c.MORBILIDAD[:-1])] + [["", "Otras causas", c.MORBILIDAD[-1]]])
    E.tabla("G", 155, 164, "C F", [(inicio(a), n) for a, n in c.MORBILIDAD[:-1]])
    E.pon("G", {"F165": c.MORBILIDAD[-1]})


def s_cartera(c, D, E):
    D.h("Cartera de servicios actual")
    nom = {x[0]: x[1] for x in (c.CSMC, *c.REFIEREN, *c.DESTINOS)}
    col = {c.REF_ACTUAL[0][0]: "E", **{o: q for (o, _), q in zip(c.REF_PROYECTADA[1], "FGHIJ")}}
    usados = sorted({r for v in c.CARTERA.values() for r in v})
    D.t("Servicios que brinda cada establecimiento", ["Servicio", *[f"{nom[e]} ({e})" for e in c.CARTERA]], [[CARTERA[r], *["X" if r in c.CARTERA[e] else "" for e in c.CARTERA]] for r in usados])
    for e, rs in c.CARTERA.items():
        if e not in col:  # el formato no tiene columna para ese establecimiento
            continue
        E.pon("G", {f"{col[e]}{r}": "X" for r in rs})
        E.vacio("G", col[e], [r for r in usados if r not in rs])
    if c.CERCANO:
        D.p(f"A menos de dos horas funciona otro centro: {c.CERCANO[1]} (RENIPRESS {c.CERCANO[0]}), a {c.CERCANO[2]} de viaje.")
        E.pon("G", {"E150": c.CERCANO[0], "J150": inicio(c.CERCANO[2], 2)})
    else:
        D.p("No hay otro centro de salud mental comunitaria a menos de dos horas.")
        E.vacio("G", "E J", [150])


def s_personal(c, D, E):
    D.h("Recursos humanos")
    D.t("Personal actual y costo", ["Grupo ocupacional", "Personas (hoy)", "Costo mensual por persona (S/)"], [[PERSONAL[k], a, m] for k, (a, m, _) in c.PERSONAL.items()])
    anios = range(1, 14)
    prog = {k: [next(n for d, n in reversed(p) if a >= d) for a in anios] for k, (_, _, p) in c.PERSONAL.items()}
    if c.PERSONAL_POR_ANIO:
        D.t("Personal con proyecto por año (cierre de brecha)", ["Grupo ocupacional", *[f"Año {a}" for a in anios]], [[PERSONAL[k], *v] for k, v in prog.items()])
    else:
        D.p("Con el proyecto, el personal se contrata de forma progresiva; la cantidad de cada tramo es el total de personas de ese grupo y desde el último tramo se mantiene hasta el año 13:")
        D.t("Cierre de brecha de personal", ["Grupo ocupacional", "Programación"], [[PERSONAL[k], "; ".join(f"{n} desde el año {d}" for d, n in p)] for k, (_, _, p) in c.PERSONAL.items()])
    for k in range(13):
        if k in c.PERSONAL:
            E.pon("J", {f"C{FJ2[k]}": c.PERSONAL[k][0], f"C{91 + k}": c.PERSONAL[k][1], **{f"{q}{FJ4[k]}": n for q, n in zip("CDEFGHIJKLMNO", prog[k])}})
        else:
            E.vacio("J", "C", [FJ2[k], FJ4[k], 91 + k])


def s_terreno(c, D, E):
    D.h("Terreno de la alternativa seleccionada")
    t = c.TERRENO
    D.p(f"Se eligió el {t['cual'].lower()}. {t['descripcion']}")
    D.p(f"El terreno {'tiene' if t['libre'] else 'todavía no tiene'} libre disponibilidad. {'Partida registral N° ' + t['partida'][0] + ', ' + t['partida'][1] + '.' if t['partida'] else 'No está inscrito en registros públicos.'}")
    E.pon("K", {"D5": t["cual"], "B8": cont(t["clave"])})
    E.pon("K", {"E13": "X"}) if t["libre"] else E.vacio("K", "E", [13])
    E.pon("K", {"E14": cont(t["partida"][0]), "F14": inicio(t["partida"][1], 2)}) if t["partida"] else E.vacio("K", "E F", [14])
    if t["arreglo"]:
        D.p(f"Documento de arreglo institucional: {t['arreglo']}.")
        E.pon("K", {"E15": inicio(t["arreglo"])})
    else:
        E.vacias.append("K!E15")
    if t["saneamiento"]:
        D.p(f"Saneamiento físico legal pendiente: {t['saneamiento']}")
        E.pon("K", {"B17": inicio(t["saneamiento"])})
    else:
        E.vacias.append("K!B17")
    D.t("Medidas y colindantes", ["Área (m2)", "Perímetro (m)", "Norte", "Sur", "Este", "Oeste"], [[t["area"], t["perimetro"], *t["linderos"]]])
    E.pon("K", {"E23": t["area"], "J23": t["perimetro"], **{f"J{24 + k}": inicio(x) for k, x in enumerate(t["linderos"])}})
    s = ("agua", "comunicaciones", "energía eléctrica", "desagüe")
    D.p("Servicios públicos en el terreno: " + "; ".join(f"{n}: {SI(v).lower()}" for n, v in zip(s, t["servicios"])) + "." + (f" {t['propuesta']}" if t["propuesta"] else ""))
    E.pon("K", {f"{q}30": SI(v).replace("í", "i") for q, v in zip("CFIL", t["servicios"])})
    E.pon("K", {"B33": inicio(t["propuesta"])}) if t["propuesta"] else E.vacias.append("K!B33")
    filas = [[TERRENO[r], SI(v), p or "-"] for r, (v, p) in c.CONDICIONES.items()]
    for i in range(0, len(filas), 6):  # de a pocas: una tabla larga se sale de la lámina
        D.h("Condiciones del terreno" + (" (continuación)" if i else ""))
        D.t("", ["Condición", "Respuesta", "Precisiones"], filas[i:i + 6])
    for r in TERRENO:
        if r in c.CONDICIONES:
            v, p = c.CONDICIONES[r]
            E.pon("K", {f"{'H' if v else 'I'}{r}": "X", f"J{r}": inicio(p)})
            E.vacio("K", "I" if v else "H", [r])
        else:
            E.vacio("K", "H I", [r])


def s_peligros(c, D, E):
    D.h("Peligros del terreno")
    cab = ["Peligro", "¿Existe?", "Nivel", "¿Hay antecedentes?", "Veces y última ocurrencia", "¿Se puede mitigar?", "Características", "Tendencia por el cambio climático", "Fuente", "Medida de reducción"]
    D.t("", cab, [[PELIGRO[r], *([SI(x[0]), x[1] or "-", SI(x[2]) if x[2] is not None else "-", x[3] or "-", SI(x[4]) if x[4] is not None else "-", *[y or "-" for y in x[5:]]])] for r, x in c.PELIGROS.items() if r < 68])
    for r, x in c.PELIGROS.items():
        if r < 68:
            E.pon("K", {f"D{r}": SI(x[0]), f"E{r}": x[1], f"F{r}": SI(x[2]) if x[2] is not None else None, f"G{r}": inicio(x[3])})
        else:
            D.p(f"{PELIGRO[r]}: {x[5]}. Fuente: {x[7]}. Se puede mitigar: {SI(x[4]).lower()}. Medida: {x[8]}.")
        E.pon("K", {f"H{r}": SI(x[4]) if x[4] is not None else None, f"I{r}": inicio(x[5]), f"K{r}": inicio(x[6]), f"M{r}": inicio(x[7], 1), f"O{r}": inicio(x[8])})
    for r in PELIGRO:
        if r not in c.PELIGROS:
            E.vacio("K", "D E" if r < 68 else "I O", [r])


# ================================================================== armar un caso
def armar(c, carpeta):
    E = Esperado()
    carpeta.mkdir(exist_ok=True)
    for v in carpeta.iterdir():
        if v.name[:2].isdigit():
            v.unlink()
    for nombre, titulo, secciones in c.DOCUMENTOS:
        D = Bloques(nombre, titulo, "scan" in nombre.lower())
        for s in secciones:
            s(c, D, E) if callable(s) else D.p(s)
        D.guarda(carpeta)
    E.conflictos.update(c.CONFLICTOS)
    for k, v in c.CORRIGE.items():  # lo que cambia la fe de erratas
        assert k in E.celdas, k
        E.celdas[k] = v
    E.prohibidos.update(c.PROHIBIDOS)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: fte-salud-mental. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-salud-mental/{carpeta.name}\n", encoding="utf-8")
    return E
