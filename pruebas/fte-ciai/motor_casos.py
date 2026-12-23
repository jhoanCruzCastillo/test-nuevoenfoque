"""Motor de los casos de prueba de la FTE de cuidado diurno en CIAI (MIDIS; plantilla conocimiento/plantillas/fte-ciai).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Cada sección escribe su parte en el
documento y anota las celdas a las que corresponde. Los formatos de documento son los del motor de saneamiento rural.

Uso:  python pruebas/fte-ciai/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import importlib.util
import json
from pathlib import Path

_e = importlib.util.spec_from_file_location("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
rural = importlib.util.module_from_spec(_e)
_e.loader.exec_module(rural)
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE CUIDADO DIURNO EN CIAI (no es un documento oficial)"
Bloques, F, cont, inicio, pct = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.pct

_A = json.loads((Path(__file__).resolve().parents[2] / "conocimiento/plantillas/fte-ciai/anexos.json").read_text(encoding="utf-8"))
_C = {c["id"]: c for h in _A["hojas"] for c in h["campos"]}
lista = lambda cid: _C[cid]["validacion"]["valores"]  # noqa: E731
HOJAS = {h["codigo"]: h["hoja"] for h in _A["hojas"]}
UBIGEO = {" | ".join(f.split(" | ")[1:]): f.split(" | ")[0] for f in _A["catalogos"]["ubigeo"]}
PELIGROS = ["Inundaciones", "Movimientos en masa", "Lluvias intensas", "Helada", "Nevadas", "Friaje", "Sismos", "Sequías", "Vulcanismo", "Tsunamis", "Incendios forestales", "Erosión", "Vientos fuertes",
            "Incendios urbanos", "Radiación solar", "Otros"]
AMBIENTES = ["Sala de cuidado diurno", "Sala de usos múltiples", "Ambiente de recreación activa", "Ambiente de servicios generales", "Cocina (preparación y expendio de alimentos)", "Almacén", "Cerco perimétrico",
             "Muro de contención", "Otros ambientes complementarios"]
ACTIVOS = [*AMBIENTES[:8], "Mobiliario de sala", "Mobiliario de cocina", "Equipo de cocina"]  # 3.05
INCLUIDOS = [*AMBIENTES, "Equipo de cocina", "Mobiliario de sala", "Mobiliario de cocina", "Capacitación de actores comunales"]  # 8.03
ACCION = {"C": "Construcción", "R": "Reforzamiento", "M": "Remodelación", "H": "Rehabilitación", "A": "Adquisición", "P": "Reposición"}
PERSONAL = ["Madre cuidadora", "Madre guía", "Guía de familia", "Socia de cocina", "Repartidor", "Apoyo de limpieza y vigilancia", "Acompañante técnico", "Especialista integral", "Especialista en nutrición"]
FILAS_PERSONAL = [95, 96, 97, 98, 99, 100, 102, 103, 104]  # 3.07; en 9.03, diez filas más abajo
SERVICIOS = ["Agua y alcantarillado", "Energía eléctrica", "Internet", "Seguridad", "Mantenimiento"]
COMPONENTES = ["Infraestructura", "Equipos", "Mobiliario", "Recursos humanos", "Reducción del riesgo y mitigación ambiental"]
INDIRECTOS = ["Gestión del proyecto", "Expediente técnico", "Supervisión", "Liquidación", "Gastos generales"]
CONDICIONES = ["Alejado de botaderos, canales y otros peligros no mitigables", "A 50 m o más de grifos y depósitos de combustible", "A 25 m o más de líneas de alta tensión",
               "Colinda con hospital o centro médico I-3 o mayor", "Salas en el primer piso", "Puertas que dan directamente a una vía de alto tránsito", "Conexión a la red pública de agua",
               "Conexión a la red pública de alcantarillado", "Conexión a la red pública de energía eléctrica"]
TITULARIDAD, SANEAMIENTO, MODALIDAD, FUENTE = lista("UP!G83"), lista("UP!G85"), lista("GEST!B44"), lista("GEST!B64")
PROB_TXT = {.9: "Muy alta", .7: "Alta", .5: "Moderada", .3: "Baja", .1: "Muy baja"}
IMP_TXT = {.8: "Muy alto", .4: "Alto", .2: "Moderado", .1: "Bajo", .05: "Muy bajo"}
RIESGOS = ["Saneamiento físico legal", "Ubicación de los activos", "Impactos ambientales", "Organización y experiencia de la unidad ejecutora", "Ejecución por núcleos ejecutores", "Exposición a peligros",
           "Zonas arqueológicas o patrimonio cultural", "Interferencias"]
ANEXOS = ["A. Resumen ejecutivo", "B. Informe técnico de la situación actual del CIAI", "C. Evidencias de talleres, reuniones y acuerdos", "D. Informe técnico de la propuesta de infraestructura",
          "E. Opinión favorable del PNCM a la propuesta", "F. Detalle del costo de inversión", "G. Opinión favorable del PNCM a la sostenibilidad", "H. Documento de saneamiento físico legal"]
SI = lambda v: "Sí" if v else "No"  # noqa: E731
T8 = "IJKLMNOP"  # componentes, por trimestre
I8 = "DEFGHIJK"  # costos indirectos, por trimestre
VACIO = ""


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "fte-ciai", "hojas": HOJAS}


def ubi(d):
    return UBIGEO[" | ".join(d)]


def lugar(d):
    return f"{d[0]}, provincia de {d[1]}, departamento de {d[2]}"


def alias(c, p):
    return getattr(c, "ALIAS", {}).get(p, p)


# ================================================================== secciones: (caso, documento, esperado)
def s_general(c, D, E):
    D.h("Datos generales del proyecto")
    D.p(f"Nombre del proyecto: {c.PROYECTO}.")
    D.t("Institucionalidad", ["Rol", "Nivel de gobierno", "Entidad", "Unidad", "Responsable"], [["Unidad Formuladora (UF)", *c.UF], ["Unidad Ejecutora de Inversiones (UEI)", *c.UEI]])
    for r, v in ((8, c.UF), (18, c.UEI)):
        E.pon("", {f"H{r}": v[0], f"H{r + 2}": inicio(v[1], 9), f"H{r + 4}": inicio(v[2], 9), f"H{r + 6}": inicio(v[3], 9)})
        if not v[3]:
            E.vacias.append(f"H{r + 6}")
    v, a = c.BRECHA
    D.p(f"Naturaleza de la intervención: {c.NATURALEZA.lower()}. El proyecto cierra la brecha de calidad del servicio de cuidado diurno: en {a}, el {pct(v)} de los CIAI de la región brindaba el servicio en condición "
        f"inadecuada. Con la intervención {'se atiende un CIAI' if c.CIAI_N == 1 else f'se atienden {c.CIAI_N} CIAI'}.")
    E.pon("", {"B44": c.NATURALEZA, "R53": a, "T53": pct(v), "M55": c.CIAI_N})


def s_lugar(c, D, E):
    D.h("Ámbito del proyecto")
    cab = ["Departamento", "Provincia", "Distrito", "Localidad o centro poblado"]
    fil = lambda t: [[*d[::-1], loc] for d, loc in t]  # noqa: E731
    D.t("Área de estudio (donde está o podría estar el local)", cab, fil(c.ESTUDIO))
    D.t("Área de influencia (donde viven las niñas y los niños)", cab, fil(c.INFLUENCIA))
    E.tabla("TERR", 7, 11, "C S", [(ubi(d), loc) for d, loc in c.ESTUDIO])
    E.tabla("TERR", 18, 22, "C S", [(ubi(d), loc) for d, loc in c.INFLUENCIA])
    n, cod, d, loc, coo = c.CIAI
    D.p(f"El {n} (Local ID del PNCM: {cod}) funciona en {loc}, distrito de {lugar(d)}. Coordenadas del local: {coo}." if cod else
        f"El {n} funciona en {loc}, distrito de {lugar(d)}. Coordenadas del local: {coo}. No se cuenta con el código del local.")
    E.pon("UP", {"C9": cont(n.replace("CIAI ", "")), "D14": cod, "C20": ubi(d), "L20": cont(loc), "N20": cont(coo.split(",")[0])})
    if not cod:
        E.vacias.append("UP!D14")
    D.p(f"Los mapas de macro y microlocalización se elaboraron con {c.MAPAS}.")
    E.pon("TERR", {"G33": {"~": " ".join(c.MAPAS.removeprefix("la ").split()[:2])}})


def s_territorio(c, D, E):
    D.h("Características del distrito")
    a, t, h, p, coo = c.CLIMA
    D.t("Datos generales", ["Altitud (m s. n. m.)", "Temperatura media anual", "Humedad relativa", "Precipitación media anual", "Coordenadas del distrito"], [[a, t, pct(h), p, coo]])
    E.pon("TERR", {"B42": a, "E42": cont(t.split()[0]), "I42": pct(h), "L42": cont(p.split()[0]), "O42": cont(coo.split(",")[0])})
    for r, tit, x in ((47, "Accesibilidad", c.ACCESO), (49, "Pobreza", c.POBREZA), (51, "Características sociales y económicas", c.SOCIAL)):
        D.p(f"{tit}. {x}")
        E.pon("TERR", {f"B{r}": inicio(x)})
    rot = ["Agua por red pública dentro de la vivienda", "Desagüe por red pública dentro de la vivienda", "Alumbrado eléctrico por red pública", "Internet"]
    D.t("Viviendas con servicios básicos", ["Servicio", "Viviendas con acceso", "Año", "Fuente"], [[r, pct(x[0]), *x[1:]] for r, x in zip(rot, c.VIVIENDAS) if x])
    for k, x in enumerate(c.VIVIENDAS):
        if x:
            E.fila("TERR", 55 + k, "H L O", (pct(x[0]), x[1], inicio(x[2], 1)))
        else:
            E.vacio("TERR", "H L", [55 + k])


def s_peligros(c, D, E):
    D.h("Peligros en el área de estudio")
    D.t("Peligros identificados", ["Peligro", "¿Hay antecedentes?", "Características", "¿Hay información de cambios futuros?", "Características del cambio"],
        [[alias(c, p), SI(x[0]), x[1] or "-", SI(x[2]), x[3] or "-"] for p, x in c.PELIGROS.items()])
    for p, x in c.PELIGROS.items():
        r = 66 + PELIGROS.index(p)
        E.pon("TERR", {f"G{r}": SI(x[0]), f"H{r}": inicio(x[1], 2), f"O{r}": SI(x[2]), f"P{r}": inicio(x[3], 2)})
    for p in PELIGROS:
        if p not in c.PELIGROS and p != "Otros":
            E.vacio("TERR", "H P", [66 + PELIGROS.index(p)])


def s_procesos(c, D, E):
    D.h("El servicio hoy")
    rot = ["Aprendizaje infantil (cuidado y juego)", "Cuidado de la salud", "Atención alimentaria y nutricional", "Trabajo con las familias"]
    D.t("Procesos del servicio", ["Proceso", "Situación actual"], list(map(list, zip(rot, c.PROCESOS))))
    E.pon("UP", {f"I{28 + k}": inicio(t) for k, t in enumerate(c.PROCESOS)})


def s_activos(c, D, E):
    D.h("Estado de los activos del CIAI")
    D.t("Diagnóstico de activos (sin proyecto)", ["Activo", "Norma técnica aplicada", "¿Cumple el estándar?", "Estado situacional"], [[ACTIVOS[k], x[0], SI(x[1]), x[2]] for k, x in c.ACTIVOS.items()])
    for k in range(11):
        if k in c.ACTIVOS:
            n, s, t = c.ACTIVOS[k]
            E.fila("UP", 41 + k, "G I J", (inicio(n, 3), SI(s), inicio(t)))
        else:
            E.vacio("UP", "G I J", [41 + k])


def s_local(c, D, E):
    D.h("Condiciones actuales del local")
    D.t("Condiciones de hoy", ["Condición", "Respuesta"], [[a, SI(v)] for a, v in zip(CONDICIONES, c.LOCAL)])
    for r, v in zip((60, 62, 64, 66, 68, 70, 74, 76, 78), c.LOCAL):
        E.pon("UP", {f"I{r}": SI(v)})
    t, s, txt = c.LEGAL
    D.p(f"Situación legal actual. {txt}")
    E.pon("UP", {"G83": cont(TITULARIDAD[t].split(" (")[0].strip()), "G85": cont(SANEAMIENTO[s][:34].strip()) if s is not None else None})
    if s is None:
        E.vacias.append("UP!G85")


def _personal(c, filas, mensual):
    if not mensual:
        return ["Actor", "Cantidad", "Costo anual por persona (S/)"], [[PERSONAL[k], *v] for k, v in filas]
    return ["Actor", "N.° de personas", "Estipendio mensual (S/)", "Meses", "Costo anual por persona (S/)"], [[PERSONAL[k], v[0], round(v[1] / c.MESES, 2), c.MESES, v[1]] for k, v in filas]


def total_oym(v):
    return round(sum(a * b for x in v for a, b in x.values()), 2)


def _oym(c, D, E, hoja, col, d, v, cuando):
    per, ser = v
    D.t(f"Personal {cuando} proyecto", *_personal(c, sorted(per.items()), c.MENSUAL))
    D.t(f"Servicios y mantenimiento {cuando} proyecto", ["Concepto", "Cantidad", "Costo anual (S/)"], [[SERVICIOS[k], *x] for k, x in sorted(ser.items())])
    D.p(f"Costo anual total de operación y mantenimiento {cuando} proyecto: S/ {rural.num(total_oym(v))}.")
    a, b = col
    for k, r in enumerate(FILAS_PERSONAL):
        E.pon(hoja, {f"{a}{r + d}": per[k][0], f"{b}{r + d}": per[k][1]}) if k in per else E.vacio(hoja, f"{a} {b}", [r + d])
    r0 = 111 if hoja == "UP" else 117
    for k in range(5):
        E.pon(hoja, {f"{a}{r0 + k}": ser[k][0], f"{b}{r0 + k}": ser[k][1]}) if k in ser else E.vacio(hoja, f"{a} {b}", [r0 + k])


def s_oym_sin(c, D, E):
    D.h("O&M actual")
    _oym(c, D, E, "UP", "FG", 0, c.OYM_SIN, "sin")
    D.p(f"Prácticas de operación. {c.PRACTICAS}")
    D.p(f"Mantenimiento y servicios. {c.MANTIENE}")
    E.pon("UP", {"I94": inicio(c.PRACTICAS), "I110": inicio(c.MANTIENE)})
    E.controles["oym-sin"] = total_oym(c.OYM_SIN)


def s_atendidos(c, D, E):
    D.h("Niñas y niños atendidos")
    D.t("Usuarios de los últimos cinco años", ["Año", "Niñas y niños"], [[2025 - k, v] for k, v in enumerate(reversed(c.ATENDIDOS))])
    E.pon("UP", dict(zip(("F121", "G121", "H121", "I121", "J121"), c.ATENDIDOS)))


def s_exposicion(c, D, E):
    D.h("Riesgo del CIAI actual")
    D.t("Exposición y vulnerabilidad del local actual", ["Peligro", "Exposición", "Fragilidad", "¿Tiene plan de contingencia?"], [[alias(c, p), *x[:2], SI(x[2])] for p, x in c.EXPOSICION.items()])
    for p, x in c.EXPOSICION.items():
        E.fila("UP", 128 + PELIGROS.index(p), "G H I", (*x[:2], SI(x[2])))
    E.vacio("UP", "G H I", [128 + k for k, p in enumerate(PELIGROS) if p not in c.EXPOSICION])


def s_poblacion(c, D, E):
    D.h("Población")
    t, r, p, e, o, tasa, f = c.POBLACION
    rot = ["Población total del área de influencia", "Población de referencia (niñas y niños de 6 a 36 meses)", "Población demandante potencial", "Población demandante efectiva", "Población objetivo (meta de atención)"]
    D.t("", ["Población", "Personas"], [[a, b] for a, b in zip(rot, (t, r, p, e, o))])
    D.p(f"Población total: {f}. Tasa de crecimiento anual: {pct(tasa)}.")
    E.pon("INVO", {"I8": t, "I9": r, "I10": p, "I11": e, "I12": o, "I13": pct(tasa), "J8": inicio(f, 1)})


def s_ninos(c, D, E):
    D.h("Características de las niñas y los niños")
    rot = ["De 6 a 12 meses", "De 13 a 24 meses", "De 25 a 36 meses", "Total por género", "Con desnutrición", "Con anemia", "Acceden al cuidado diurno del CIAI", "Acceden al servicio alimentario del CIAI",
           "Con adecuado desarrollo cognitivo", "Con control CRED al día"]
    D.t("", ["Característica", "Niños", "Niñas", "Fuente"], [[rot[k], *x] for k, x in c.NINOS.items()])
    for k in range(10):
        E.fila("INVO", 22 + k, "G H J", (*c.NINOS[k][:2], inicio(c.NINOS[k][2], 1))) if k in c.NINOS else E.vacio("INVO", "G H J", [22 + k])


def s_involucrados(c, D, E):
    D.h("Matriz de involucrados")
    D.t("", ["Grupo", "Posición", "Problema percibido", "Intereses o expectativas", "Estrategia del proyecto", "Acuerdos y compromisos"], [list(x) for x in c.INVOLUCRADOS])
    E.tabla("INVO", 38, 44, "B D E H K N", [(inicio(x[0], 2), x[1], *(inicio(v) for v in x[2:])) for x in c.INVOLUCRADOS])


def s_problema(c, D, E):
    D.h("Problema, causas y efectos")
    D.p("Problema central: las niñas y los niños acceden a un servicio de cuidado diurno en condiciones inadecuadas.")
    ci = ["La infraestructura no cumple los estándares de calidad", "Los equipos no cumplen los estándares de calidad", "El mobiliario no cumple los estándares de calidad", "Los recursos humanos no están suficientemente capacitados"]
    D.t("Causas indirectas y su evidencia", ["Causa", "Evidencia"], [[a, b] for a, b in zip(ci, c.EVIDENCIAS) if b])
    for k, b in enumerate(c.EVIDENCIAS):
        E.pon("PROB", {f"F{12 + k}": lista(f"PROB!F{12 + k}")[0], f"J{12 + k}": inicio(b)}) if b else E.vacio("PROB", "F J", [12 + k])
    E.pon("PROB", {"B12": lista("PROB!B12")[0]})
    if c.EVIDENCIAS[3]:
        E.pon("PROB", {"B15": lista("PROB!B15")[0]})
    D.t("Efectos y su sustento", ["Efecto", "Sustento"], [["Limitado aprendizaje y desarrollo infantil", c.EFECTOS[0]], ["Deficiente alimentación, salud y prácticas de cuidado", c.EFECTOS[1]]])
    E.pon("PROB", {"J19": inicio(c.EFECTOS[0]), "J22": inicio(c.EFECTOS[1])})


def s_acciones(c, D, E):
    D.h("Acciones del proyecto")
    D.t("", ["Componente", "Acciones"], [[f"Componente {k + 1}", " / ".join(f"{a}" for a in x)] for k, x in enumerate(c.ACCIONES)])
    for (r0, n), x in zip(((40, 4), (44, 1), (45, 1), (46, 2)), c.ACCIONES):
        ops = lista(f"PROB!G{r0}")
        for k, a in enumerate(x):
            E.pon("PROB", {f"G{r0 + k}": next(o for o in ops if a.split()[0].lower() in o.lower() and a.split()[-1].lower()[:9] in o.lower())})
        E.vacio("PROB", "G", range(r0 + len(x), r0 + n))


def s_fechas(c, D, E):
    D.h("Calendario del proyecto")
    f = c.FECHAS
    D.t("", ["Etapa", "Inicio", "Fin"], [["Declaración de viabilidad", "", f["viable"]], ["Contratación del expediente técnico", *f["cet"]], ["Elaboración y aprobación del expediente técnico", *f["et"]],
                                          ["Contratación de la ejecución física", *f["cobra"]], ["Ejecución física", *f["obra"]], ["Inicio del funcionamiento", f["func"], ""]])
    E.pon("HORI", {"K8": f["viable"], "I10": f["cet"][0], "K10": f["cet"][1], "I12": f["et"][0], "K12": f["et"][1], "I14": f["cobra"][0], "K14": f["cobra"][1], "I16": f["obra"][0], "K16": f["obra"][1], "I18": f["func"]})


def s_oferta(c, D, E):
    D.h("Oferta del CIAI sin proyecto")
    k, cap, txt, acc, opt = c.OFERTA
    D.p(f"Capacidad actual en condiciones adecuadas: {cap} niñas y niños. {txt}")
    E.pon("BREC", {"B39": cont(["no se puede optimizar", "El CIAI existe y se puede"][k]), "G39": cap, "N39": opt})
    if acc:
        D.t("Acciones para optimizar la oferta", ["Factor", "Acción"], [list(x) for x in acc])
        D.p(f"Con esas acciones el CIAI podría atender a {opt} niñas y niños sin necesidad del proyecto.")
    E.tabla("BREC", 39, 42, "H J", [(a, inicio(b)) for a, b in acc])


def s_tecnico(c, D, E):
    D.h("Condiciones técnicas con el proyecto")
    rot = [CONDICIONES[0], CONDICIONES[1], CONDICIONES[2], "No colinda con hospital ni centro médico I-3 o mayor", "Las puertas no dan a una vía de alto tránsito", *CONDICIONES[6:]]
    D.t("", ["Condición", "Con el proyecto"], [[a, "Cumple" if v else "No cumple"] for a, v in zip(rot, c.CONDICIONES_PI)])
    for x, v in zip(("G25", "G27", "G29", "G31", "N25", "N27", "N29", "N31"), c.CONDICIONES_PI):
        E.pon("TECN", {x: "Cumple" if v else "No Cumple"})
    t, s, txt = c.LEGAL_PI
    D.p(f"Situación legal para ejecutar el proyecto. {txt}")
    E.pon("TECN", {"G37": cont(TITULARIDAD[t].split(" (")[0].strip()), "G39": cont(SANEAMIENTO[s][:34].strip())})


def s_incluye(c, D, E):
    D.h("Activos que interviene el proyecto")
    D.t("", ["Activo", "¿Forma parte del proyecto?", "Normativa aplicable"], [[INCLUIDOS[k], SI(x[0]), x[1] or "-"] for k, x in sorted(c.INCLUYE.items())])
    ops = lista("TECN!L56")
    for k in range(13):
        if k in c.INCLUYE:
            v, n = c.INCLUYE[k]
            E.pon("TECN", {f"L{56 + k}": ops[0 if v else 1], f"M{56 + k}": inicio(n, 2)})
        else:
            E.vacio("TECN", "L M", [56 + k])
    if c.OTROS:
        D.p(f"Otros ambientes complementarios: {c.OTROS}.")
        E.pon("TECN", {"G64": inicio(c.OTROS)})


def s_medidas(c, D, E):
    D.h("Medidas de reducción del riesgo")
    D.t("", ["Peligro", "Medida que ejecutará el proyecto"], [[alias(c, p), t] for p, t in c.MEDIDAS.items()])
    E.pon("TECN", {f"G{76 + PELIGROS.index(p)}": inicio(t) for p, t in c.MEDIDAS.items()})
    E.vacio("TECN", "G", [76 + k for k, p in enumerate(PELIGROS) if p not in c.MEDIDAS])


def s_alternativas(c, D, E):
    D.h("Alternativas de solución")
    D.t("", ["Alternativa", "Descripción técnica"], [[f"Alternativa {k + 1}", t] for k, t in enumerate(c.TECNOLOGIA)])
    E.tabla("TECN", 98, 100, "H", [(inicio(t),) for t in c.TECNOLOGIA])


def s_metas(c, D, E):
    D.h("Metas físicas")
    D.t("Infraestructura", ["Activo", "Acción", "Cantidad de ambientes", "Dimensión total", "Unidad"], [[AMBIENTES[k], ACCION[a], n, d, u] for k, (a, n, d, u) in sorted(c.METAS.items())])
    for k in range(9):
        if k in c.METAS:
            a, n, d, u = c.METAS[k]
            E.pon("TECN", {f"B{110 + k}": ACCION[a], f"L{110 + k}": n, f"N{110 + k}": d})
        else:
            E.vacio("TECN", "B N", [110 + k])
    eq, m1, m2, cap = c.OTRAS_METAS
    D.t("Equipos, mobiliario y capacitación", ["Rubro", "Acción", "Cantidad"], [[a, ACCION.get(x[0], x[0]), f"{x[1]} {u}"] for a, x, u in (
        ("Equipo de cocina", eq, "equipos"), ("Mobiliario de sala", m1, "muebles"), ("Mobiliario de cocina", m2, "muebles"), ("Capacitación de actores comunales", ("Talleres", cap), "eventos")) if x and x[1]])
    for x, r in ((eq, 124), (m1, 131), (m2, 132)):
        E.pon("TECN", {f"B{r}": ACCION[x[0]], f"L{r}": x[1]}) if x else E.vacio("TECN", "B L", [r])
    E.pon("TECN", {"B138": lista("TECN!B138")[0], "L138": cap})


def presupuesto(c, n):
    """Costo de cada componente y de los indirectos de la alternativa n (0, 1, 2)."""
    x = c.COSTOS[n]
    inf = round(sum(c.METAS[k][2] * cu for k, cu in x["unit"].items()), 2)
    med = round(sum(q * cu for _, q, cu in x["medidas"].values()), 2)
    comp = [inf, x["equipo"], sum(x["mobiliario"]), x["capacita"], med]
    return comp, x["indirectos"]


def s_presupuesto(c, D, E):
    for n, x in enumerate(c.COSTOS):
        h = f"COS{n + 1}"
        comp, ind = presupuesto(c, n)
        D.h(f"Presupuesto alternativa {n + 1}")
        D.t(f"Infraestructura, alternativa {n + 1}", ["Activo", "Unidad", "Metrado", "Costo unitario (S/)", "Parcial (S/)"], [[AMBIENTES[k], c.METAS[k][3], c.METAS[k][2], cu, round(c.METAS[k][2] * cu, 2)] for k, cu in sorted(x["unit"].items())])
        E.pon(h, {f"N{11 + k}": cu for k, cu in x["unit"].items()})
        E.vacio(h, "N", [11 + k for k in range(9) if k not in x["unit"]])
        a, b = x["mobiliario"]
        D.t(f"Equipos, mobiliario y capacitación, alternativa {n + 1}", ["Rubro", "Costo total (S/)"], [[r, v] for r, v in (("Equipo de cocina", x["equipo"]), ("Mobiliario de sala", a), ("Mobiliario de cocina", b), ("Capacitación", x["capacita"])) if v])
        E.pon(h, {"M25": x["equipo"] or None, "M32": a or None, "M33": b or None, "M40": x["capacita"]})
        E.vacio(h, "M", [r for r, v in ((25, x["equipo"]), (32, a), (33, b)) if not v])
        D.t(f"Medidas de reducción del riesgo y de mitigación, alternativa {n + 1}", ["Peligro", "Unidad", "Cantidad", "Costo unitario (S/)", "Costo total (S/)"], [[alias(c, p), u, q, cu, round(q * cu, 2)] for p, (u, q, cu) in x["medidas"].items()])
        for p, (u, q, cu) in x["medidas"].items():
            E.fila(h, 47 + PELIGROS.index(p), "J L M N", (cont(u), q, cu, round(q * cu, 2)))
        E.vacio(h, "L M N", [47 + k for k, p in enumerate(PELIGROS) if p not in x["medidas"]])
        dire = round(sum(comp), 2)
        D.t(f"Costos indirectos, alternativa {n + 1}", ["Concepto", "% del costo directo", "Monto (S/)"], [[a, pct(round(v / dire, 4)), v] for a, v in zip(INDIRECTOS, ind)])
        E.pon(h, {f"E{70 + k}": v for k, v in enumerate(ind)})
        D.t(f"Resumen, alternativa {n + 1}", ["Concepto", "S/"], [["Costo directo", dire], ["Costos indirectos", round(sum(ind), 2)], ["COSTO TOTAL DE INVERSIÓN", round(dire + sum(ind), 2)]])
        s = "" if n == 0 else f"-alt{n + 1}"
        E.controles |= {f"inversion-total{s}": round(dire + sum(ind), 2), f"costo-directo{s}": dire}
        if n == 0:
            E.controles["costos-indirectos"] = round(sum(ind), 2)


def s_reposicion(c, D, E):
    D.h("Reposición de activos durante la operación")
    for n, filas in enumerate(c.REPOSICION):
        if not filas:
            continue
        anios = sorted({a for x in filas for a in x[3]})
        D.t(f"Reposición, alternativa {n + 1} (S/)", ["Activo", "Unidad", "Cantidad", *[f"Año {a}" for a in anios]], [[*x[:3], *[x[3].get(a, "") for a in anios]] for x in filas])
        for k, x in enumerate(filas):
            r, h = 86 + k, f"COS{n + 1}"
            E.pon(h, {f"B{r}": inicio(x[0], 2), f"D{r}": cont(x[1]), f"E{r}": x[2], **{f"{'FGHIJKLMNO'[a - 1]}{r}": v for a, v in x[3].items()}})
            E.vacio(h, " ".join("FGHIJKLMNO"[a - 1] for a in range(1, 11) if a not in x[3]), [r])
        E.vacio(f"COS{n + 1}", "B E", [86 + len(filas)])


def s_oym_con(c, D, E):
    for n, v in enumerate(c.OYM_CON):
        D.h(f"O&M alternativa {n + 1}")
        _oym(c, D, E, f"COS{n + 1}", "NO", 10, v, f"con (alternativa {n + 1})")
    E.controles["oym-con"] = total_oym(c.OYM_CON[0])


def reparto(total, partes):
    """Montos por trimestre; el último con gasto lleva el redondeo."""
    v = [round(total * p, 2) for p in partes]
    k = max(i for i, p in enumerate(partes) if p)
    v[k] = round(total - sum(x for i, x in enumerate(v) if i != k), 2)
    return v


def s_cronograma(c, D, E):
    for n, cr in enumerate(c.CRONOGRAMA):
        comp, ind = presupuesto(c, n)
        filas = [(COMPONENTES[k], reparto(comp[k], cr[k]), T8, 135 + 2 * k) for k in range(5) if comp[k]] + [(INDIRECTOS[k], reparto(ind[k], cr[5 + k]), I8, 148 + k) for k in range(5)]
        D.h(f"Cronograma alternativa {n + 1}")
        D.t(f"Cronograma de inversión por trimestre, alternativa {n + 1} (S/)", ["Concepto", *[f"Trim. {t}" for t in range(1, 9)], "Total"], [[a, *[x or "" for x in v], round(sum(v), 2)] for a, v, _, _ in filas])
        for _, v, cols, r in filas:
            for q, x in zip(cols, v):
                E.pon(f"COS{n + 1}", {f"{q}{r}": x}) if x else E.vacio(f"COS{n + 1}", q, [r])
    if c.CONCURRENTE:
        D.p(f"Control concurrente de la alternativa 1 (no forma parte del costo de inversión): S/ {rural.num(c.CONCURRENTE)}.")
        E.pon("COS1", {"L156": c.CONCURRENTE})
    else:
        E.vacias.append("COS1!L156")


def s_social(c, D, E):
    D.h("Evaluación social")
    filas = []
    for n in range(len(c.COSTOS)):
        v = round(vac(c, n), 2)
        b = round(v / (c.POBLACION[4] * 11), 2)
        filas.append([f"Alternativa {n + 1}", v, b])
        s = "" if n == 0 else f"-alt{n + 1}"
        E.controles |= {f"vac{s}": v, f"costo-beneficiario{s}": b}
    D.t("Costo eficacia a precios sociales (tasa de 8 %)", ["Alternativa", "Valor actual de los costos (S/)", "Costo por beneficiario (S/)"], filas)


def s_sostenible(c, D, E):
    D.h("Sostenibilidad")
    D.t("Capacidad institucional", ["Condición", "Descripción", "Documento del PNCM"], [[a, *x] for a, x in zip(("Órgano técnico responsable", "Recursos para la operación y mantenimiento", "Arreglos institucionales"), c.SOSTENIBLE)])
    for k, (a, b) in enumerate(c.SOSTENIBLE):
        E.pon("SOST", {f"G{8 + k}": inicio(a), f"M{8 + k}": inicio(b, 2)})
    D.t("Riesgos del proyecto", ["Riesgo", "Probabilidad", "Impacto"], [[RIESGOS[k], PROB_TXT[p], IMP_TXT[i]] for k, (p, i) in sorted(c.RIESGOS.items())])
    for k in range(8):
        E.pon("SOST", {f"J{17 + k}": c.RIESGOS[k][0], f"K{17 + k}": c.RIESGOS[k][1]}) if k in c.RIESGOS else E.vacio("SOST", "J K", [17 + k])


def s_plan(c, D, E):
    D.h("Plan de implementación")
    for que, r0 in (("Expediente técnico", 10), ("Supervisión", 20), ("Ejecución", 30)):
        filas = c.PLAN[que]
        D.t(f"{que}: actividades", ["Actividad", "Inicio", "Fin", "Órgano responsable", *[f"T{t}" for t in range(1, 9)]], [[*x[:4], *["X" if t in x[4] else "" for t in range(1, 9)]] for x in filas])
        for k, x in enumerate(filas):
            E.pon("GEST", {f"B{r0 + k}": inicio(x[0], 2), f"F{r0 + k}": x[1], f"G{r0 + k}": x[2], f"H{r0 + k}": inicio(x[3], 2), **{f"{'JKLMNOPQ'[t - 1]}{r0 + k}": "X" for t in x[4]}})
            E.vacio("GEST", " ".join("JKLMNOPQ"[t - 1] for t in range(1, 9) if t not in x[4]), [r0 + k])
        E.vacio("GEST", "B F G H", [r0 + len(filas)])


def s_gestion(c, D, E):
    D.h("Gestión del proyecto")
    rot = ["Saneamiento técnico legal o arreglo institucional", "Factibilidad de agua, desagüe y electricidad", "Certificado de parámetros urbanísticos", "Licencia de construcción"]
    D.t("Requisitos previos a la ejecución", ["Requisito", "¿Corresponde?", "Estado situacional"], [[rot[k], "X" if x else "", x or "No corresponde"] for k, x in enumerate(c.REQUISITOS)])
    for k, x in enumerate(c.REQUISITOS):
        E.pon("GEST", {f"G{51 + k}": "X", f"H{51 + k}": inicio(x)}) if x else E.vacio("GEST", "G", [51 + k])


def s_acta(c, D, E):
    for t in c.ACTA:
        D.p(t)
    E.pon("GEST", {"B44": MODALIDAD[c.MODALIDAD], "B64": FUENTE[c.FUENTE]})


def s_ambiental(c, D, E):
    D.h("Impacto ambiental")
    for que, r0, filas in (("la ejecución", 9, c.AMBIENTAL[0]), ("el funcionamiento", 13, c.AMBIENTAL[1])):
        D.t(f"Impactos durante {que}", ["Impacto negativo", "Medida de mitigación", "Costo (S/)"], [list(x) for x in filas])
        E.tabla("AMBI", r0, r0 + 2, "B F I", [(inicio(a), inicio(b), v) for a, b, v in filas])


def s_marco(c, D, E):
    D.h("Marco lógico y conclusiones")
    a, b = c.MARCO
    D.p(f"Meta del indicador de fin: {a} % de niñas y niños con adecuado desarrollo infantil. Meta del indicador de propósito: {b} % de usuarios que reciben el servicio en condiciones adecuadas.")
    E.pon("MML", {"H9": a, "H11": b})
    D.p("CONCLUSIONES Y RECOMENDACIONES")
    for t in c.CONCLUSIONES:
        D.p(t)
    E.pon("CONC", {"B6": "*"})


def s_anexos(c, D, E):
    D.h("Anexos que se presentan con la ficha")
    D.t("", ["Anexo", "¿Se presenta?"], [[a, SI(v)] for a, v in zip(ANEXOS, c.ANEXOS)])
    E.pon("ANEX", {f"P{7 + k}": SI(v) for k, v in enumerate(c.ANEXOS)})


# ================================================================== armar un caso
def vac(c, n):
    """VAC a precios sociales de la alternativa n, calculado aparte de la ficha (instructivo, sección 10)."""
    comp, ind = presupuesto(c, n)
    inv = sum(comp[:3]) / 1.18 + comp[3] / 1.08 + (comp[4] + sum(ind)) * .79
    oym = lambda v: total_oym((v[0], {})) * .79 + total_oym(({}, v[1])) / 1.18  # noqa: E731
    inc = oym(c.OYM_CON[n]) - oym(c.OYM_SIN)
    flujo = [inc + sum(x[3].get(a, 0) for x in c.REPOSICION[n]) / 1.18 for a in range(1, 11)]
    flujo[9] -= comp[0] / 1.18 * .1  # valor residual de la infraestructura
    return inv + sum(v / 1.08 ** (k + 1) for k, v in enumerate(flujo))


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
    sal = E.salida(c)
    (carpeta / "esperado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: fte-ciai. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-ciai/{carpeta.name}\n", encoding="utf-8")
    return E
