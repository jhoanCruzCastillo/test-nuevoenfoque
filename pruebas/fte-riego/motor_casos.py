"""Motor de los casos de prueba de la FTE de Infraestructura de Riego (MIDAGRI; plantilla conocimiento/plantillas/fte-riego).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Cada sección escribe su parte en el
documento y anota las celdas a las que corresponde. Los formatos de documento son los del motor de saneamiento rural.

Uso:  python pruebas/fte-riego/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import importlib.util
import json
from pathlib import Path

_e = importlib.util.spec_from_file_location("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
rural = importlib.util.module_from_spec(_e)
_e.loader.exec_module(rural)
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE INFRAESTRUCTURA DE RIEGO (no es un documento oficial)"
Bloques, F, cont, inicio, pct = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.pct

HOJAS = {"S2": "AREA DE ESTUDIO", "S3": "UNIDAD PRODUCTORA", "S4": "INVOLUCRADOS", "S5": "PROBLEMA-OBJETIVO", "S6": "HORIZONTE DE EVALUACIÓN", "S7": "BRECHA DE SERVICIO", "S8": "ANALISIS TÉCNICO",
         "S9": "GESTIÓN", "S10": "SOSTENIBILIDAD", "S11": "COSTO TOTAL", "S12": "EVALUACION SOCIAL", "S13": "MARCO LOGICO", "S14": "CONCLUSIONES", "BAL": "ReporteBalance", "VNP": "Evaluacion_economicaAnexo",
         "FUE": "Informacion", "IMP": "Area de Impacto", "CAR": "Caracterizacion", "VUL": "Vulnerabilidad", "VAT": "Vulnerabilidad_AT", "MRR": "MRR MACC (COSTOS)", "RES": "Resumen"}
PELIGROS = ["Inundaciones", "Movimientos en masa", "Lluvias intensas", "Helada", "Nevadas", "Friaje", "Sismos", "Sequías", "Vulcanismo", "Tsunamis", "Incendios forestales", "Erosión", "Vientos fuertes",
            "Incendios urbanos", "Radiación solar", "Otros"]
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
CAPACIDAD = ("Capacidades", "Capaciadades")
SI = lambda v: "Sí" if v else "No"  # noqa: E731
sino = lambda v: "SI" if v else "NO"  # noqa: E731


class Esperado(rural.Esperado):
    def pon(self, hoja, datos):
        super().pon(hoja, {c: "VERDADERO" if v is True else v for c, v in datos.items()})

    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "fte-riego", "hojas": HOJAS}


def marcados(c):
    return [p for p in PELIGROS if c.PELIGROS.get(p, (0,))[0]]


# ================================================================== secciones: (caso, documento, esperado)
def s_general(c, D, E):
    D.h("Datos generales")
    D.p(f"Nombre del proyecto: {c.PROYECTO}.")
    D.p(f"Unidad productora que se interviene: {c.UP}." + (f" Código de la unidad productora: {c.CODIGO}." if c.CODIGO else ""))
    D.t("Área de estudio", ["N°", "Departamento", "Provincia", "Distrito", "Localidad"], [[k + 1, *x] for k, x in enumerate(c.ESTUDIO)])
    D.t("Área de influencia", ["N°", "Departamento", "Provincia", "Distrito", "Localidad"], [[k + 1, *x] for k, x in enumerate(c.INFLUENCIA)])
    D.p(f"Croquis del área de estudio: elaborado con {c.CROQUIS}.")
    nivel, entidad, uf, resp = c.INSTITUCION
    D.p(f"Formula el proyecto la unidad formuladora «{uf}» de la entidad {entidad} ({nivel.lower()})." + (f" Responsable de la unidad formuladora: {resp}." if resp else ""))
    D.p(f"Contribución al cierre de la brecha «sistemas de riego en mal estado»: {c.SISTEMAS} sistema de riego mejorado.")
    E.pon("", {"R17": nivel, "R19": {"~": entidad}, "R21": {"~": uf}, "R23": {"~": resp} if resp else None, "M58": c.SISTEMAS})
    if not resp:
        E.vacias.append("R23")
    E.pon("S3", {"F14": c.UP, "J16": c.CODIGO})
    E.tabla("S2", 19, 21, "C G K O", c.ESTUDIO)
    E.tabla("S2", 27, 29, "C G K O", c.INFLUENCIA)
    E.pon("S2", {"G37": inicio(c.CROQUIS, 2)})
    if not c.CODIGO:
        E.vacias.append("S3!J16")


def s_fisico(c, D, E):
    D.h("Características del área de estudio")
    D.t("Tipos de suelo", ["Tipo de suelo", "Área (m2)", "Descripción", "Fuente"], [list(x) for x in c.SUELOS])
    E.tabla("S2", 45, 48, "B E H S", [(inicio(a), b, inicio(d), inicio(f, 2)) for a, b, d, f in c.SUELOS])
    D.t("Clima", ["Altitud (msnm)", "Temperatura media (°C)", "Humedad relativa (%)", "Precipitación anual (mm)", "Fuente"], [list(c.CLIMA)])
    a, t, h, p, f = c.CLIMA
    E.pon("S2", {"B51": a, "E51": t, "I51": h, "L51": p, "P51": inicio(f, 2), "B54": inicio(c.ACCESO, 4)})
    D.p(f"Accesibilidad y dinámica económica. {c.ACCESO}")
    D.t("Servicios públicos en la zona", ["Servicio", "Descripción"], [list(x) for x in c.SERVICIOS])
    D.t("Recursos e insumos disponibles en la zona", ["Recurso o insumo", "Descripción"], [list(x) for x in c.RECURSOS])
    E.tabla("S2", 60, 69, "B H", [(inicio(a, 2), inicio(b)) for a, b in c.SERVICIOS])
    E.tabla("S2", 60, 69, "P V", [(inicio(a, 2), inicio(b)) for a, b in c.RECURSOS])


def s_peligros(c, D, E):
    D.h("Peligros en el área de estudio")
    D.t("Peligros analizados", ["Peligro", "¿Puede afectar al sistema de riego?", "Fuente revisada", "¿Requiere más información de campo?"],
        [[p, SI(x[0]), x[1], SI(x[2])] for p, x in c.PELIGROS.items()])
    for p, (a, f, m) in c.PELIGROS.items():
        r = 90 + PELIGROS.index(p)
        E.pon("S2", {f"G{r}": sino(a), f"I{r}": inicio(f, 1), f"Q{r}": sino(m)})


def s_caracteriza(c, D, E):
    P = marcados(c)
    D.h("Caracterización de los peligros")
    D.t("Frecuencia", ["Peligro", "Ocurre en promedio cada (años)", "Veces que ocurriría en el horizonte de evaluación", "Fuente"], [[p, *c.FRECUENCIA[p]] for p in P])
    D.t("Intensidad", ["Peligro", "Tiempo que paralizaría el servicio", "Fuente"], [[p, *c.INTENSIDAD[p]] for p in P])
    for k, p in enumerate(P):
        a, n, f = c.FRECUENCIA[p]
        E.pon("CAR", {f"D{15 + k}": a, f"F{15 + k}": n, f"K{15 + k}": inicio(f, 1), f"D{33 + k}": c.INTENSIDAD[p][0], f"K{33 + k}": inicio(c.INTENSIDAD[p][1], 1)})
    E.vacio("CAR", "D F K", range(15 + len(P), 21))
    if c.IMPACTO:
        D.t("Área de impacto", ["Peligro", "Fuente del mapa", "Análisis"], [[p, *x] for p, x in c.IMPACTO.items()])
        for p, (f, t) in c.IMPACTO.items():
            r = 28 + 28 * P.index(p)
            E.pon("IMP", {f"E{r}": inicio(f, 1), f"B{r + 4}": inicio(t)})


def s_unidad(c, D, E):
    D.h("Diagnóstico de la unidad productora")
    D.t("Localización", ["N°", "Departamento", "Provincia", "Distrito", "Localidad", "Este (UTM)", "Norte (UTM)"], [[k + 1, *x] for k, x in enumerate(c.UBICACION)])
    E.tabla("S3", 23, 25, "C F I L O Q", c.UBICACION)
    ha, us, ta, res, q, km = c.UPGEN
    D.t("Información general", ["Área bajo riego (ha)", "Usuarios", "Tarifa actual (S/ por m3)", "Resolución que aprueba la tarifa", "Caudal del canal principal (l/s)" if c.EN_LITROS else "Caudal (m3/s)",
                                "Longitud del canal (m)" if c.EN_LITROS else "Longitud (km)"], [[ha, us, ta, res, q * 1000 if c.EN_LITROS else q, km * 1000 if c.EN_LITROS else km]])
    E.pon("S3", {"B31": ha, "E31": us, "F31": ta, "G31": cont(res.split(" (")[0]), "H31": q, "I31": km})
    D.t("Procesos", ["Proceso", "Situación actual"], [[a, b] for a, b in zip(("Captación/Derivación", "Conducción", "Distribución"), c.PROCESOS)])
    E.pon("S3", {f"M{39 + k}": inicio(t) for k, t in enumerate(c.PROCESOS)})


GRUPOS = {"c": (48, "Captación/Derivación"), "d": (53, "Conducción"), "t": (57, "Distribución"), "g": (61, "Gestión")}


def filas_activos(c):
    n = {}
    for x in c.ACTIVOS:
        r = GRUPOS[x[0]][0] + n.get(x[0], 0)
        n[x[0]] = n.get(x[0], 0) + 1
        yield r, x


def s_activos(c, D, E):
    D.h("Activos del sistema de riego")
    D.t("Estado de los activos", ["Proceso", "Activo", "Norma técnica", "¿Cumple?", "Estado situacional", "Acciones correctivas"], [[GRUPOS[x[0]][1], *x[1:3], SI(x[3]), *x[4:6]] for x in c.ACTIVOS])
    for r, x in filas_activos(c):
        E.pon("S3", {f"E{r}": x[1], f"G{r}": inicio(x[2], 2), f"I{r}": "Si" if x[3] else "No", f"J{r}": inicio(x[4]), f"O{r}": inicio(x[5])})


def s_mantenimiento(c, D, E):
    D.h("Mantenimiento de los activos")
    D.p(f"El operador cuenta con un plan operativo de mantenimiento, aprobado con {c.PLAN}." if c.PLAN else "El operador no cuenta con un plan operativo de mantenimiento.")
    E.pon("S3", {"XFA66" if c.PLAN else "XFC66": True, "B68": inicio(c.PLAN, 2) if c.PLAN else None})
    f = [(r, x[1], x[6]) for r, x in filas_activos(c) if x[6]]
    D.t("Último mantenimiento", ["Activo", "Fecha", "Tipo", "Acciones realizadas", "Costo (S/)", "¿Hay fondos este año?", "¿Hay materiales y personal?", "Restricciones", "Área responsable"],
        [[a, m[0], {"R": "Rutinario", "P": "Periódico", "C": "Correctivo"}[m[1]], *m[2:4], SI(m[4]), SI(m[5]), *m[6:]] for _, a, m in f])
    for r, _, m in f:
        r += 25
        E.pon("S3", {f"G{r}": m[0], f"{dict(R='XFB', P='XFC', C='XFD')[m[1]]}{r}": True, f"I{r}": inicio(m[2]), f"K{r}": m[3], f"M{r}": sino(m[4]), f"O{r}": sino(m[5]), f"Q{r}": inicio(m[6]), f"T{r}": inicio(m[7], 2)})


def s_volumen(c, D, E):
    n = len(c.VOLUMEN)
    D.t("Volumen de agua entregado", ["Año", "Volumen (m3)"], [[2026 - n + k, v] for k, v in enumerate(c.VOLUMEN)])
    E.pon("S3", {f"{x}91": v for x, v in zip("FGHIJ"[5 - n:], c.VOLUMEN)})


def s_exposicion(c, D, E):
    P = marcados(c)
    D.h("Exposición de los activos (sin proyecto)")
    D.t("Exposición", ["Activo", "Peligro", "¿Expuesto?", "¿Se puede disminuir la exposición?", "Comentario"], [[a, p, *(SI(v) for v in m[p]), t if p == P[0] else ""] for a, m, t in c.EXPUESTOS for p in P])
    for j, (a, m, t) in enumerate(c.EXPUESTOS):
        r = 96 + 6 * j
        E.pon("S3", {f"B{r}": a, f"I{r}": inicio(t)})
        for k, p in enumerate(P):
            E.pon("S3", {f"F{r + k}": "Si" if m[p][0] else "No", f"G{r + k}": "Si" if m[p][1] else "No"})
    D.t("Puntos del mapa de peligros", ["Activo", "Este", "Norte"], [list(x) for x in c.MAPA])
    D.p(f"Fuente del mapa de peligros: {c.MAPA_FUENTE}.")
    E.tabla("S3", 204, 206, "N Q S", c.MAPA)
    E.pon("S3", {"E206": inicio(c.MAPA_FUENTE, 2)})


def _vulnerabilidad(c, D, E, hoja, r0, r1, frag, resil, cuando):
    P, A = marcados(c), [x[0] for x in c.EXPUESTOS]
    D.t(f"Fragilidad de los activos ({cuando} proyecto). Escala: 0 baja, 1 media, 2 alta", ["Peligro", "Activo", "Tipo de construcción", "Puntaje", "Mantenimiento", "Puntaje "],
        [[p, A[j], *x] for p in P for j, x in enumerate(frag[p])])
    D.t(f"Resiliencia del servicio ({cuando} proyecto). Escala: 2 alta, 1 media, 0 baja", ["Peligro", "Capacidades del operador", "Puntaje", "Organización para la respuesta", "Puntaje "], [[p, *resil[p]] for p in P])
    for k, p in enumerate(P):
        for j, x in enumerate(frag[p]):
            r = r0 + 6 * k + j
            E.pon(hoja, {f"F{r}": inicio(x[0]), f"J{r}": x[1], f"K{r}": inicio(x[2]), f"P{r}": x[3]})
        x, r = resil[p], r1 + 4 * k
        E.pon(hoja, {f"D{r}": inicio(x[0]), f"I{r}": x[1], f"J{r}": inicio(x[2]), f"P{r}": x[3]})


def s_vulnerabilidad(c, D, E):
    D.h("Vulnerabilidad sin proyecto")
    _vulnerabilidad(c, D, E, "VUL", 8, 51, c.FRAGILIDAD, c.RESILIENCIA, "sin")
    _danos(c, D, E, "S3", 163, c.DANOS, "sin")


def _danos(c, D, E, hoja, r0, danos, cuando):
    P, A = marcados(c), [x[0] for x in c.EXPUESTOS]
    if danos:
        D.t(f"Daños y pérdidas probables {cuando} proyecto", ["Peligro", "Activo", "Tramo afectado", "Total del activo", "Daños y pérdidas"], [[p, a, *x] for (p, a), x in danos.items()])
    for (p, a), (t, n, d) in danos.items():
        r = r0 + 6 * P.index(p) + A.index(a)
        E.pon(hoja, {f"G{r}": cont(str(t)) if isinstance(t, str) else t, f"J{r}": n, f"K{r}": inicio(d)})


def s_riesgo_proyecto(c, D, E):
    P = marcados(c)
    D.h("Riesgo con proyecto")
    D.p(f"Medidas de reducción del riesgo de desastres. {c.MEDIDAS}")
    E.pon("S8", {"B49": inicio(c.MEDIDAS)})
    D.t("Exposición con proyecto", ["Activo", "Peligro", "¿Expuesto?", "¿Se puede cambiar de localización?", "Comentario"], [[a, p, SI(c.EXP_CP[a][p][0]), SI(c.EXP_CP[a][p][1]), c.EXP_CP[a][p][2]] for a, _, _ in c.EXPUESTOS for p in P])
    for j, (a, _, _) in enumerate(c.EXPUESTOS):
        for k, p in enumerate(P):
            x, r = c.EXP_CP[a][p], 239 + 6 * j + k
            E.pon("S8", {f"F{r}": "Si" if x[0] else "No", f"G{r}": "Si" if x[1] else "No", f"I{r}": inicio(x[2])})
    _vulnerabilidad(c, D, E, "VAT", 10, 53, c.FRAGILIDAD_CP, c.RESILIENCIA_CP, "con")
    _danos(c, D, E, "S8", 310, c.DANOS_CP, "con")
    if c.MRR:
        A = [x[0] for x in c.EXPUESTOS] + ["Capacidades del personal de la U.P. ante la presencia de corte del servicio.", "Capacidades a los beneficiarios ante la presencia de corte del servicio."]
        D.t("Costo de las medidas de reducción del riesgo", ["Activo", "Medida", "Reduce", "Peligro", "Costo (S/)"], [list(x) for x in c.MRR])
        n = {}
        for a, m, q, p, s in c.MRR:
            j = A.index(a)
            r = 7 + 6 * (j if j < len(c.EXPUESTOS) else 6 + j - len(c.EXPUESTOS)) + n.get(a, 0)
            n[a] = n.get(a, 0) + 1
            E.pon("MRR", {f"D{r}": inicio(m), f"L{r}": q, f"N{r}": p, f"P{r}": s})


def s_involucrados(c, D, E):
    D.h("Población e involucrados")
    n, t, f = c.POBLACION
    D.p(f"Población afectada por el problema: {rural.num(n)} habitantes ({c.UPGEN[1]} familias usuarias), de tipo {t.lower()}. Fuente: {f}.")
    E.pon("S4", {"B16": n, "E16": t, "K16": inicio(f, 2)})
    if c.OTRA_POB:
        n, t, f = c.OTRA_POB
        D.p(f"El distrito tiene en total {rural.num(n)} habitantes, población {t.lower()} que no es beneficiaria directa. Fuente: {f}.")
        E.pon("S4", {"B22": n, "E22": t, "K22": inicio(f, 1)})
    else:
        E.vacio("S4", "B E K", [22])
    D.t("Matriz de involucrados", ["Agente", "Posición", "Problemas percibidos", "Intereses o expectativas", "Contribución"], [list(x) for x in c.AGENTES])
    E.tabla("S4", 30, 39, "B E H K N", [(agente(a), b, inicio(x), inicio(y), inicio(z)) for a, b, x, y, z in c.AGENTES])
    if c.ENCUESTA:
        n, m, t = c.ENCUESTA
        D.p(f"Se encuestó a {n} pobladores sobre los peligros.")
        D.t("Percepción del riesgo", ["Peligro", "Percepción"], [[p, x] for p, x in m.items()])
        D.p(f"Análisis de los resultados de la encuesta: {t}")
        E.pon("S4", {"B44": n, "B53": inicio(t), **{f"H{44 + marcados(c).index(p)}": inicio(x) for p, x in m.items()}})


def s_arbol(c, D, E):
    D.h("Causas del problema")
    D.p("Problema central: los productores agrarios acceden a un servicio de agua para riego inadecuado.")
    D.t("", ["Causa directa", "Sustento", "Causas indirectas"], [[a, b, " / ".join(x)] for a, b, x in c.CAUSAS])
    D.h("Efectos del problema")
    D.t("", ["Efecto", "Sustento"], [x for a, b, ei in c.EFECTOS for x in [[f"Directo: {a}", b], *([f"Indirecto (de «{a}»): {i}", s] for i, s in ei)]])
    for k, (a, b, x) in enumerate(c.CAUSAS):
        E.pon("S5", {f"B{22 + 3 * k}": a, f"F{22 + 3 * k}": inicio(b), **{f"J{22 + 3 * k + i}": v for i, v in enumerate(x)}})
        E.vacio("S5", "J", range(22 + 3 * k + len(x), 25 + 3 * k))
    for k, (a, b, x) in enumerate(c.EFECTOS):
        r = 37 + 3 * k
        E.pon("S5", {f"B{r}": a, f"F{r}": inicio(b)})
        for i, (v, s) in enumerate(x):
            E.pon("S5", {f"J{r + i}": v, f"N{r + i}": inicio(s)})


def medios(c):
    return [i for _, _, x in c.CAUSAS for i in x]


def acciones(c, a):
    """Acciones de la alternativa en el orden de 8.06: excluyentes, independientes y complementarias."""
    return [(cod, *c.ACCIONES[cod]) for tipo in c.ALTERNATIVAS[a][1:] for cod in tipo]


def s_acciones(c, D, E):
    D.h("Acciones y alternativas de solución")
    m = medios(c)
    D.t("Acciones por causa indirecta", ["Código", "Causa indirecta que resuelve", "Acción"], [[f"a {k}", m[int(k[0]) - 1], f"{n} – {a}"] for k, (n, a) in c.ACCIONES.items()])
    for k, (n, a) in c.ACCIONES.items():
        r = 56 + 3 * (int(k[0]) - 1) + int(k[2]) - 1
        E.pon("S5", {f"G{r}": n, f"I{r}": a})
    for i in range(1, 7):
        n = sum(k[0] == str(i) for k in c.ACCIONES)
        E.vacio("S5", "G I", range(56 + 3 * (i - 1) + n, 56 + 3 * i))
    D.t("Alternativas", ["Alternativa", "Descripción", "Acciones excluyentes", "Acciones independientes", "Acciones complementarias"],
        [[k + 1, x[0], *(", ".join(f"a {v}" for v in t) or "Ninguna" for t in x[1:])] for k, x in enumerate(c.ALTERNATIVAS)])
    for k, x in enumerate(c.ALTERNATIVAS):
        r = 104 + 10 * k
        E.pon("S5", {f"B{r}": inicio(x[0])})
        for col, t in zip("FJN", x[1:]):
            E.pon("S5", {f"{col}{r + i}": [f"a {v}", v] for i, v in enumerate(t)})


def s_tecnico(c, D, E):
    D.h("Planteamiento técnico")
    D.t("Análisis de tecnología", ["Proceso", "Activo", "Tecnología", "Factores que la condicionan", "Sustento"], [[GRUPOS[g][1], a, t, "; ".join(f), s] for g, a, t, f, s in c.TECNOLOGIA])
    n = {}
    for g, a, t, f, s in c.TECNOLOGIA:
        r = {"c": 34, "d": 37, "t": 40}[g] + n.get(g, 0)
        n[g] = n.get(g, 0) + 1
        E.pon("S8", {f"E{r}": a, f"G{r}": t, f"L{r}": inicio(s), **{f"{x}{r}": v for x, v in zip("IJK", f)}})
    D.t("Resumen de las alternativas", ["Alternativa", "Tamaño", "Localización", "Tecnologías", "Resultado final", "Características del diseño", "Documentos de respaldo"],
        [[k + 1, a, b, "; ".join(t), r, d, s] for k, (a, b, t, r, d, s) in enumerate(c.RESUMEN)])
    for k, (a, b, t, r, d, s) in enumerate(c.RESUMEN):
        f = 59 + 5 * k
        E.pon("S8", {f"D{f}": inicio(a), f"F{f}": inicio(b), f"J{f}": inicio(r), f"L{f}": inicio(d), f"N{f}": inicio(s), **{f"H{f + i}": v for i, v in enumerate(t)}})
    D.t("Horizonte de evaluación", ["Alternativa", "Años de ejecución", "Vida útil de la infraestructura (años)", "Años que durará la demanda"], [[k + 1, *x] for k, x in enumerate(c.HORIZONTE)])
    for col, x in zip("HJ", c.HORIZONTE):
        E.pon("S6", {f"{col}{r}": v for r, v in zip((17, 24, 26), x)})
    if c.OPTIMIZA:
        D.p(f"Oferta optimizada de la estructura de captación: {c.OPTIMIZA[0]}. Con ello la capacidad llega a {c.OPTIMIZA[1]} Hm3 al año.")
        E.pon("S7", {"I43": inicio(c.OPTIMIZA[0]), "L43": c.OPTIMIZA[1]})
    else:
        D.p("La oferta actual no se puede optimizar con medidas de gestión.")


def corta(a):
    return a.replace(" (Bocatoma)", "").replace(" (incluye transición a canal)", "").rstrip(".")


def s_metas(c, D, E):
    D.h("Metas físicas")
    for a in range(len(c.ALTERNATIVAS)):
        ac = acciones(c, a)
        D.t(f"Metas de la alternativa {a + 1}", ["Acción", "Cantidad (unidades)", "Dimensión", "Unidad de la dimensión"], [[f"{n} – {x}", c.METAS[a][k][0], c.METAS[a][k][1] or "", (c.METAS[a][k][2] if c.METAS[a][k][1] else "")] for k, n, x in ac])
        for i, (k, _, _) in enumerate(ac):
            E.pon("S8", {f"I{89 + 37 * a + i}": c.METAS[a][k][0], f"K{89 + 37 * a + i}": c.METAS[a][k][1]})
        E.vacio("S8", "I K", range(89 + 37 * a + len(ac), 91 + 37 * a + len(ac)))


def presupuesto(c, a):
    """Montos de la alternativa: [(clave, nombre, cantidad, unitario, parcial, fila)] de infraestructura, MRR, intangibles y MRR intangibles, y los totales."""
    d, x, inf, itg = 90 * a, c.COSTOS[a], [], []
    for k, n, act in acciones(c, a):
        q, dim, _ = c.METAS[a][k]
        t = itg if n == "Implementación" else inf
        t.append((k, f"{n} – {act}", dim or q, x["unit"][k], (dim or q) * x["unit"][k], (54 if t is itg else 21) + d + len(t)))
    m1 = [(f"m{i}", f"{n} – {v}", dim, u, dim * u, 31 + d + i, (n, v, q, dim, u)) for i, (n, v, q, dim, u) in enumerate(x.get("mrr", []))]
    m2 = [(f"n{i}", f"Implementación – {v}", q, u, q * u, 76 + d + i, ("Implementación", v, q, None, u)) for i, (v, q, u) in enumerate(x.get("mrr_int", []))]
    r = {"inf": inf, "m1": m1, "int": itg, "m2": m2}
    cd, ci = sum(v[4] for v in inf + m1), sum(v[4] for v in itg + m2)
    for n, base in (("ind_inf", cd), ("ind_int", ci)):
        g, u = round(base * x["gg"], 2), round(base * x["util"], 2)
        r[n] = (g, u, round((base + g + u) * x["igv"], 2))
    r["total_inf"], r["total_int"], r["total_otros"] = cd + sum(r["ind_inf"]), ci + sum(r["ind_int"]), sum(x["otros"])
    r["total"] = r["total_inf"] + r["total_int"] + r["total_otros"]
    return r


def s_presupuesto(c, D, E):
    for a in range(len(c.ALTERNATIVAS)):
        r, d, x = presupuesto(c, a), 90 * a, c.COSTOS[a]
        D.h(f"Presupuesto alternativa {a + 1}")
        for t, f, i, n, tot in (("Infraestructura y equipos", r["inf"] + r["m1"], "ind_inf", 41, r["total_inf"]), ("Intangibles (capacitación)", r["int"] + r["m2"], "ind_int", 86, r["total_int"])):
            D.t(t, ["Partida", "Metrado", "Costo unitario (S/)", "Parcial (S/)"], [[("[Reducción del riesgo] " if v[0][0] in "mn" else "") + v[1], *v[2:5]] for v in f]
                + [[f"Gastos generales ({pct(x['gg'])})", "", "", r[i][0]], [f"Utilidad ({pct(x['util'])})", "", "", r[i][1]], [f"IGV ({pct(x['igv'])})", "", "", r[i][2]], [f"TOTAL {t.split(' (')[0].upper()}", "", "", tot]])
            E.pon("S11", {f"M{n + d + k}": v for k, v in enumerate(r[i])})
        D.t("Otros costos de inversión", ["Concepto", "Monto (S/)"], [list(v) for v in zip(("Gestión del proyecto", "Expediente técnico", "Supervisión", "Liquidación"), x["otros"])] + [["Subtotal otros costos", r["total_otros"]], [f"COSTO TOTAL DE INVERSIÓN ALTERNATIVA {a + 1}", r["total"]]])
        E.pon("S11", {f"M{96 + d + k}": v for k, v in enumerate(x["otros"])})
        E.pon("S11", {f"M{v[5]}": v[3] for v in r["inf"] + r["int"]})
        for v in r["m1"] + r["m2"]:
            n, act, q, dim, u = v[6]
            E.pon("S11", {f"B{v[5]}": n, f"E{v[5]}": act, f"M{v[5]}": u, **({f"L{v[5]}": dim} if dim else {f"J{v[5]}": q})})  # el presupuesto trae un solo metrado
        if a == 0:
            E.controles.update({"inversion-infraestructura": round(r["total_inf"], 2), "inversion-intangibles": round(r["total_int"], 2), "inversion-otros": r["total_otros"], "inversion-total": round(r["total"], 2)})
        else:
            E.controles["inversion-total-alt2"] = round(r["total"], 2)


def reparte(total, p):
    v = [round(total * x, 2) for x in p]
    k = max(i for i, x in enumerate(p) if x)
    v[k] = round(total - sum(v[:k]) - sum(v[k + 1:]), 2)
    return v


def s_cronograma(c, D, E):
    for a, (ini, tipo, n, fis, otros) in enumerate(c.CRONOGRAMA):
        r, d = presupuesto(c, a), 74 * a
        D.h(f"Cronograma alternativa {a + 1}")
        D.p(f"Inicio de la ejecución: {ini.strftime('%d/%m/%Y')}. Cronograma en {n} periodos por {tipo.lower()}.")
        x = c.COSTOS[a]
        con = (1 + x["gg"] + x["util"]) * (1 + x["igv"])  # cada acción con su parte de gastos generales, utilidad e IGV
        cab, montos, avances = [f"{tipo} {k + 1}" for k in range(n)], [], []
        E.pon("S11", {f"F{515 + d}": ini, f"F{516 + d}": tipo, f"F{517 + d}": n})
        for g, i, base, fin, av in (("inf", "ind_inf", 524, 21, 818), ("m1", "ind_inf", 534, 31, 828), ("int", "ind_int", 541, 54, 835), ("m2", "ind_int", 563, 76, 857)):
            for v in r[g]:
                k = v[5] - fin - 90 * a
                bruto = round(v[4] * con, 2)
                nombre = ("[Reducción del riesgo] " if g in ("m1", "m2") else "") + v[1]
                montos.append([nombre, *reparte(bruto, fis[v[0]]), bruto])
                avances.append([nombre, *(pct(x) if x else "" for x in fis[v[0]])])
                E.pon("S11", {**{f"{q}{base + d + k}": m for q, m in zip("IJKLMNOP", montos[-1][1:-1]) if m}, **{f"{q}{av + 54 * a + k}": x for q, x in zip("JKLMNOPQ", fis[v[0]]) if x}})
        D.t("Cronograma de inversión de las acciones, con gastos generales, utilidad e IGV (S/)", ["Acción", *cab, "Total"], montos)
        o = [[nom, *reparte(t, p), t] for nom, t, p in zip(("Gestión del proyecto", "Expediente técnico", "Supervisión", "Liquidación"), c.COSTOS[a]["otros"], otros)]
        D.t("Cronograma de otros costos (S/)", ["Concepto", *cab, "Total"], o)
        for k, x in enumerate(o):
            E.pon("S11", {f"{q}{573 + d + k}": m for q, m in zip("DEFGHIJK", x[1:-1]) if m})
        E.controles["cronograma-total" + ("-alt2" if a else "")] = round(r["total"], 2)
        D.p(f"Total del cronograma: S/ {rural.num(round(r['total'], 2))}.")
        D.t("Cronograma de avance físico", ["Acción", *cab], avances)
        if c.APORTE and a == 0:
            D.p(f"Los beneficiarios aportan S/ {rural.num(c.APORTE)} de la inversión de la alternativa 1; el resto se financia con fondos públicos.")
            E.pon("S11", {"F584": c.APORTE})


def anual(v):
    return v if isinstance(v, (list, tuple)) else [v] * 10


def s_oym(c, D, E):
    D.h("Operación y mantenimiento")
    D.p(f"Inicio de operaciones previsto: {c.INICIO_OPERA}.")
    nom = ["Mantenimiento – personal", "Mantenimiento – bienes", "Mantenimiento – servicios", "Mantenimiento – otros", "Operación"]
    for a, (sin, con) in enumerate(c.OYM):
        E.pon("S11", {f"G{410 + 26 * a}": cont(str(c.INICIO_OPERA.split()[-1]))})
        for t, x, r0 in (("sin proyecto", sin, 417), ("con proyecto", con, 424)):
            D.t(f"Costos anuales a precios de mercado {t}, alternativa {a + 1} (S/)", ["Rubro", *(f"Año {k + 1}" for k in range(10))], [[n, *anual(v)] for n, v in zip(nom, x) if v is not None])
            for i, v in enumerate(x):
                if v is not None:
                    E.pon("S11", {f"{q}{r0 + 26 * a + (5 if i == 4 else i)}": m for q, m in zip("FGHIJKLMNO", anual(v))})


COMP = ("Insumo no transable", "Insumo transable", "Mano de obra calificada", "Mano de obra semicalificada", "Mano de obra no calificada", "Combustibles")


def s_social(c, D, E):
    r = presupuesto(c, 0)
    D.h("Evaluación social: composición de los costos")
    D.p(f"El proyecto se ubica en la {c.REGION}. Factores de corrección a precios sociales: mano de obra calificada {c.FACTORES[0]}, semicalificada {c.FACTORES[1]}, no calificada {c.FACTORES[2]}; combustible ({c.FACTORES[4]}) {c.FACTORES[3]}.")
    f = r["inf"] + r["m1"] + r["int"] + r["m2"]
    D.t("Composición del costo de cada acción de la alternativa 1", ["Acción", *COMP], [[v[1], *(pct(x) if x else "" for x in c.COMPOSICION[v[0]])] for v in f])
    lista = [str(x) for x in c.FACTORES[:4]]

    def pon(r0, comp, personal=False):
        filas = [None, None, r0, r0 + 1, r0 + 2, None] if personal else [r0 + i for i in range(6)]
        for i, x in enumerate(comp):
            if x:
                E.pon("S12", {f"C{filas[i]}": x, **({f"E{filas[i]}": float(lista[i - 2])} if i > 1 else {})})
    for k, v in enumerate(f):
        pon(38 + 7 * k, c.COMPOSICION[v[0]])
    D.t("Composición de los costos incrementales de operación y mantenimiento", ["Rubro", *COMP], [[n, *(pct(x) if x else "" for x in v)] for n, v in c.COMP_OYM.items()])
    for (_, v), r0 in zip(c.COMP_OYM.items(), (265, 269, 276, 283, 291)):
        pon(r0, v, r0 == 265)


def s_sostenibilidad(c, D, E):
    D.h("Sostenibilidad")
    D.p(f"Con el proyecto se cobrará a los usuarios una tarifa de S/ {c.SOST['tarifa']} por m3. {c.SOST['flujo']}")
    E.pon("S10", {"E20": c.SOST["tarifa"], "B33": inicio(c.SOST["flujo"])})
    nom = ("Órgano técnico responsable de la operación y mantenimiento", "Disponibilidad oportuna de recursos para la operación y mantenimiento", "Arreglos institucionales para la fase de funcionamiento", "Capacidad de gestión del operador")
    D.t("Medidas de sostenibilidad", ["Aspecto", "Descripción", "Fuente"], [[n, *x] for n, x in zip(nom, c.SOST["medidas"])])
    for k, (a, b) in enumerate(c.SOST["medidas"]):
        E.pon("S10", {f"G{39 + k}": inicio(a), f"K{39 + k}": inicio(b, 1)})
    D.t("Riesgos para la sostenibilidad", ["Tipo", "Descripción", "Probabilidad", "Impacto", "Mitigación"], [list(x) for x in c.SOST["riesgos"]])
    E.tabla("S10", 50, 58, "B E H J L", [(a, inicio(b), p, i, inicio(m)) for a, b, p, i, m in c.SOST["riesgos"]])


PLAN = {21: "Expediente técnico · Proceso de selección", 22: "Expediente técnico · Convocatoria", 23: "Expediente técnico · Integración de bases", 24: "Expediente técnico · Buena pro", 25: "Expediente técnico · Suscripción del contrato", 26: "Expediente técnico · Elaboración",
        28: "Supervisión · Proceso de selección", 29: "Supervisión · Convocatoria", 30: "Supervisión · Integración de bases", 31: "Supervisión · Buena pro", 32: "Supervisión · Suscripción del contrato", 33: "Supervisión · Supervisión de la obra",
        35: "Ejecución · Proceso de selección", 36: "Ejecución · Convocatoria", 37: "Ejecución · Integración de bases", 38: "Ejecución · Buena pro", 39: "Ejecución · Suscripción del contrato", 40: "Ejecución · Ejecución contractual de la infraestructura",
        41: "Ejecución · Intangibles (capacitación)", 42: "Ejecución · Informe de desempeño", 43: "Ejecución · Recepción", 44: "Ejecución · Liquidación física y financiera", 45: "Ejecución · Transferencia"}
PREVIAS = ["Saneamiento técnico legal", "Factibilidad de servicios de agua, desagüe y electricidad", "Certificado de parámetros urbanísticos", "Cumplimiento de permisos y autorizaciones", "Otros"]


def s_gestion(c, D, E):
    D.h("Plan de implementación")
    a, m = c.DURACION
    D.p("La fase de ejecución de la alternativa 1 dura " + (f"{m} meses." if not a else f"{a} año{'s' if a > 1 else ''} y {m} meses." if m else f"{a} años." if a > 1 else "un año."))
    E.pon("S9", {"D15": a or ["-", 0], "E15": m or None})
    D.t("Actividades", ["Actividad", "Inicio", "Fin", "Responsable"], [[PLAN[r], *x] for r, x in c.PLAN_EJEC.items()])
    for r, x in c.PLAN_EJEC.items():
        E.pon("S9", {f"F{r}": x[0], f"G{r}": x[1], f"H{r}": inicio(x[2], 2)})
    D.t("Condiciones previas relevantes", ["Fase", "Condición", "Estado situacional"], [[{"F": "Formulación y evaluación", "E": "Ejecución"}[f], PREVIAS[k], t] for (f, k), t in c.PREVIAS.items()])
    for (f, k), t in c.PREVIAS.items():
        r = {"F": 64, "E": 70}[f] + k
        E.pon("S9", {f"H{r}": inicio(t), f"XFC{r}": True})


def s_acta(c, D, E):
    for t in c.ACTA:
        D.p(t)
    E.pon("S9", {f"XFD{52 + c.MODALIDAD}": True, f"XFD{85 + c.FINANCIA}": True, "B78": inicio(c.OPERADOR, 3)})
    E.vacio("S9", "XFD", [52 + k for k in range(5) if k != c.MODALIDAD] + [85 + k for k in range(5) if k != c.FINANCIA])


def s_balance(c, D, E):
    b = c.BALANCE
    D.h("Fuente de agua y oferta hídrica")
    dep, pro, dis, loc = b["lugar"]
    D.p(f"La fuente de agua es {b['fuente']}, en la unidad hidrográfica {b['cuenca']}. El punto de captación está en {loc}, distrito de {dis}, provincia de {pro}, departamento de {dep}; coordenadas UTM WGS 84: {b['utm'][0]} m Este y {b['utm'][1]} m Norte.")
    E.pon("BAL", {"C4": inicio(b["fuente"], 2), "D6": cont(b["cuenca"].split()[-1]), "B12": dep, "H12": pro, "B13": dis, "H13": loc, "J15": b["utm"][0], "F15": b["utm"][1]})
    D.t("Caudales mensuales al 75 % de persistencia", ["Mes", "Caudal (l/s)" if c.EN_LITROS else "Caudal (m3/s)"], [[m, round(q * 1000, 1) if c.EN_LITROS else q] for m, q in zip(MESES, b["caudal"])])
    E.pon("BAL", {f"B{20 + k}": q for k, q in enumerate(b["caudal"])})


COL_ETO = {"Tanque Evaporimetro": ["Evaporación (mm/día)", "Coeficiente del tanque"], "Hargreaves": ["Temperatura media (°C)", "Humedad relativa (%)"],
           "Penman-Monteith": ["T mínima (°C)", "T máxima (°C)", "Humedad relativa (%)", "Viento (km/día)", "Horas de sol"], "ETo del estudio (mm/día)": ["ETo (mm/día)"]}
NOM_ETO = {"Tanque Evaporimetro": "del tanque evaporímetro clase A", "Hargreaves": "de Hargreaves", "Penman-Monteith": "FAO Penman-Monteith", "ETo del estudio (mm/día)": ""}


def s_clima_riego(c, D, E):
    b = c.BALANCE
    D.h("Evapotranspiración y precipitación")
    est, alt, lat, lon = b["estacion"]
    D.p(f"Estación climatológica {est}: altitud {alt} msnm, latitud {lat} S, longitud {lon} O (grados decimales). "
        + (f"La evapotranspiración potencial se calculó con el método {NOM_ETO[b['metodo']]}." if NOM_ETO[b["metodo"]] else "La ETo mensual se tomó ya calculada del estudio hidrológico.") + (f" Coeficiente del tanque para todo el año: {b['tanque']}." if b.get("tanque") else ""))
    cab = COL_ETO[b["metodo"]][:len(b["eto"])]
    D.t("Datos mensuales para la evapotranspiración", ["Mes", *cab], [[m, *(x[k] for x in b["eto"])] for k, m in enumerate(MESES)])
    E.pon("BAL", {"C50": est, "B52": alt, "F52": lat, "K52": [lon, -lon], "D54": b["metodo"], "C56": b.get("tanque")})
    for col, x in zip("DEFGH", b["eto"]):
        E.pon("BAL", {f"{col}{59 + k}": v for k, v in enumerate(x)})
    met, est2, par, frase = b["pe"]
    D.p(f"La precipitación es de la estación {est2}. {frase}")
    D.t("Precipitación mensual", ["Mes", "Precipitación (mm)"], [list(x) for x in zip(MESES, b["lluvia"])])
    E.pon("BAL", {"C75": est2, "D77": met, **{f"D{80 + k}": v for k, v in enumerate(b["lluvia"])}, **par})


def s_cedula(c, D, E):
    b = c.BALANCE
    D.h("Cédula de cultivos y eficiencias")
    for t, x, col in (("sin proyecto", b["sp"], "A D E"), ("con proyecto", b["cp"], "G J K")):
        D.t(f"Cédula de cultivos {t}", ["Cultivo", "Mes de siembra", "Área (ha)"], [list(v[:3]) for v in x])
        E.tabla("BAL", 101, 111, col, [v[:3] for v in x])
    nom = ("Eficiencia de conducción", "Eficiencia de distribución", "Eficiencia de aplicación", "Horas de riego por día", "Frecuencia de riego (días)")
    D.t("Eficiencias y operación del riego", ["Parámetro", "Sin proyecto", "Con proyecto"], [[n, *((pct(v) for v in x) if k < 3 else x)] for k, (n, x) in enumerate(zip(nom, b["eficiencia"]))])
    for k, (s, p) in enumerate(b["eficiencia"]):
        E.pon("BAL", {f"C{149 + 2 * k}": s, f"I{149 + 2 * k}": p})
    if b.get("kc"):
        D.t("Coeficientes de cultivo (Kc) y duración de las etapas", ["Cultivo", "Kc inicial", "Kc medio", "Kc final", "Días inicial", "Días desarrollo", "Días media", "Días maduración"], [list(x) for x in b["kc"]])
        E.tabla("BAL", 200, 214, "A D E F G H I J", b["kc"])
    for t, k, r0 in (("sin proyecto", "kcm_sp", 220), ("con proyecto", "kcm_cp", 235)):
        if b.get(k):
            ced = [x[0] for x in b[k[-2:]]]
            D.t(f"Kc mensual del estudio, {t}", ["Cultivo", *(m[:3] for m in MESES)], [[n, *("" if v is None else v for v in x)] for n, x in b[k].items()])
            for n, x in b[k].items():
                E.pon("BAL", {f"{q}{r0 + ced.index(n)}": v for q, v in zip("BCDEFGHIJKLM", x) if v})


def s_economia(c, D, E):
    b = c.BALANCE
    D.h("Valor neto de la producción")
    sp = {x[0]: x[5] for x in b["sp"]}
    D.t("Costos, rendimientos y precios sin proyecto", ["Cultivo", "Costo de producción (S/ por ha)", "Rendimiento (kg por ha)", "Precio en chacra (S/ por kg)"], [[x[0], *x[3:6]] for x in b["sp"]])
    D.t("Costos y rendimientos con proyecto", ["Cultivo", "Costo de producción (S/ por ha)", "Rendimiento (kg por ha)", "Precio en chacra (S/ por kg)"], [[x[0], *x[3:5], x[5] if x[0] not in sp else "igual"] for x in b["cp"]])
    for k, x in enumerate(b["sp"]):
        E.pon("VNP", {f"C{18 + k}": x[3], f"C{30 + k}": x[4], f"C{42 + k}": x[5]})
    for k, x in enumerate(b["cp"]):
        E.pon("VNP", {f"C{127 + k}": x[3], f"C{139 + k}": x[4], **({f"N{151 + k}": x[5]} if x[0] not in sp else {})})


def s_fuentes(c, D, E):
    D.h("Información secundaria revisada")
    D.t("", ["Fuente", "Qué concluye"], [[x[0], x[1]] for x in c.FUENTES])
    for _, t, celda, extra in c.FUENTES:
        E.pon("FUE", {celda: inicio(t), **extra})


def s_marco(c, D, E):
    D.h("Marco lógico y conclusiones")
    ac = acciones(c, 0)
    D.t("Indicadores de las acciones", ["Acción", "Indicador"], [[f"{n} – {x}", c.INDICADORES[k]] for k, n, x in ac if k in c.INDICADORES])
    for i, (k, _, _) in enumerate(ac):
        if i and k in c.INDICADORES:
            E.pon("S13", {f"E{24 + i if i < 11 else 25 + i}": inicio(c.INDICADORES[k])})
    D.p("CONCLUSIONES")
    for t, r in zip(c.CONCLUSIONES, (12, 13, 14, 15)):
        D.p(t)
        E.pon("S14", {f"B{r}": "*"})
    D.p("RECOMENDACIONES")
    for t, r in zip(c.RECOMENDACIONES, (19, 20, 21, 22, 23)):
        D.p(t)
        E.pon("S14", {f"B{r}": "*"})


# ================================================================== armar un caso
def agente(nombre):
    """La opción de la lista de 4.03 que corresponde al agente (la lista oficial no admite otro texto)."""
    k = nombre.lower()
    for claves, opciones in ((("comisión", "comité", "junta"), "Organización de Usuarios de Agua para Riego"), (("comunidad",), "Comunidades  Nativas y Campesinas"),
                             (("administración local",), "Administración Local del Agua - ALA"), (("propietarios",), ["Población Afectada", "Sociedad Civil"]),
                             (("empresa",), "Sociedad Civil"), (("distrital",), "Municipalidad Distrital"), (("provincial",), "Municipaliad Provincial"),
                             (("gobierno regional",), "Gobierno Regional")):
        if any(x in k for x in claves):
            return opciones
    raise ValueError(nombre)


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
    E.final.update(getattr(c, "FINAL", {}))
    if "van-social" in getattr(c, "CONTROLES", {}):  # el VAN, si algún documento lo trae
        E.controles.update(c.CONTROLES)
    sal = E.salida(c)
    (carpeta / "esperado.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: fte-riego. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-riego/{carpeta.name}\n", encoding="utf-8")
    return E


def costo_social(c):
    """Inversión de la alternativa 1 a precios sociales, calculada aparte de la ficha."""
    r, x, f = presupuesto(c, 0), c.COSTOS[0], (1 / 1.18, 1.08, *c.FACTORES[:4])
    con = (1 + x["gg"] + x["util"]) * (1 + x["igv"])
    return sum(v[4] * con * sum(p * q for p, q in zip(c.COMPOSICION[v[0]], f)) for g in ("inf", "m1", "int", "m2") for v in r[g]) + r["total_otros"] / 1.18


def beneficio_anual(c):
    precio = {x[0]: x[5] for x in c.BALANCE["cp"]} | {x[0]: x[5] for x in c.BALANCE["sp"]}
    vnp = lambda t: sum(x[2] * (x[4] * precio[x[0]] - x[3]) for x in t)  # noqa: E731
    return vnp(c.BALANCE["cp"]) - vnp(c.BALANCE["sp"])
