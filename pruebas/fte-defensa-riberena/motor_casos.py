"""Motor de los casos de prueba de la FTE de defensas ribereñas (MINAGRI; plantilla conocimiento/plantillas/fte-defensa-riberena).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Los costos (sección 11), los tipos
de suelo y el árbol de problemas tienen las mismas celdas que la FTE de riego y usan su motor.

Uso:  python pruebas/fte-defensa-riberena/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import importlib.util
import json
from pathlib import Path

_e = importlib.util.spec_from_file_location("motor_riego", Path(__file__).resolve().parents[1] / "fte-riego" / "motor_casos.py")
riego = importlib.util.module_from_spec(_e)
_e.loader.exec_module(riego)
rural = riego.rural
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE DEFENSAS RIBEREÑAS (no es un documento oficial)"
Bloques, F, cont, inicio, pct, num = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.pct, rural.num
SI, sino, presupuesto, acciones, reparte, anual = riego.SI, riego.sino, riego.presupuesto, riego.acciones, riego.reparte, riego.anual
s_presupuesto, s_cronograma, s_arbol_riego = riego.s_presupuesto, riego.s_cronograma, riego.s_arbol

HOJAS = {"S2": "AREA DE ESTUDIO", "IUP": "Identificación UP", "S3": "UNIDAD PRODUCTORA", "S4": "INVOLUCRADOS", "S5": "PROBLEMA-OBJETIVO", "S6": "HORIZONTE DE EVALUACIÓN", "S7": "BRECHA DE SERVICIO", "S8": "ANALISIS TÉCNICO",
         "S9": "GESTIÓN", "S10": "SOSTENIBILIDAD", "S11": "COSTO TOTAL", "S12": "EVALUACION SOCIAL", "S14": "CONCLUSIONES", "CEV": "Costos Evitados", "PRO": "Protocolo final"}
PELIGROS = riego.PELIGROS
NIVEL = {"B": "Bajo", "M": "Medio", "A": "Alto", "X": "Muy Alto"}
GRADO = {"A": "Alto", "M": "Medio", "B": "Bajo"}
PREGUNTAS = ["¿Un desastre podría ocasionar la pérdida de vidas humanas?", "¿Podría dejar personas heridas o enfermas?", "¿Obligaría a rehabilitar o recuperar el proyecto?", "¿Interrumpiría el servicio de protección?",
             "¿Qué impactos tendría esa interrupción?", "¿El proyecto se afectaría si fallan los bienes o servicios que utiliza?"]


class Esperado(rural.Esperado):
    def pon(self, hoja, datos):
        super().pon(hoja, {c: "VERDADERO" if v is True else v for c, v in datos.items()})

    def salida(self, caso):
        for k, otros in getattr(caso, "TAMBIEN", {}).items():  # otras respuestas correctas para la misma celda
            self.celdas[k] = [self.celdas[k], *otros]
        return {**super().salida(caso), "plantilla": "fte-defensa-riberena", "hojas": HOJAS}


# ================================================================== secciones: (caso, documento, esperado)
LUGAR = ["N°", "Departamento", "Provincia", "Distrito", "Localidad"]


def s_general(c, D, E):
    D.h("Datos generales")
    D.p(f"Nombre del proyecto: {c.PROYECTO}.")
    D.t("Área de estudio", LUGAR, [[k + 1, *x] for k, x in enumerate(c.ESTUDIO)])
    D.t("Área de influencia (área inundable)", LUGAR, [[k + 1, *x] for k, x in enumerate(c.INFLUENCIA)])
    D.p(f"Croquis del área inundable: {c.CROQUIS}.")
    nivel, entidad, uf, resp = c.INSTITUCION
    D.p(f"Formula el proyecto la unidad formuladora «{uf}» de la entidad {entidad} ({nivel.lower()})." + (f" Responsable de la unidad formuladora: {resp}." if resp else ""))
    D.p(c.TEXTO_BRECHA)
    E.pon("", {"R17": nivel, "R19": {"~": entidad}, "R21": {"~": uf}, "R23": {"~": resp} if resp else None, "B44": c.NATURALEZA, "M58": c.PUNTOS})
    if not resp:
        E.vacias.append("R23")
    E.tabla("S2", 19, 21, "C G K O", c.ESTUDIO)
    E.tabla("S2", 27, 29, "C G K O", c.INFLUENCIA)
    E.pon("S2", {"G37": inicio(c.CROQUIS, 2)})


s_fisico = riego.s_fisico


def s_peligros(c, D, E):
    """c.PELIGROS: {peligro: (antecedentes o None, estudios o None)}; None = No."""
    D.h("Peligros en el área de estudio")
    D.t("Antecedentes y estudios de los peligros", ["Peligro", "¿Hay antecedentes de ocurrencia?", "Características de los antecedentes", "¿Hay estudios que lo pronostican?", "Características de los estudios"],
        [[p, SI(a), a or "", SI(s), s or ""] for p, (a, s) in c.PELIGROS.items()])
    for p, (a, s) in c.PELIGROS.items():
        r = 82 + PELIGROS.index(p)
        E.pon("S2", {f"G{r}": sino(a), f"I{r}": inicio(a), f"Q{r}": sino(s), f"S{r}": inicio(s)})


def s_frecuencia(c, D, E):
    """c.FRECUENCIA: {peligro: (frecuencia, intensidad, fuente) o None si no existe en el área}."""
    D.h("Frecuencia e intensidad de los peligros")
    D.t("Caracterización de los peligros", ["Peligro", "¿Existe en el área?", "Frecuencia", "Intensidad", "Fuente de información"],
        [[p, SI(x), *((NIVEL[x[0]], NIVEL[x[1]], x[2]) if x else ("", "", ""))] for p, x in c.FRECUENCIA.items()])
    for p, x in c.FRECUENCIA.items():
        r = 103 + PELIGROS.index(p)
        E.pon("S2", {f"G{r}": sino(x), **({f"J{r}": NIVEL[x[0]], f"M{r}": NIVEL[x[1]], f"S{r}": inicio(x[2], 1)} if x else {})})
    if c.PREGUNTAS:
        D.t("Efectos de un desastre", ["Pregunta", "Respuesta", "Comentario"], [[PREGUNTAS[k], SI(v), t] for k, (v, t) in c.PREGUNTAS.items()])
        for k, (v, t) in c.PREGUNTAS.items():
            E.pon("S2", {f"Q{125 + k}": sino(v), f"S{125 + k}": inicio(t)})


def _ups(c, D, E, desde, hasta):
    u = list(enumerate(c.UPS))[desde:hasta]
    D.h(f"Unidades productoras {desde + 1} a {min(hasta, len(c.UPS))}: ubicación")
    D.t("Ubicación y datos generales", ["N°", "Unidad productora", "Este (UTM)", "Norte (UTM)", "Cota (msnm)", "Año de construcción", "Entidad ejecutora", "Descripción", "Sección del río", "Cota del pelo de agua (msnm)"],
        [[k + 1, x[0], *("" if v is None else v for v in x[1])] for k, x in u])
    D.h(f"Unidades productoras {desde + 1} a {min(hasta, len(c.UPS))}: vulnerabilidad y riesgo")
    D.t("Análisis de vulnerabilidad y riesgo", ["N°", "Unidad productora", "Exposición", "Grado", "Fragilidad", "Grado ", "Resiliencia", "Grado  ", "Daño probable", "Vulnerabilidad", "Riesgo"],
        [[k + 1, x[0], x[2][0], GRADO[x[2][1]], x[3][0], GRADO[x[3][1]], x[4][0], GRADO[x[4][1]], x[5], {"A": "Alta", "M": "Media", "B": "Baja"}[x[6][0]], GRADO[x[6][1]]] for k, x in u])
    for k, (nom, g, ex, fr, re_, dano, res) in u:
        d = 40 * k
        este, norte, cota, anio, ejec, desc, secc, pelo = g
        E.pon("IUP", {f"D{11 + d}": cont(nom), f"D{13 + d}": este, f"D{14 + d}": norte, f"D{15 + d}": cota, f"F{13 + d}": anio, f"F{15 + d}": inicio(ejec, 2), f"I{13 + d}": inicio(desc), f"F{16 + d}": cont(secc) if secc else None, f"J{16 + d}": pelo,
                      f"C{19 + d}": inicio(ex[0]), f"F{19 + d}": inicio(fr[0]), f"I{19 + d}": inicio(re_[0]), f"L{19 + d}": inicio(dano), f"D{29 + d}": GRADO[ex[1]], f"G{29 + d}": GRADO[fr[1]], f"J{29 + d}": GRADO[re_[1]],
                      f"E{30 + d}": "Existe Vulnerabilidad " + {"A": "Alta", "M": "Media", "B": "Baja"}[res[0]], f"K{30 + d}": "Existe Riesgo " + GRADO[res[1]]})


def s_ups(c, D, E):
    D.h("Unidades productoras en riesgo")
    n = len(c.UPS)
    D.p(f"La simulación hidráulica del río identifica {n} unidades productoras de bienes y servicios públicos dentro del área inundable.")
    E.pon("S2", {"Q135": n})
    for a in range(0, n, 3):
        _ups(c, D, E, a, a + 3)
    for k in range(n, min(n + 2, 20)):
        E.vacias += [f"IUP!D{11 + 40 * k}", f"IUP!D{29 + 40 * k}"]


FACTORES = ["Tipo de construcción", "Aplicación de normas de construcción", "Capacidades de los operadores para responder ante un evento natural", "Capacidades de respuesta de la organización ante una contingencia",
            "Capacidades financieras de la entidad para la respuesta", "Existencia de recursos financieros para la respuesta"]


def s_defensa(c, D, E):
    """Sección 3: la defensa ribereña que ya existe (solo Recuperación)."""
    u = c.DEFENSA
    D.h("Diagnóstico de la defensa ribereña existente")
    D.p(f"Nombre de la unidad productora existente: {u['nombre']}. Situación actual del servicio de protección: {u['situacion']}")
    E.pon("S3", {"F14": cont(u["nombre"]), "M29": inicio(u["situacion"])})
    D.t("Localización de la defensa existente", [*LUGAR, "Este (UTM)", "Norte (UTM)"], [[k + 1, *x] for k, x in enumerate(u["ubicacion"])])
    E.tabla("S3", 19, 21, "C F I L O Q", u["ubicacion"])
    D.t("Estado de los activos existentes", ["Activo", "Norma técnica", "¿Cumple?", "Estado situacional", "Acciones correctivas"], [[a, n, SI(s), e, x] for a, n, s, e, x, _ in u["activos"]])
    est = [x for x in u["activos"] if "rganización" not in x[0]]
    org = [x for x in u["activos"] if "rganización" in x[0]]
    for r, x in [*zip((36, 37, 38), est), *((39, x) for x in org)]:
        E.pon("S3", {f"G{r}": cont(x[1][:28]), f"I{r}": sino(x[2]), f"J{r}": inicio(x[3]), f"O{r}": inicio(x[4])})
    E.vacio("S3", "G I J O", range(36 + len(est), 39))
    D.h("Mantenimiento de la defensa existente")
    D.p(f"La entidad cuenta con un plan operativo de mantenimiento aprobado con {u['plan']}." if u["plan"] else "La entidad no cuenta con un plan operativo de mantenimiento aprobado.")
    E.pon("S3", {"XFC46" if u["plan"] else "XFD46": True, "B48": inicio(u["plan"], 2) if u["plan"] else None} if u["plan"] else {})
    m = [(r + 17, x[0], x[5]) for r, x in [*zip((36, 37, 38), est), *((39, x) for x in org)] if x[5]]
    D.t("Último mantenimiento", ["Activo", "Fecha", "Tipo", "Acciones realizadas", "Costo (S/)", "¿Hay fondos este año?", "¿Hay materiales, personal y gestión?", "Restricciones", "Área responsable"],
        [[a, x[0], {"R": "Rutinario", "P": "Periódico", "C": "Correctivo"}[x[1]], x[2], x[3], SI(x[4]), SI(x[5]), x[6], x[7]] for _, a, x in m])
    for r, _, x in m:
        E.pon("S3", {f"G{r}": x[0], f"{dict(R='XFB', P='XFC', C='XFD')[x[1]]}{r}": True, f"I{r}": inicio(x[2]), f"K{r}": x[3], f"M{r}": sino(x[4]), f"O{r}": sino(x[5]), f"Q{r}": inicio(x[6]), f"T{r}": inicio(x[7], 2)})
    n = len(u["protegidas"])
    D.t("Unidades productoras protegidas por la defensa existente", ["Año", "Unidades productoras protegidas"], [[2026 - n + k, v] for k, v in enumerate(u["protegidas"])])
    E.pon("S3", {f"{x}62": v for x, v in zip("FGHIJ"[5 - n:], u["protegidas"])})


def s_exposicion(c, D, E):
    u = c.DEFENSA
    D.h("Exposición y vulnerabilidad de la defensa existente")
    D.t("Exposición de la defensa existente a los peligros", ["Peligro", "Nivel de exposición"], [[p, NIVEL[v]] for p, v in u["exposicion"].items()])
    for p, v in u["exposicion"].items():
        E.pon("S3", {f"XF{'ABCD'['BMAX'.index(v)]}{69 + PELIGROS.index(p)}": True})
    D.t("Vulnerabilidad de la defensa existente", ["Factor", "Nivel de vulnerabilidad"], [[FACTORES[k], NIVEL[v]] for k, v in enumerate(u["vulnerabilidad"])])
    for k, v in enumerate(u["vulnerabilidad"]):
        E.pon("S3", {f"XF{'ABCD'['BMAX'.index(v)]}{90 + k}": True})
    D.t("Puntos del mapa de peligros de la defensa", ["Activo expuesto", "Este", "Norte"], [list(x) for x in u["mapa"]])
    D.p(f"Fuente del mapa de peligros: {u['mapa_fuente']}.")
    E.tabla("S3", 101, 103, "N Q S", [(inicio(a, 2), b, n) for a, b, n in u["mapa"]])
    E.pon("S3", {"E103": inicio(u["mapa_fuente"], 2)})


def s_sin_defensa(c, D, E):
    """Creación: el tramo no tiene defensa; la sección 3 queda vacía."""
    D.p(c.SIN_DEFENSA)
    E.vacias += ["S3!F14", "S3!C19", "S3!O19", "S3!M29", "S3!G36", "S3!J36", "S3!O36", "S3!J39", "S3!G53", "S3!K53", "S3!J62", "S3!N101", "S3!E103", "S3!XFC69", "S3!XFD69", "S3!XFC90", "S3!XFD90"]


def s_involucrados(c, D, E):
    D.h("Población e involucrados")
    n, fam, t, f = c.POBLACION
    D.p(f"Población afectada por el problema: {num(n)} habitantes ({num(fam)} familias), de tipo {t.lower()}. Fuente: {f}.")
    E.pon("S4", {"B16": n, "E16": t, "K16": inicio(f, 2)})
    if c.OTRA_POB:
        n, t, f = c.OTRA_POB
        D.p(f"Otros involucrados: {num(n)} habitantes, población {t.lower()} que no vive en el área inundable y a la que afectará el tránsito de la obra. Fuente: {f}.")
        E.pon("S4", {"B22": n, "E22": t, "K22": inicio(f, 1)})
    else:
        E.vacio("S4", "B E K", [22])
    D.t("Matriz de involucrados", ["Agente", "Posición", "Problemas percibidos", "Intereses o expectativas", "Contribución"], [[x[0], *x[2:]] for x in c.AGENTES])
    E.tabla("S4", 30, 39, "B E H K N", [(a, b, inicio(x), inicio(y), inicio(z)) for _, a, b, x, y, z in c.AGENTES])


def s_arbol(c, D, E):
    D.h("Problema, causas y efectos")
    D.p(f"Problema central: {c.PROBLEMA}.")
    D.t("Causas", ["Causa directa", "Sustento", "Causas indirectas"], [[a, b, " / ".join(x)] for a, b, x in c.CAUSAS])
    D.t("Efectos", ["Efecto", "Sustento"], [x for a, b, ei in c.EFECTOS for x in [[f"Directo: {a}", b], *([f"Indirecto (de «{a}»): {i}", s] for i, s in ei)]])
    E.pon("S5", {"B16": c.PROBLEMA})
    for k, (a, b, x) in enumerate(c.CAUSAS):
        E.pon("S5", {f"B{22 + 3 * k}": a, f"F{22 + 3 * k}": inicio(b), **{f"J{22 + 3 * k + i}": v for i, v in enumerate(x)}})
        E.vacio("S5", "J", range(22 + 3 * k + len(x), 25 + 3 * k))
    for k, (a, b, x) in enumerate(c.EFECTOS):
        r = 37 + 3 * k
        E.pon("S5", {f"B{r}": a, f"F{r}": inicio(b)})
        for i, (v, s) in enumerate(x):
            E.pon("S5", {f"J{r + i}": v, f"N{r + i}": inicio(s)})


def s_acciones(c, D, E):
    D.h("Acciones y alternativas de solución")
    m = [i for _, _, x in c.CAUSAS for i in x]
    D.t("Acciones por causa indirecta", ["Código", "Causa indirecta que resuelve", "Acción"], [[f"a {k}", m[int(k[0]) - 1], f"{n} – {a}"] for k, (n, a) in c.ACCIONES.items()])
    for k, (n, a) in c.ACCIONES.items():
        r = 56 + 3 * (int(k[0]) - 1) + int(k[2]) - 1
        E.pon("S5", {f"G{r}": n, f"I{r}": a})
    for i in range(1, 7):
        n = sum(k[0] == str(i) for k in c.ACCIONES)
        E.vacio("S5", "G I", range(56 + 3 * (i - 1) + n, 56 + 3 * i))
    D.t("Alternativas de solución", ["Alternativa", "Descripción", "Acciones excluyentes", "Acciones independientes", "Acciones complementarias"],
        [[k + 1, x[0], *(", ".join(f"a {v}" for v in t) or "Ninguna" for t in x[1:])] for k, x in enumerate(c.ALTERNATIVAS)])
    for k, x in enumerate(c.ALTERNATIVAS):
        r = 104 + 10 * k
        E.pon("S5", {f"B{r}": inicio(x[0])})
        for col, t in zip("FJN", x[1:]):
            E.pon("S5", {f"{col}{r + i}": [f"a {v}", v] for i, v in enumerate(t)})
    if len(c.ALTERNATIVAS) == 1:
        E.vacias += ["S5!B114", "S5!F114", "S5!N114", "S8!K126", "S8!I126", "S8!D64", "S11!M111", "S11!M144", "S11!M187", "S11!I598", "S12!H47", "S6!J17"]


def s_tecnico(c, D, E):
    D.h("Planteamiento técnico")
    D.t("Análisis de tecnología", ["Activo", "Tecnología", "Factores que la condicionan", "Sustento"], [[a, t, "; ".join(f), s] for a, t, f, s in c.TECNOLOGIA])
    for k, (a, t, f, s) in enumerate(c.TECNOLOGIA):
        E.pon("S8", {f"E{34 + k}": a, f"G{34 + k}": t, f"L{34 + k}": inicio(s), **{f"{x}{34 + k}": v for x, v in zip("IJK", f)}})
    E.vacio("S8", "E G", range(34 + len(c.TECNOLOGIA), min(36 + len(c.TECNOLOGIA), 44)))
    D.p(f"Medidas de reducción del riesgo de desastres. {c.MEDIDAS}")
    E.pon("S8", {"B49": inicio(c.MEDIDAS)})
    D.t("Resumen de las alternativas", ["Alternativa", "Tamaño", "Localización", "Tecnologías", "Resultado final", "Características del diseño", "Documentos de respaldo"],
        [[k + 1, a, b, "; ".join(t), r, d, s] for k, (a, b, t, r, d, s) in enumerate(c.RESUMEN)])
    for k, (a, b, t, r, d, s) in enumerate(c.RESUMEN):
        f = 59 + 5 * k
        E.pon("S8", {f"D{f}": inicio(a), f"F{f}": inicio(b), f"J{f}": inicio(r), f"L{f}": inicio(d), f"N{f}": inicio(s), **{f"H{f + i}": v for i, v in enumerate(t)}})


def s_horizonte(c, D, E):
    D.h("Horizonte, demanda y oferta")
    D.t("Horizonte de evaluación", ["Alternativa", "Años de ejecución", "Vida útil de la infraestructura (años)", "Años que durará la demanda"], [[k + 1, *x] for k, x in enumerate(c.HORIZONTE)])
    for col, x in zip("HJ", c.HORIZONTE):
        E.pon("S6", {f"{col}{r}": v for r, v in zip((17, 24, 26), x)})
    D.p(f"Demandan protección {c.DEMANDA} unidades productoras de bienes y servicios, cantidad que se mantiene los diez años de evaluación.")
    E.pon("S7", {"F37": c.DEMANDA})
    o = c.OFERTA
    if o:
        D.t("Oferta sin proyecto", ["Activo", "Unidades productoras que protege hoy", "Acciones de optimización", "Unidades productoras con la oferta optimizada"], [[a, h, "; ".join(x) or "No se puede optimizar", z] for a, h, x, z in o])
        for k, (a, h, x, z) in enumerate(o):
            r = 43 + 2 * k
            E.pon("S7", {f"D{r}": a, f"G{r}": h, f"L{r}": z, **{f"I{r + i}": inicio(t) for i, t in enumerate(x)}})
    else:
        D.p("Hoy no hay ninguna obra que dé el servicio: la oferta sin proyecto es cero.")


def s_metas(c, D, E):
    D.h("Metas físicas")
    for a in range(len(c.ALTERNATIVAS)):
        ac = acciones(c, a)
        D.t(f"Metas de la alternativa {a + 1}", ["Acción", "Cantidad (unidades)", "Dimensión", "Unidad de la dimensión"], [[f"{n} – {x}", c.METAS[a][k][0], c.METAS[a][k][1] or "", c.METAS[a][k][2]] for k, n, x in ac])
        for i, (k, _, _) in enumerate(ac):
            E.pon("S8", {f"I{89 + 37 * a + i}": c.METAS[a][k][0], f"K{89 + 37 * a + i}": c.METAS[a][k][1]})
        E.vacio("S8", "I K", range(89 + 37 * a + len(ac), 91 + 37 * a + len(ac)))
        E.vacio("S11", "B E M", (31 + 90 * a, 76 + 90 * a))  # las obras no se repiten como medidas de reducción del riesgo (su costo se duplicaría)


def s_mantenimiento(c, D, E):
    D.h("Costos de mantenimiento")
    D.p(f"Inicio de operaciones previsto: {c.INICIO_OPERA}. La defensa ribereña no tiene costos de operación.")
    nom = ["Personal", "Bienes", "Servicios", "Otros"]
    for a, (sin, con) in enumerate(c.OYM):
        E.pon("S11", {f"G{410 + 26 * a}": cont(str(c.INICIO_OPERA.split()[-1]))})
        for t, x, r0 in (("sin proyecto", sin, 417), ("con proyecto", con, 424)):
            if x is None:
                D.p(f"Sin proyecto no hay ningún costo de mantenimiento (alternativa {a + 1}), porque no existe defensa.")
                continue
            D.t(f"Costos anuales de mantenimiento {t}, alternativa {a + 1} (S/)", ["Rubro", *(f"Año {k + 1}" for k in range(10))], [[n, *anual(v)] for n, v in zip(nom, x) if v is not None])
            for i, v in enumerate(x):
                if v is not None:
                    E.pon("S11", {f"{q}{r0 + 26 * a + i}": m for q, m in zip("FGHIJKLMNO", anual(v))})
        E.vacio("S11", "F G", [r + 26 * a for r in (422, 429)])


COMP = riego.COMP


def s_social(c, D, E):
    D.h("Evaluación social: composición de los costos")
    f4 = c.FACTORES
    D.p(f"El proyecto se ubica en la {c.REGION}. Factores de corrección a precios sociales: mano de obra calificada {f4[0]}, semicalificada {f4[1]}, no calificada {f4[2]}; combustible ({f4[4]}) {f4[3]}.")

    def pon(cols, r0, comp, personal=False):
        filas = [None, None, r0, r0 + 1, r0 + 2, None] if personal else [r0 + i for i in range(6)]
        for i, x in enumerate(comp):
            if x:
                E.pon("S12", {f"{cols[0]}{filas[i]}": x, **({f"{cols[1]}{filas[i]}": f4[i - 2]} if i > 1 else {})})
    for a in range(len(c.ALTERNATIVAS)):
        r = presupuesto(c, a)
        f = r["inf"] + r["m1"] + r["int"] + r["m2"]
        D.t(f"Composición del costo de cada acción de la alternativa {a + 1}", ["Acción", *COMP], [[v[1], *(pct(x) if x else "" for x in c.COMPOSICION[v[0]])] for v in f])
        for k, v in enumerate(f):
            pon(("CE", "HJ")[a], 47 + 7 * k, c.COMPOSICION[v[0]])
    D.t("Composición del costo incremental de mantenimiento (para todas las alternativas)", ["Rubro", *COMP], [[n, *(pct(x) if x else "" for x in v)] for n, v in c.COMP_OYM.items()])
    for a in range(len(c.ALTERNATIVAS)):
        for n, v in c.COMP_OYM.items():
            r0 = {"Personal": 495, "Bienes": 499, "Servicios": 506, "Otros": 513}[n]
            pon(("CE", "HJ")[a], r0, v, r0 == 495)


def s_evitados(c, D, E):
    """Hoja Costos Evitados: agricultura y terrenos."""
    x = c.EVITADOS
    D.h("Costos evitados: agricultura")
    D.t("Área perdida por inundación o erosión", ["Sector", "Área (ha)", "Parte de la superficie que se pierde", "Valor neto de la producción a precios privados (S/ por ha al año)", "Valor neto de la producción a precios sociales (S/ por ha al año)"], [[s, h, pct(p), a, b] for s, h, p, a, b in x["sectores"]])
    D.t("Área agrícola afectada (se pierde la cosecha)", ["Cultivo", "Área (ha)", "Rendimiento (t por ha)" if x.get("toneladas") else "Rendimiento (kg por ha)", "Precio en chacra (S/ por kg)", "Costo de producción a precios privados (S/ por ha)", "Costo de producción a precios sociales (S/ por ha)"],
        [[n, h, r / 1000 if x.get("toneladas") else r, *q] for n, h, r, *q in x["cultivos"]])
    D.p(f"Factor de daños de los cultivos: {pct(x['danos'])}. Factor de corrección del precio social de la divisa: {x['divisa']}.")
    E.pon("CEV", {"E45": x["danos"], "I45": x["divisa"]})
    for k, (s, h, p, a, b) in enumerate(x["sectores"]):
        E.pon("CEV", {f"B{13 + k}": cont(s), f"E{13 + k}": h, f"F{68 + k}": p, f"H{68 + k}": a, f"H{83 + k}": b})
    for k, (n, h, r, pr, cp, cs) in enumerate(x["cultivos"]):
        E.pon("CEV", {f"H{13 + k}": n, f"K{13 + k}": h, f"E{28 + k}": r, f"F{28 + k}": pr, f"H{28 + k}": cp, f"H{37 + k}": cs})
    E.vacio("CEV", "B E", range(13 + len(x["sectores"]), 15 + len(x["sectores"])))


def s_evitados_up(c, D, E):
    x = c.EVITADOS
    D.h("Costos evitados por unidad productora")
    D.t("Costos que se evitan con el proyecto (S/)", ["Unidad productora", "Recuperación (reconstrucción)", "Rehabilitación", "Atención de la emergencia"], [[n, *("No requiere" if v == 0 else "" if v is None else v for v in t)] for n, t in x["ups"].items()])
    orden = [u[0] for u in c.UPS]
    for n, t in x["ups"].items():
        k = orden.index(n)
        for r0, v in zip((98, 123, 148), t):
            if v == 0:
                E.pon("CEV", {f"F{r0 + k}": "NO"})
            elif v:
                E.pon("CEV", {f"F{r0 + k}": "SI", f"G{r0 + k}": v})
    if x["otros"]:
        D.t("Otros costos evitados", ["Concepto", "Costo total (S/)"], [list(v) for v in x["otros"]])
        E.tabla("CEV", 173, 177, "C G", x["otros"])
    else:
        E.vacias += ["CEV!C173", "CEV!G173"]


def s_beneficios(c, D, E):
    D.h("Beneficios sociales")
    if len(c.BENEFICIOS) > 3:  # en una foto, la frase completa no entra en el ancho
        D.t("Procedencia de los beneficios sociales del proyecto", ["N°", "Beneficio"], [[k + 1, b] for k, b in enumerate(c.BENEFICIOS)])
    else:
        D.p("Procedencia de los beneficios sociales del proyecto: " + "; ".join(f"({k + 1}) {b}" for k, b in enumerate(c.BENEFICIOS)) + ".")
    E.tabla("S12", 18, 26, "B", [[b] for b in c.BENEFICIOS])


def s_gestion(c, D, E):
    D.h("Plan de implementación")
    for k, ((a, m), plan) in enumerate(zip(c.DURACION, c.PLAN_EJEC)):
        d = 33 * k
        dura = f"{m} meses" if not a else f"{a} año{'s' if a > 1 else ''} y {m} meses" if m else f"{a} años" if a > 1 else "un año"
        D.p(f"La fase de ejecución de la alternativa {k + 1} dura {dura}.")
        E.pon("S9", {f"D{15 + d}": a or ["-", 0], f"E{15 + d}": m or None})
        D.t(f"Actividades de la alternativa {k + 1}", ["Actividad", "Inicio", "Fin", "Responsable"], [[riego.PLAN[r], *x] for r, x in plan.items()])
        for r, x in plan.items():
            E.pon("S9", {f"F{r + d}": x[0], f"G{r + d}": x[1], f"H{r + d}": inicio(x[2], 2)})
    D.t("Condiciones previas relevantes", ["Fase", "Condición", "Estado situacional"], [[{"F": "Formulación y evaluación", "E": "Ejecución"}[f], riego.PREVIAS[k], t] for (f, k), t in c.PREVIAS.items()])
    for (f, k), t in c.PREVIAS.items():
        r = {"F": 190, "E": 196}[f] + k
        E.pon("S9", {f"H{r}": inicio(t), f"XFC{r}": True})


def s_acta(c, D, E):
    for t in c.ACTA:
        D.p(t)
    E.pon("S9", {f"XFD{151 + c.MODALIDAD}": True, f"XFD{211 + c.FINANCIA}": True, "B204": inicio(c.OPERADOR, 3)})
    E.vacio("S9", "XFD", [151 + k for k in range(5) if k != c.MODALIDAD] + [211 + k for k in range(5) if k != c.FINANCIA])


def s_sostenibilidad(c, D, E):
    D.h("Sostenibilidad")
    nom = ("Órgano técnico responsable de la operación y mantenimiento", "Disponibilidad oportuna de recursos para la operación y mantenimiento", "Arreglos institucionales para la fase de funcionamiento", "Capacidad de gestión del operador")
    D.t("Medidas de sostenibilidad", ["Aspecto", "Descripción", "Documento de sustento"], [[n, *x] for n, x in zip(nom, c.SOST)])
    for k, (a, b) in enumerate(c.SOST):
        E.pon("S10", {f"G{16 + k}": inicio(a), f"K{16 + k}": inicio(b, 1)})
    D.t("Riesgos para la sostenibilidad", ["Tipo", "Descripción", "Probabilidad", "Impacto", "Mitigación"], [list(x) for x in c.RIESGOS])
    E.tabla("S10", 27, 36, "B E H J L", [(a, inicio(b), p, i, inicio(m)) for a, b, p, i, m in c.RIESGOS])


def s_conclusiones(c, D, E):
    D.p("CONCLUSIONES")
    for t, r in zip(c.CONCLUSIONES, (12, 13, 14, 15)):
        D.p(t)
        E.pon("S14", {f"B{r}": "*"})
    D.p("RECOMENDACIONES")
    for t, r in zip(c.RECOMENDACIONES, (19, 20, 21, 22, 23)):
        D.p(t)
        E.pon("S14", {f"B{r}": "*"})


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
    if getattr(c, "VAN", None):  # si algún documento lo trae
        E.controles["van-social"] = c.VAN
    for k, v in getattr(c, "CONTROLES", {}).items():  # totales que cambia la fe de erratas
        E.controles[k] = v
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: fte-defensa-riberena. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-defensa-riberena/{carpeta.name}\n", encoding="utf-8")
    return E


def costo_social(c, a=0):
    """Inversión de la alternativa a precios sociales, calculada aparte de la ficha."""
    r, x, f = presupuesto(c, a), c.COSTOS[a], (1 / 1.18, 1.08, *c.FACTORES[:4])
    con = (1 + x["gg"] + x["util"]) * (1 + x["igv"])
    return sum(v[4] * con * sum(p * q for p, q in zip(c.COMPOSICION[v[0]], f)) for g in ("inf", "m1", "int", "m2") for v in r[g]) + r["total_otros"] / 1.18


def beneficios(c):
    """Costos evitados calculados aparte de la ficha: producción, terrenos y por unidad productora."""
    x = c.EVITADOS
    prod = sum(h * (r * p - cs) for _, h, r, p, _, cs in x["cultivos"]) * x["danos"] * x["divisa"] if x["cultivos"] else 0
    tierra = sum(h * p * s / .08 for _, h, p, _, s in x["sectores"]) * x["divisa"] if x["sectores"] else 0
    ups = [sum(t[k] or 0 for t in x["ups"].values()) for k in range(3)]
    return prod, tierra, *ups, sum(v for _, v in x["otros"])
