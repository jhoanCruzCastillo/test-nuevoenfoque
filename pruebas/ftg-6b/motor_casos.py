"""Motor de los casos de prueba del Formato N° 06-B (ficha técnica general de baja y mediana complejidad; plantilla conocimiento/plantillas/ftg-6b).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Las secciones que son iguales a las
del Formato N° 06-A se toman de su motor (pruebas/ftg-6a/motor_casos.py), con las filas de esta ficha.

Uso:  python pruebas/ftg-6b/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
_R = Path(__file__).resolve().parents[2]


def _modulo(nombre, ruta):
    e = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(e)
    e.loader.exec_module(m)
    return m


M = _modulo("motor_6a", _R / "pruebas/ftg-6a/motor_casos.py")
B = _modulo("preparar_6b", _R / "conocimiento/plantillas/ftg-6b/preparar_base.py")
AVISO = M.AVISO = M.rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DEL FORMATO N° 06-B (no es un documento oficial)"
F, cont, inicio, pct, num = datetime.date, M.cont, M.inicio, M.pct, M.rural.num
HOJAS = {"(principal)": B.P, **{h["codigo"]: h["hoja"] for h in json.loads((_R / "conocimiento/plantillas/ftg-6b/anexos.json").read_text(encoding="utf-8"))["hojas"]}}
UBIGEO, ANIOS, MESES, TSD = M.UBIGEO, M.ANIOS, M.MESES, M.TSD
M.OTROS = OTROS = [*M.OTROS[:4], "Estudio de línea de base"]
# El motor del 06-A pide las filas con los nombres de su ficha.
M.B = SimpleNamespace(**{k: getattr(B, k) for k in "F P AREA A201 A202 CAUSA EFECTO OBJ MEDIO FIN ALTERNATIVA ANIO_B SUB OTROS TOTAL INI_E TIPO_P NUM_P PER_4 PER_O PER_5 OTROS4 TOTAL4 AP_SI AP_NO AMB_E AMB_F PASOS CIERRE".split()},
                      C801=B.C901, C804=B.C904, C805=B.C905, A1102=B.A1202, A1103=B.A1205, A1002=B.A1105, A111=B.PASO_ACCION[0], A601=B.A701)
s_localidades, s_objetivos, s_servicio, s_costos, s_financiero, s_fisico, s_aporte, s_riesgos, s_plan, s_ambiente, s_conclusion = (
    getattr(M, n) for n in "s_localidades s_objetivos s_servicio s_costos s_financiero s_fisico s_aporte s_riesgos s_plan s_ambiente s_conclusion".split())
inversion, costo, acciones, mes = M.inversion, M.costo, M.acciones, M.mes
diez = lambda v: v if isinstance(v, list) else [v] * 10  # noqa: E731
corto = lambda t, n=4: inicio(t, n)  # noqa: E731


class Esperado(M.rural.Esperado):
    def salida(self, caso):
        # «la Subgerencia de…» y «Es el servicio…» se pueden escribir sin su comienzo.
        sin = lambda v: cont(M.re.sub(r"^(?:(?:Es|Son) )?(?:el|la|los|las) ", "", v["~"], flags=M.re.I)) if isinstance(v, dict) and "~" in v else v  # noqa: E731
        s = super().salida(caso)
        s["celdas"] = {k: sin(v) for k, v in s["celdas"].items()}
        return {**s, "plantilla": "ftg-6b", "hojas": HOJAS}


# ================================================================== 1 y 2
def s_general(c, D, E):
    D.h("Datos de la Unidad Formuladora")
    D.t("", ["Dato", "Detalle"], [["Nivel de gobierno", c.UF[0]], ["Entidad", c.UF[1]], ["Unidad Formuladora", c.UF[2]], ["Responsable de la Unidad Formuladora", c.UF[3]]])
    E.pon("", {"R8": c.UF[0], "R10": inicio(c.UF[1], 5), "R12": inicio(c.UF[2], 5), "R14": inicio(c.UF[3], 5)})
    D.h("Clasificación funcional")
    D.t("", ["Clasificador", "Código y nombre"], [[n, x] for n, x in zip(("Función", "División funcional", "Grupo funcional", "Sector responsable", "Tipología del proyecto"), c.FUNCION)])
    for r, x in zip((20, 22, 24, 26, 28), c.FUNCION):
        E.pon("", {f"G{r}": cont(" ".join(x.split()[1:]) if x[0].isdigit() else x)})


def s_nombre(c, D, E):
    D.h("Nombre del proyecto")
    D.p(" ".join(c.NOMBRE) + ".")
    E.pon("", {"B35": c.NOMBRE[0], "J35": inicio(M.re.sub(r"^(?:del|de la|de los|de) ", "", c.NOMBRE[1]), 5), "Q35": cont(c.LUGAR)})


def s_brecha_ind(c, D, E):
    D.h("Contribución al cierre de brechas")
    D.p(f"Servicio público con brecha identificada y priorizada en el PMI: {c.SERVICIO}.")
    D.t("Indicadores de brecha", ["Indicador", "Unidad de medida", "Espacio geográfico", "Año", "Valor"], [list(x) for x in c.INDICADORES])
    D.p(f"El proyecto contribuye al cierre de la brecha con una capacidad de producción de {num(c.CONTRIBUCION[0])} {c.CONTRIBUCION[1]}.")
    E.pon("", {"M42": inicio(c.SERVICIO, 4), f"M{B.A104C}": c.CONTRIBUCION[0]})
    E.tabla("", B.A104, B.A104 + 2, "B M Q U Y", [(inicio(a, 5), b, inicio(e, 2), y, v) for a, b, e, y, v in c.INDICADORES])


def s_croquis(c, D, E):
    D.h("Croquis de ubicación")
    D.p(f"Leyenda: {c.CROQUIS[0]}")
    D.p(f"Fuente del croquis: {c.CROQUIS[1]}.")
    E.pon("AREA", {f"T{B.LEY2}": cont(c.CROQUIS[0].split(";")[0].split(", ")[-1]), f"G{B.FUE2}": inicio(c.CROQUIS[1], 4)})


def s_zona(c, D, E):
    D.h("Características físicas y económicas de la zona")
    D.t("Tipo de suelo", ["Tipo de suelo", "Área", "Descripción", "Fuente"], [list(x) for x in c.SUELO])
    E.tabla("AREA", B.SUELO, B.SUELO + 3, "B E H K", [(inicio(a, 3), cont(b), inicio(d, 4), inicio(f, 3)) for a, b, d, f in c.SUELO])
    D.t("Clima", ["Altitud", "Temperatura", "Humedad", "Precipitación"], [list(c.CLIMA)])
    E.pon("AREA", {f"{q}{B.CLIMA}": cont(x) for q, x in zip("BEIL", c.CLIMA)})
    D.h("Accesibilidad y dinámica económica")
    D.p(c.ACCESO)
    E.pon("AREA", {f"B{B.ACCESO}": inicio(c.ACCESO, 6)})
    D.t("Servicios públicos de la zona", ["Servicio", "Descripción"], [list(x) for x in c.SERVICIOS_Z])
    E.tabla("AREA", B.SPUB, B.SPUB + 5, "B H", [(inicio(a, 2), inicio(b, 4)) for a, b in c.SERVICIOS_Z])
    D.t("Recursos e insumos disponibles para el proyecto", ["Recurso o insumo", "Descripción"], [list(x) for x in c.RECURSOS])
    E.tabla("AREA", B.SPUB, B.SPUB + 5, "P V", [(inicio(a, 2), inicio(b, 4)) for a, b in c.RECURSOS])


def s_peligros(c, D, E):
    """c.PELIGROS: {peligro: (antecedentes Sí/No, qué ocurrió, cambios futuros Sí/No, cuáles)}."""
    D.h("Peligros en el área de estudio")
    D.t("", ["Peligro", "¿Hay antecedentes?", "Características (intensidad, frecuencia, área de impacto)", "¿Se prevén cambios a futuro?", "Características de los cambios"], [[p, *x] for p, x in c.PELIGROS.items()])
    for k, p in enumerate(B.PELIGROS):
        r, x = B.PELI + k, c.PELIGROS.get(p)
        if x:
            E.pon("AREA", {f"G{r}": x[0], f"I{r}": corto(x[1]), f"Q{r}": x[2], f"S{r}": corto(x[3])})
    assert not set(c.PELIGROS) - set(B.PELIGROS), set(c.PELIGROS) - set(B.PELIGROS)
    E.vacio("AREA", "I S", [B.PELI + k for k, p in enumerate(B.PELIGROS) if p not in c.PELIGROS][:4])


# ================================================================== 3: unidad productora
def s_up(c, D, E):
    D.h("Unidad productora")
    D.p(f"Nombre de la unidad productora: {c.UP}.")
    E.pon("UP", {f"F{B.A301}": inicio(c.UP, 4)})
    if c.UP_CODIGO:
        D.p(f"Código de la unidad productora: {c.UP_CODIGO}.")
        E.pon("UP", {f"J{B.A302}": c.UP_CODIGO})
    else:
        E.vacias.append(f"UP!J{B.A302}")
    D.t("Localización", ["Departamento", "Provincia", "Distrito", "Localidad", "Coordenadas (latitud, longitud)"], [list(x) for x in c.UBICACION])
    E.tabla("UP", B.A303, B.A303 + 5, "C F I L O", [(*x[:4], cont(x[4].split(",")[0])) for x in c.UBICACION])


def s_sin_up(c, D, E):
    D.h("Unidad productora")
    D.p(c.SIN_UP)
    E.vacias += [f"UP!{x}" for x in (f"F{B.A301}", f"J{B.A302}", f"C{B.A303}", f"C{B.A304}", f"E{B.C305[0]}", f"I{B.PLAN_O + 1}", f"J{B.PLAN_O + 1}", f"B{B.A306}", f"B{B.A307}", f"G{B.A308}", f"H{B.A308}", f"J{B.A309}")]


def s_procesos(c, D, E):
    D.h("Procesos con que se presta el servicio")
    D.t("", ["Proceso", "En qué consiste", "Situación actual"], [list(x) for x in c.PROCESOS])
    E.tabla("UP", B.A304, B.A304 + 3, "C G K", [(inicio(a, 3), corto(b), corto(s)) for a, b, s in c.PROCESOS])


def s_activos(c, D, E):
    """c.ACTIVOS: [(proceso 0…, tipo de factor 0…3, activo, norma, cumple, estado, acciones correctivas)]."""
    D.h("Situación de los activos")
    tipo = ["Infraestructura", "Equipamiento", "Vehículos", "Otro"]
    D.t("Activos estratégicos esenciales", ["Proceso", "Tipo de factor", "Activo", "Norma técnica", "¿Cumple la norma?", "Estado situacional", "Acciones correctivas"],
        [[c.PROCESOS[p][0], tipo[f], a, n, "Sí" if ok else "No", e, x] for p, f, a, n, ok, e, x in c.ACTIVOS])
    lleva = {}
    for p, f, a, n, ok, e, x in c.ACTIVOS:
        j = lleva[p, f] = lleva.get((p, f), -1) + 1
        r = B.C305[p] + B.FACTORES_UP[f][1] + j
        E.pon("UP", {f"E{r}": inicio(a, 3), f"G{r}": corto(n, 3), f"J{r}": corto(e), f"O{r}": corto(x), **({f"I{r}": "X"} if ok else {})})
        if not ok:
            E.vacias.append(f"UP!I{r}")
    for (p, f), j in lleva.items():
        if j + 1 < B.FACTORES_UP[f][2]:
            E.vacias.append(f"UP!E{B.C305[p] + B.FACTORES_UP[f][1] + j + 1}")


def s_mantenimiento(c, D, E):
    D.h("Mantenimiento de la unidad productora")
    r = B.PLAN_O + 1
    if c.PLAN_OPERATIVO:
        D.p(f"La unidad productora sí tiene un plan operativo aprobado que incluye el mantenimiento: {c.PLAN_OPERATIVO}.")
        E.pon("UP", {f"I{r}": "X", f"B{B.DOC_O}": inicio(c.PLAN_OPERATIVO, 4)})
        E.vacias.append(f"UP!J{r}")
    else:
        D.p("La unidad productora no tiene un plan operativo aprobado.")
        E.pon("UP", {f"J{r}": "X"})
        E.vacias += [f"UP!I{r}", f"UP!B{B.DOC_O}"]
    tipo = ["Rutinario", "Periódico", "Correctivo"]
    D.t("Mantenimiento realizado", ["Activo", "Tipo", "Última fecha", "Acciones realizadas", "Costo (S/)", "¿Hay fondos este año?", "¿Dispone de materiales y personal?", "Restricciones", "Área responsable"],
        [[a, tipo[t], f, x, s, h, d, q, o] for a, t, f, x, s, h, d, q, o in c.MANTENIDO])
    for k, (a, t, f, x, s, h, d, q, o) in enumerate(c.MANTENIDO):
        r = B.A306 + k
        E.pon("UP", {f"B{r}": inicio(a, 3), f"{'DEF'[t]}{r}": "X", f"G{r}": cont(f), f"I{r}": corto(x), f"K{r}": s, f"M{r}": cont(h), f"O{r}": cont(d), f"Q{r}": corto(q), f"T{r}": corto(o, 3)})
        E.vacio("UP", " ".join(z for i, z in enumerate("DEF") if i != t), [r])
    E.vacio("UP", "B K", range(B.A306 + len(c.MANTENIDO), min(B.A306 + len(c.MANTENIDO) + 2, B.A306 + B.MANTENIDOS)))


def s_historica(c, D, E):
    D.h("Producción histórica")
    a0 = c.HISTORICA_ANIO
    D.t("", ["Servicio", "Unidad de medida", *[str(a0 + k) for k in range(5)]], [[s, u, *v] for s, u, v in c.HISTORICA])
    E.tabla("UP", B.A307, B.A307 + B.SERVICIOS - 1, "B D F G H I J", [(inicio(s, 4), u, *v) for s, u, v in c.HISTORICA])


def s_exposicion(c, D, E):
    """c.EXPOSICION: {peligro: 0 bajo, 1 medio, 2 alto}; c.VULNERABILIDAD: seis grados (0 bajo … 3 muy alto)."""
    D.h("Exposición y vulnerabilidad de la unidad productora")
    g = ["Bajo", "Medio", "Alto", "Muy alto"]
    D.t("Grado de exposición a cada peligro", ["Peligro", "Grado de exposición"], [[p, g[x]] for p, x in c.EXPOSICION.items()])
    for k, p in enumerate(B.PELIGROS):
        x = c.EXPOSICION.get(p)
        if x is None:
            continue
        E.pon("UP", {f"{'GHI'[x]}{B.A308 + k}": "X"})
        E.vacio("UP", " ".join(z for i, z in enumerate("GHI") if i != x), [B.A308 + k])
    v = ["Tipo de construcción", "Aplicación de normas de construcción", "Capacidad de los operadores para responder ante un evento natural", "Capacidad de respuesta de la organización", "Capacidad financiera de la entidad", "Existencia de recursos financieros para la respuesta"]
    D.t("Grado de vulnerabilidad", ["Factor", "Variable", "Grado"], [["Fragilidad" if k < 2 else "Resiliencia", n, g[x]] for k, (n, x) in enumerate(zip(v, c.VULNERABILIDAD))])
    for k, x in enumerate(c.VULNERABILIDAD):
        E.pon("UP", {f"{'JKLM'[x]}{B.A309 + k}": "X"})
        E.vacio("UP", " ".join(z for i, z in enumerate("JKLM") if i != x), [B.A309 + k])
    if c.EXPUESTOS:
        D.p(f"Mapa de peligros. Leyenda: {c.MAPA[0]}. Fuente: {c.MAPA[1]}.")
        D.t("Activos expuestos", ["Activo expuesto", "Coordenadas"], [list(x) for x in c.EXPUESTOS])
        E.pon("UP", {f"N{B.LEY3}": cont(c.MAPA[0].split(";")[0].split(", ")[-1]), f"E{B.FUE3}": inicio(c.MAPA[1], 3)})
        E.tabla("UP", B.A310, B.A310 + 5, "N Q", [(inicio(a, 3), cont(b.split(",")[0])) for a, b in c.EXPUESTOS])


# ================================================================== 4, 5 y 6
def s_poblacion(c, D, E):
    """c.AFECTADA: (total, quiénes, unidad, fuente); c.CARACTERISTICAS: {fila 0…15: (nombre en el documento, valor, fuente)}."""
    D.h("Población afectada")
    t, q, u, f = c.AFECTADA
    D.p(f"La población afectada son {num(t)} {q}. Unidad de medida: {u}. Fuente: {f}.")
    E.pon("INVO", {f"B{B.A401}": t, f"E{B.A401}": corto(q, 1), f"H{B.A401}": cont(u), f"K{B.A401}": inicio(f, 3)})
    D.t("Características de la población afectada", ["Característica", "Valor", "Fuente"], [[n, f"{v} %" if "%" in n else v, z] for n, v, z in c.CARACTERISTICAS.values()])
    for k, (n, v, z) in c.CARACTERISTICAS.items():
        E.pon("INVO", {f"G{B.A402 + k}": cont(" ".join(v.split()[2:])) if isinstance(v, str) and M.re.match(r"[\d.]+ % \w", v) else v, f"I{B.A402 + k}": inicio(z, 3)})
    E.vacio("INVO", "G I", [B.A402 + k for k in range(16) if k not in c.CARACTERISTICAS][:3])


def s_involucrados(c, D, E):
    D.h("Matriz de involucrados")
    D.t("", ["Grupo o entidad", "Posición", "Problemas percibidos", "Intereses o expectativas", "Contribución al proyecto"], [list(x) for x in c.AGENTES])
    for k, (a, p, x, i, z) in enumerate(c.AGENTES):
        r = B.A403 + k
        E.pon("INVO", {**({f"B{r}": inicio(a, 3)} if k else {}), f"E{r}": p, f"H{r}": corto(x), f"K{r}": corto(i), f"N{r}": corto(z)})
    E.vacio("INVO", "B E", range(B.A403 + len(c.AGENTES), min(B.A403 + len(c.AGENTES) + 2, B.A403 + B.AGENTES)))


def s_problema(c, D, E):
    D.h("Problema central")
    d, i, di, u, v = c.PROBLEMA
    D.p(d)
    D.t("Indicador del problema", ["Indicador", "Descripción", "Unidad de medida", "Valor"], [[i, di, u, v]])
    r = B.A501
    E.pon("PROB", {f"B{r}": inicio(d, 5), f"F{r}": inicio(i, 5), f"J{r}": inicio(di, 4), f"M{r}": u, f"N{r}": v})


def s_causas(c, D, E):
    """c.CAUSAS: [(directa, sustento, [indirectas])]; c.EFECTOS: [(directo, sustento, [(indirecto, sustento)])]."""
    D.h("Causas del problema")
    fil = []
    for k, (d, sust, ind) in enumerate(c.CAUSAS):
        fil += [[f"CD {k + 1}: {d}" if not j else "", sust if not j else "", f"CI {k + 1}.{j + 1}: {x}"] for j, x in enumerate(ind)]
        r = B.CAUSA[k]
        E.pon("PROB", {f"B{r}": inicio(d, 5), f"F{r}": inicio(sust, 5), **{f"J{r + j}": inicio(x, 5) for j, x in enumerate(ind)}})
        E.vacio("PROB", "J", [r + j for j in range(len(ind), 3)])
    E.vacio("PROB", "B F J", B.CAUSA[len(c.CAUSAS):])
    D.t("", ["Causa directa", "Sustento (evidencias)", "Causas indirectas"], fil)
    D.h("Efectos del problema")
    fil = []
    for k, (d, sust, ind) in enumerate(c.EFECTOS):
        fil += [[f"ED {k + 1}: {d}" if not j else "", sust if not j else "", f"EI {k + 1}.{j + 1}: {x}", z] for j, (x, z) in enumerate(ind)]
        r = B.EFECTO[k]
        E.pon("PROB", {f"B{r}": inicio(d, 5), f"F{r}": inicio(sust, 5), **{f"J{r + j}": inicio(x, 5) for j, (x, _) in enumerate(ind)}, **{f"N{r + j}": inicio(z, 5) for j, (_, z) in enumerate(ind)}})
        E.vacio("PROB", "J N", [r + j for j in range(len(ind), 3)])
    E.vacio("PROB", "B F J N", B.EFECTO[len(c.EFECTOS):])
    D.t("", ["Efecto directo", "Sustento del efecto directo", "Efectos indirectos", "Sustento del efecto indirecto"], fil)


def s_alternativas(c, D, E):
    """c.ALTERNATIVAS: [(descripción, [excluyentes], [independientes], [complementarias])]."""
    D.h("Alternativas de solución")
    for k, (t, *cl) in enumerate(c.ALTERNATIVAS):
        D.p(f"Alternativa {k + 1}: {t}")
        n = max(map(len, cl))
        D.t(f"Acciones de la alternativa {k + 1}", ["Mutuamente excluyentes", "Independientes", "Complementarias"], [[x[j] if j < len(x) else "" for x in cl] for j in range(n)])
        r = B.ALTERNATIVA[k]
        E.pon("PROB", {f"B{r}": inicio(t, 5), **{f"{q}{r + j}": inicio(a, 4) for q, x in zip("FJN", cl) for j, a in enumerate(x)}})
        for q, x in zip("FJN", cl):
            E.vacio("PROB", q, [r + j for j in range(len(x), min(5, len(x) + 2))])
    E.vacio("PROB", "B F", B.ALTERNATIVA[len(c.ALTERNATIVAS):])


def s_horizonte(c, D, E):
    """c.HORIZONTE: por alternativa, (ejecución en meses, vida útil de la infraestructura, de la tecnología, de otros activos, duración de la demanda)."""
    D.h("Horizonte de evaluación")
    n = len(c.HORIZONTE)
    D.t("", ["Concepto", *[f"Alternativa {k + 1}" for k in range(n)]],
        [["Ejecución (expediente técnico, ejecución física y liquidación)", *[f"{x[0]} meses" for x in c.HORIZONTE]],
         *[[t, *[f"{x[i]} años" if x[i] else "No aplica" for x in c.HORIZONTE]] for i, t in enumerate(("Vida útil de la infraestructura", "Vida útil de la tecnología", "Vida útil de otros activos principales", "Tiempo que se requerirá el servicio (demanda)"), 1)]])
    f = [B.F(B.HORI, r) for r in (17, 24, 25, 26, 28)]
    for q, x in zip("HJL", c.HORIZONTE):
        e = round(x[0] / 12, 2)
        E.pon("HORI", {f"{q}{f[0]}": [e, round(x[0] / 12, 4)], **{f"{q}{r}": v for r, v in zip(f[1:], x[1:]) if v}})
        E.vacio("HORI", q, [r for r, v in zip(f[1:], x[1:]) if not v])
        fun = min(max(v for v in x[1:4] if v), x[4])
        E.final |= {f"HORI!{q}{B.F(B.HORI, 20)}": fun, f"HORI!{q}{B.F(B.HORI, 31)}": round(e + fun, 2)}
    E.vacio("HORI", " ".join("HJL"[n:]), f)


# ================================================================== 7: brecha
def _cuadro(D, E, titulo, ini, filas):
    D.t(titulo, ["Servicio", "Descripción", "Unidad de medida", *ANIOS], [[a, b, u, *v] for a, b, u, v in filas])
    E.tabla("BREC", ini, ini + B.SERVICIOS - 1, f"B C E {' '.join(B.ANIO_B)}", [(inicio(a, 4), inicio(b, 3), u, *v) for a, b, u, v in filas])


def s_demanda(c, D, E):
    D.h("Demanda del servicio")
    pob = ["Población total", "Población de referencia", "Población demandante potencial", "Población demandante efectiva", "Población demandante objetivo"]
    D.t("Población demandante", ["Población", *ANIOS], [[n, *v] for n, v in zip(pob, c.POBLACION) if v])
    for k, v in enumerate(c.POBLACION):
        if v:
            E.fila("BREC", B.A702 + k, " ".join(B.ANIO_D), v)
        else:
            E.vacio("BREC", " ".join(B.ANIO_D[:2]), [B.A702 + k])
    D.t("Variables de la demanda", ["Servicio o variable", "Tasa de crecimiento anual", "Consumo per cápita o concentración"], [[a, pct(t), x] for a, t, x in c.VARIABLES])
    E.tabla("BREC", B.VARIAB, B.VARIAB + B.SERVICIOS - 1, "B E H", [(inicio(a, 4), pct(t), corto(x, 3)) for a, t, x in c.VARIABLES])
    _cuadro(D, E, "Demanda proyectada con proyecto", B.A703, c.DEMANDA)
    D.p(c.SUPUESTOS[0])
    E.pon("BREC", {f"B{B.SUP_D}": inicio(c.SUPUESTOS[0], 5)})


def s_optimizada(c, D, E):
    """c.OPTIMIZADA: [(servicio, unidad, [(activo, capacidad actual, [acciones], capacidad optimizada)])]; el total es el del activo que menos produce."""
    D.h("Oferta optimizada")
    fil = []
    for k, (s, u, xs) in enumerate(c.OPTIMIZADA):
        r, tot = B.A704[k], (min(x[1] for x in xs), min(x[3] for x in xs))
        E.pon("BREC", {f"B{r}": inicio(s, 4), f"G{B.T704[k]}": tot[0], f"L{B.T704[k]}": tot[1]})
        for j, (a, ca, ac, co) in enumerate(xs):
            q = r + 2 * j
            fil.append([s if not j else "", u, a, ca, " / ".join(ac) or "Ninguna", co])
            E.pon("BREC", {f"D{q}": u, f"E{q}": inicio(a, 3), f"G{q}": ca, **{f"I{q + i}": corto(x) for i, x in enumerate(ac)}, f"L{q}": co})
        fil.append(["Capacidad del servicio", u, "La del activo que menos produce", tot[0], "", tot[1]])
        if len(xs) < 3:
            E.vacio("BREC", "E G L", [r + 2 * len(xs)])
    D.t("Capacidad actual y optimizada por activo", ["Servicio", "Unidad de medida", "Activo", "Capacidad actual", "Acciones de optimización", "Capacidad optimizada"], fil)
    E.vacio("BREC", "B E", B.A704[len(c.OPTIMIZADA):])


def s_oferta(c, D, E):
    D.h("Oferta del servicio")
    _cuadro(D, E, "Oferta sin proyecto (optimizada)", B.A705, c.OFERTA)
    D.p(c.SUPUESTOS[1])
    E.pon("BREC", {f"B{B.SUP_O}": [inicio(c.SUPUESTOS[1], 5), *getattr(c, "OFERTA_TAMBIEN", [])]})


def s_balance(c, D, E):
    D.h("Brecha del servicio")
    _cuadro(D, E, "Balance oferta – demanda (demanda con proyecto menos oferta sin proyecto)", B.A706,
            [(a, b, u, [round(x - y, 2) for x, y in zip(v, o[3])]) for (a, b, u, v), o in zip(c.DEMANDA, c.OFERTA)])


# ================================================================== 8: análisis técnico
def s_tecnico(c, D, E):
    D.h("Análisis de tamaño")
    D.p(c.TAMANIO[0])
    E.pon("TECN", {f"B{B.A801}": inicio(c.TAMANIO[0], 5)})
    D.t("Alternativas de tamaño", ["Alternativa", "Unidad de medida", "Valor", "Criterio o factor condicionante"], [list(x) for x in c.TAMANIO[1]])
    E.tabla("TECN", B.A801T, B.A801T + 2, "C F G H", [(inicio(a, 4), u, v, corto(x)) for a, u, v, x in c.TAMANIO[1]])
    D.h("Análisis de localización")
    D.p(c.LOCALIZACION[0])
    E.pon("TECN", {f"B{B.A802}": inicio(c.LOCALIZACION[0], 5)})
    D.t("Alternativas de localización", ["Alternativa", "Coordenadas", "Criterio o factor condicionante"], [list(x) for x in c.LOCALIZACION[1]])
    E.tabla("TECN", B.A802T, B.A802T + 2, "C F H", [(inicio(a, 4), cont(g.split(",")[0]), corto(x)) for a, g, x in c.LOCALIZACION[1]])


FACTORES = ["Especificaciones técnicas", "Garantía del servicio de mantenimiento a los equipos", "Grado de dependencia del proveedor", "Entrenamiento que brindará el proveedor", "Obsolescencia tecnológica",
            "Seguridad industrial y riesgos ambientales asociados", "Condiciones climáticas y físicas", "Disponibilidad de recursos"]


def s_tecnologia(c, D, E):
    """c.TECNOLOGIA: [(proceso, tipo 0 infraestructura, 1 equipo, 2 intangibles; activo, [(tecnología, [factores], sustento)] de una o dos opciones)]."""
    D.h("Análisis de tecnología")
    tipo = ["Infraestructura", "Equipo", "Intangibles"]
    fil, lleva, procesos = [], {}, list(dict.fromkeys(x[0] for x in c.TECNOLOGIA))
    for p, f, a, ops in c.TECNOLOGIA:
        j = lleva[p, f] = lleva.get((p, f), -1) + 1
        r = B.C803[procesos.index(p)] + 5 * f + (0, 2, 3)[j]
        assert len(ops) == 1 or j != 1, ("el activo 2 tiene una sola opción", a)
        E.pon("TECN", {f"E{r}": inicio(a, 3)})
        for i, (t, fs, x) in enumerate(ops):
            fil.append([p, tipo[f], a, f"Opción {i + 1}", t, "; ".join(FACTORES[z] for z in fs), x])
            E.pon("TECN", {f"G{r + i}": inicio(t, 3), **{f"{q}{r + i}": FACTORES[z] for q, z in zip("IJK", fs)}, f"L{r + i}": corto(x)})
            E.vacio("TECN", " ".join("IJK"[len(fs):]), [r + i])
        if len(ops) == 1 and j != 1:
            E.vacio("TECN", "G L", [r + 1])
    D.t("Tecnología de los activos con proyecto", ["Proceso", "Tipo de factor", "Activo", "Opción", "Tecnología", "Factores que condicionan la tecnología", "Sustento"], fil)
    for (p, f), j in lleva.items():
        if j < 2:
            E.vacio("TECN", "E G", [B.C803[procesos.index(p)] + 5 * f + (0, 2, 3)[j + 1]])


def s_riesgo_desastre(c, D, E):
    D.h("Medidas de reducción del riesgo de desastres")
    D.p(c.REDUCCION)
    E.pon("TECN", {f"B{B.A804}": inicio(c.REDUCCION, 5)})


def s_resumen_tecnico(c, D, E):
    """c.TECNICAS: por alternativa de solución, [(tamaño, localización, tecnología, resultado, diseño, documentos)]."""
    D.h("Alternativas técnicas factibles")
    fil = []
    for k, xs in enumerate(c.TECNICAS):
        r = B.A805 + 3 * k
        E.pon("TECN", {f"B{r}": [inicio(c.ALTERNATIVAS[k][0], 5), cont(f"Alternativa {k + 1}"), cont(f"Alternativa de solución {k + 1}")]})
        for j, x in enumerate(xs):
            fil.append([f"Alternativa {k + 1}: {c.ALTERNATIVAS[k][0]}" if not j else "", *x])
            E.pon("TECN", {f"{q}{r + j}": inicio(v, 3) for q, v in zip("DFHJLN", x)})
        if len(xs) < 3:
            E.vacio("TECN", "D F H J L N", [r + len(xs)])
    D.t("", ["Alternativa de solución", "Tamaño", "Localización", "Tecnología", "Resultado", "Resumen del diseño preliminar", "Documentos de respaldo"], fil)
    E.vacio("TECN", "B D", [B.A805 + 3 * k for k in range(len(c.TECNICAS), 3)])


# ================================================================== 9: costos
def s_reinversion(c, D, E):
    """c.REINVERSION: [(activo, unidad, cantidad, {año: soles})]."""
    D.h("Reinversiones")
    if not c.REINVERSION:
        D.p("No se prevén reinversiones durante el funcionamiento.")
        return E.vacio("COST", "B D E F", [B.A902])
    D.t("Costos de reposición de activos (S/)", ["Activo", "Unidad de medida", "Cantidad", *ANIOS], [[a, u, q, *[v.get(n + 1, "") for n in range(10)]] for a, u, q, v in c.REINVERSION])
    for k, (a, u, q, v) in enumerate(c.REINVERSION):
        r = B.A902 + k
        E.pon("COST", {f"B{r}": inicio(a, 3), f"D{r}": u, f"E{r}": q, **{f"{B.ANIO_B[n - 1]}{r}": x for n, x in v.items()}})
        E.vacio("COST", " ".join(z for n, z in enumerate(B.ANIO_B) if n + 1 not in v), [r])
    E.vacio("COST", "B D", range(B.A902 + len(c.REINVERSION), B.A902 + min(len(c.REINVERSION) + 2, B.REINVERSIONES)))


RUBROS = ["Personal", "Bienes", "Servicios", "Otros", "Mantenimiento"]


def s_oym(c, D, E):
    """c.OYM: (sin proyecto, con proyecto), cada uno con los cinco rubros (un monto o diez)."""
    D.h("Operación y mantenimiento")
    fun = min(max(v for v in c.HORIZONTE[0][1:4] if v), c.HORIZONTE[0][4])
    D.p(f"La fecha prevista de inicio de operaciones es {MESES[c.OPERA[0] - 1]} de {c.OPERA[1]} y el horizonte de funcionamiento es de {fun} años.")
    E.pon("COST", {f"G{B.FECHA_OP}": mes(*c.OPERA), f"G{B.HOR_F}": fun})
    fijo = not any(isinstance(v, list) for s in c.OYM for v in s)
    nom = [f"{t} – {'Operación: ' if k < 4 else ''}{r}" for t in ("Sin proyecto", "Con proyecto") for k, r in enumerate(RUBROS)]
    filas = [v for s in c.OYM for v in s]
    if fijo:
        D.t("Costo anual a precios de mercado (S/), igual en los diez años", ["Costo", "Costo anual"], [[n, v] for n, v in zip(nom, filas) if v is not None])
    else:
        D.t("Costos por año a precios de mercado (S/)", ["Costo", *ANIOS], [[n, *diez(v)] for n, v in zip(nom, filas) if v is not None])
    fila = [B._o(0, k) for k in range(1, 5)] + [B._m(0) + 1] + [B._o(1, k) for k in range(1, 5)] + [B._m(1) + 1]
    for r, v in zip(fila, filas):
        E.fila("COST", r, " ".join(B.ANIO_B), diez(v)) if v is not None else E.vacio("COST", " ".join(B.ANIO_B[:2]), [r])
    s, k = ([sum(diez(v or 0)[0] for v in x[:4]) for x in c.OYM], [diez(x[4] or 0)[0] for x in c.OYM])
    E.final |= {f"COST!F{B.INC_O}": s[1] - s[0], f"COST!F{B.INC_M}": k[1] - k[0]}


def s_concurrente(c, D, E):
    D.h("Control concurrente")
    if c.CONCURRENTE:
        D.p(f"Para el control concurrente de la Contraloría se prevé S/ {num(c.CONCURRENTE)}, adicionales al costo de inversión.")
        E.pon("COST", {f"P{B.CONCURR}": c.CONCURRENTE})
    else:
        D.p("El proyecto no supera los diez millones de soles, por lo que no se programa control concurrente.")
        E.vacias.append(f"COST!P{B.CONCURR}")


# ================================================================== 10: evaluación social
def s_beneficios(c, D, E):
    """c.BENEFICIOS: [(procedencia, tipo, descripción, cálculo, fuente)]; c.MONTOS: soles por año de cada tipo (o None)."""
    D.h("Beneficios sociales")
    D.t("", ["Procedencia", "Tipo de beneficio", "Descripción", "Procedimiento de cálculo", "Fuente"], [list(x) for x in c.BENEFICIOS])
    E.tabla("EVAL", B.A1001, B.A1001 + B.BENEFICIOS - 1, "B C E H K", [(inicio(a, 3), t, corto(d), corto(p), inicio(f, 3)) for a, t, d, p, f in c.BENEFICIOS])
    nom = ["Beneficios directos", "Beneficios indirectos", "Externalidades positivas", "Beneficios intangibles"]
    if any(c.MONTOS):
        D.t("Beneficios sociales por año (S/)", ["Tipo", *ANIOS], [[n, *diez(v)] for n, v in zip(nom, c.MONTOS) if v])
    else:
        D.p("Los beneficios no se expresan en soles: se usa la metodología costo – eficiencia.")
    for k, v in enumerate(c.MONTOS):
        E.fila("EVAL", B.A1001B + k, " ".join(B.ANIO_S), diez(v)) if v else E.vacio("EVAL", " ".join(B.ANIO_S[:3]), [B.A1001B + k])


def s_precios_sociales(c, D, E):
    """c.COMPOSICION: por componente y medidas, los seis porcentajes; c.COMPOSICION_OM: por rubro (tres del personal, seis de los demás); c.FACTORES: factor de cada insumo desde el transable."""
    D.h("Composición de los costos y factores de corrección a precios sociales")
    lin = B.LINEAS_S
    D.t("Factores de corrección", ["Insumo", "Factor de corrección"], [[n, x] for n, x in zip(lin[1:], c.FACTORES)])
    nom = [f"Componente {k + 1}: {n}" for k, (n, _) in enumerate(c.COMPONENTES)] + (["Medidas de reducción del riesgo y de mitigación ambiental"] if c.MEDIDAS else [])
    assert len(nom) == len(c.COMPOSICION) and all(sum(x) == 100 for x in c.COMPOSICION), "composición"
    D.t("Composición porcentual del costo de inversión", ["Componente", *lin], [[n, *[f"{v} %" for v in x]] for n, x in zip(nom, c.COMPOSICION)])
    ts = [*B.C1002[:len(c.COMPONENTES)], *([B.C1002[-1]] if c.MEDIDAS else [])]
    fac = dict(zip(lin[1:], c.FACTORES))

    def pone(r, n, v):
        if v:
            E.pon("EVAL", {f"C{r}": f"{v} %", **({f"E{r}": fac[n]} if n in fac else {})})
    for t, x in zip(ts, c.COMPOSICION):
        for j, (n, v) in enumerate(zip(lin, x)):
            pone(t + 1 + j, n, v)
    E.vacio("EVAL", "C E", [t + 2 for t in B.C1002 if t not in ts])
    if not c.COMPOSICION_OM:
        return E.vacio("EVAL", "C", [ls[0][0] for _, _, ls in B.OYM_L])
    fil = []
    for (r, n, ls), x in zip(B.OYM_L, c.COMPOSICION_OM):
        if x is None:
            E.vacio("EVAL", "C", [ls[0][0], ls[1][0]])
            continue
        assert sum(x) == 100 and len(x) == len(ls), n
        d = dict(zip((y for _, y in ls), x))
        fil.append([n if n == "Mantenimiento" else f"Operación: {n.lower()}", *[f"{d[y]} %" if y in d else "-" for y in lin]])
        for (q, y), v in zip(ls, x):
            pone(q, y, v)
    D.t("Composición porcentual de los costos incrementales de operación y mantenimiento", ["Rubro", *lin], fil)


def flujo(c, k):
    """Las ocho filas del flujo a precios sociales de la alternativa k (años 0 a 10) y sus totales."""
    f = c.ALT_COSTO[k]
    ben = [[0, *[round(x * c.ALT_BENEFICIO[k]) for x in diez(v)]] if v else None for v in c.MONTOS[:3]]
    inv = [round(inversion(c) * f * .85), *[0] * 10]
    rei = [0, *[round(sum(v.get(n, 0) for *_, v in c.REINVERSION) * .85) for n in range(1, 11)]]
    ope, man = ([0, *[round((sum(diez(v or 0)[n] for v in c.OYM[1][a:b]) - sum(diez(v or 0)[n] for v in c.OYM[0][a:b])) * .85 * f) for n in range(10)]] for a, b in ((0, 4), (4, 5)))
    ext = [0, *[c.EXT_NEG] * 10] if c.EXT_NEG else None
    cos = [inv, rei if any(rei) else None, ope, man, ext]
    tot = lambda xs: [sum(x[n] for x in xs if x) for n in range(11)]  # noqa: E731
    return ben, cos, tot(ben), tot(cos)


van = lambda i, v: sum(x / (1 + i) ** n for n, x in enumerate(v))  # noqa: E731
CRF = TSD / (1 - (1 + TSD) ** -10)


def indicadores(c, k, dc=0, db=0):
    """VAN, TIR, VAE, VAC, CAE, costo por capacidad y por beneficiario; con la variación dc de los costos y db de los beneficiarios."""
    _, _, b, s = flujo(c, k)
    b, s = [x * (1 + db) for x in b], [x * (1 + dc) for x in s]
    if any(c.MONTOS):
        n = [x - y for x, y in zip(b, s)]
        lo, hi = -.9, 5
        for _ in range(80):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if van(m, n) > 0 else (lo, m)
        return [round(van(TSD, n), 2), round(lo, 4), round(van(TSD, n) * CRF, 2), None, None, None, None]
    v = van(TSD, s)
    return [None, None, None, round(v, 2), round(v * CRF, 2), round(v / c.CAPACIDAD, 2) if c.CAPACIDAD else None, round(v / (c.BENEFICIARIOS * (1 + db)), 2)]


def s_flujos(c, D, E):
    D.h("Flujo de beneficios y costos a precios sociales")
    nb, nc = ["Beneficios directos", "Beneficios indirectos", "Externalidades positivas"], ["Costos de inversión", "Costos de reinversión", "Costos de operación incremental", "Costos de mantenimiento incremental", "Externalidades negativas"]
    col = " ".join(B.ANIO_F)
    for k in range(len(c.ALT_COSTO)):
        ben, cos, tb, tc = flujo(c, k)
        t, hay = B.C1003[k], any(c.MONTOS)
        fil = [[n, *v] for n, v in zip(nb, ben) if v] + ([["Total de beneficios sociales", *tb]] if hay else []) + [[n, *v] for n, v in zip(nc, cos) if v] + [["Total de costos sociales", *tc]] + ([["Flujo neto", *[a - b for a, b in zip(tb, tc)]]] if hay else [])
        D.t(f"Alternativa {k + 1}: flujo a precios sociales (S/)", ["Concepto", *[f"Año {n}" for n in range(11)]], fil)
        for ini, xs in ((t + 4, ben), (t + 10, cos)):
            for j, v in enumerate(xs):
                E.fila("EVAL", ini + j, col, v) if v else E.vacio("EVAL", " ".join(B.ANIO_F[:3]), [ini + j])
        E.final |= {f"EVAL!C{t + 15}": tc[0], f"EVAL!D{t + 15}": tc[1], f"EVAL!D{t + 16}": tb[1] - tc[1]}
    for t in B.C1003[len(c.ALT_COSTO):]:
        E.vacio("EVAL", "C D", [t + 4, t + 10])


def s_indicadores(c, D, E):
    D.h("Indicadores de rentabilidad social")
    xs = [indicadores(c, k) for k in range(len(c.ALT_COSTO))]
    nom = ["Valor actual neto social (S/)", "Tasa interna de retorno social", "Valor anual equivalente (S/)", "Valor actual de los costos sociales (S/)", "Costo anual equivalente (S/)", "Costo por capacidad de producción (S/)", "Costo por beneficiario directo (S/)"]
    D.p(f"Se aplicó la metodología {'costo – beneficio' if any(c.MONTOS) else 'costo – eficiencia'}, con una tasa social de descuento de 8 %.")
    D.t("Indicadores a precios sociales", ["Indicador", *[f"Alternativa {k + 1}" for k in range(len(xs))]], [[n, *[pct(x[i]) if i == 1 else x[i] for x in xs]] for i, n in enumerate(nom) if xs[0][i] is not None])
    for q, x in zip("FGH", xs):
        for i, v in enumerate(x):
            E.pon("EVAL", {f"{q}{B.A1004 + i}": pct(v) if i == 1 else v}) if v is not None else E.vacio("EVAL", q, [B.A1004 + i])
    E.vacio("EVAL", " ".join("FGH"[len(xs):]), [B.A1004, B.A1004 + 3])


VARIA = [.75, .5, .2, 0, -.2, -.5, -.75]


def s_sensibilidad(c, D, E):
    D.h("Análisis de sensibilidad")
    D.p(c.SENSIBILIDAD)
    E.pon("EVAL", {f"B{B.A1005T}": inicio(c.SENSIBILIDAD, 5)})
    i, que = (0, "Valor actual neto social (S/)") if any(c.MONTOS) else (6, "Costo por beneficiario directo (S/)")
    sig = lambda v: f"{v * 100:+.0f} %" if v else "0 %"  # noqa: E731
    tab = [[indicadores(c, 0, dc, db)[i] for dc in VARIA] for db in VARIA]
    D.t(f"{que} de la alternativa 1 según la variación de los costos (columnas) y del total de beneficiarios (filas)", ["Beneficiarios", *[f"Costos {sig(v)}" for v in VARIA]], [[sig(b), *f] for b, f in zip(VARIA, tab)])
    for k, f in enumerate(tab):
        E.fila("EVAL", B.A1005 + k, " ".join(B.SENS), f)


# ================================================================== 11: sostenibilidad
def s_tarifas(c, D, E):
    """c.TARIFA: None | ('vigente', [(servicio, tarifa)], [ingresos por año 1…10], análisis) | ('por determinar', [(servicio, [demanda año 1…10])], disposición a pagar, fuente)."""
    D.h("Ingresos por tarifas")
    si1, si2 = f"SOST!K{B.S(12)}", f"SOST!K{B.S(38)}"
    v = c.TARIFA
    if not v:
        D.p("El servicio es gratuito: no aplica el análisis de tarifas vigentes ni el de tarifas por determinar.")
        E.celdas |= {si1: "No", si2: "No"}
        E.vacio("SOST", "B E", [B.S(20)])
        return E.vacio("SOST", "E F", [B.S(29), B.S(45)])
    if v[0] == "vigente":
        D.p("El servicio cobra una tarifa vigente, aprobada en el TUPA o TUSNE; no se calcula una tarifa nueva.")
        E.celdas |= {si1: "Sí", si2: "No"}
        D.t("Tarifas vigentes", ["Servicio", "Tarifa (S/)"], [list(x) for x in v[1]])
        E.tabla("SOST", B.S(20), B.S(20) + 3, "B E", [(inicio(a, 4), x) for a, x in v[1]])
        D.t("Ingresos con las tarifas vigentes (S/)", ["Concepto", *[f"Año {n}" for n in range(11)]], [["Ingresos", 0, *v[2]]])
        E.fila("SOST", B.S(29), " ".join(B.ANIO_T), [0, *v[2]])
        D.p(v[3])
        E.pon("SOST", {f"B{B.S(36)}": inicio(v[3], 5)})
        E.vacio("SOST", "F G", [B.S(45)])
        E.vacias.append(f"SOST!B{B.S(56)}")
    else:
        D.p("El servicio cobrará una tarifa que todavía no existe: se determina en este estudio con el costo de operación y mantenimiento y la demanda.")
        E.celdas |= {si1: "No", si2: "Sí"}
        D.t("Demanda para el cálculo de la tarifa", ["Servicio", *[f"Año {n}" for n in range(11)]], [[a, 0, *x] for a, x in v[1]])
        for k, (_, x) in enumerate(v[1]):
            E.fila("SOST", B.S(45) + k, " ".join(B.ANIO_T), [0, *x])
        D.p(v[2])
        D.p(f"Fuente de la disposición a pagar: {v[3]}.")
        E.pon("SOST", {f"B{B.S(56)}": inicio(v[2], 5), f"D{B.S(58)}": inicio(v[3], 3)})
        E.vacio("SOST", "B E", [B.S(20)])
        E.vacio("SOST", "E F", [B.S(29)])


def s_privada(c, D, E):
    """c.PRIVADA: None | (ingresos por año 1…10, {año: inversión}, tasa)."""
    a, b, t = B.S(64), B.S(65), B.S(69)
    if not c.PRIVADA:
        return E.vacio("SOST", "E F", [a, b])
    D.h("Evaluación privada")
    ing, inv, tasa = c.PRIVADA
    D.t("Flujo a precios de mercado (S/)", ["Concepto", *[f"Año {n}" for n in range(11)]], [["Ingresos con tarifa", 0, *ing], ["Inversión", *[inv.get(n, 0) for n in range(11)]]])
    D.p(f"La tasa de descuento privada es {pct(tasa)}.")
    E.fila("SOST", a, " ".join(B.ANIO_T), [0, *ing])
    E.fila("SOST", b, " ".join(B.ANIO_T), [inv.get(n, 0) for n in range(11)])
    E.pon("SOST", {f"D{t}": pct(tasa)})
    om = [0, *[sum(diez(v or 0)[n] for v in c.OYM[1]) for n in range(10)]]
    E.final[f"SOST!D{B.S(70)}"] = round(van(tasa, [x - inv.get(n, 0) - o for n, (x, o) in enumerate(zip([0, *ing], om))]), 2)


def s_sostenible(c, D, E):
    D.h("Sostenibilidad")
    nom = ["Órgano técnico responsable de la operación y mantenimiento", "Disponibilidad oportuna de recursos", "Arreglos institucionales para el funcionamiento", "Capacidad de gestión del operador"]
    D.t("Capacidad institucional", ["Aspecto", "Descripción", "Fuente de información"], [[n, a, b or "-"] for n, (a, b) in zip(nom, c.SOSTIENE)])
    for k, (a, b) in enumerate(c.SOSTIENE):
        E.pon("SOST", {f"G{B.A1104 + k}": inicio(a, 5), f"K{B.A1104 + k}": inicio(b, 3)})


# ================================================================== 12 a 14
def s_gestion(c, D, E):
    D.h("Modalidad de ejecución y fuente de financiamiento")
    D.p(f"El proyecto se ejecutará por {M.MODOS[c.MODALIDAD]}. Se financia con {' y '.join(M.FUENTES[k] for k in c.FUENTES)}.")
    for ini, si in ((B.A1202, [c.MODALIDAD]), (B.A1205, c.FUENTES)):
        for k in range(5):
            E.pon("GEST", {f"G{ini + k}": "X"}) if k in si else E.vacio("GEST", "G", [ini + k])
    D.p(f"La operación y el mantenimiento estarán a cargo de {c.OPERADOR}.")
    E.pon("GEST", {f"B{B.A1204}": corto(c.OPERADOR, 3)})


CONDICION = ["Saneamiento técnico legal", "Factibilidad de servicios de agua, desagüe y electricidad", "Certificado de parámetros urbanísticos", "Permisos y autorizaciones", "Otros"]


def s_condiciones(c, D, E):
    """c.CONDICIONES: ({fila: estado} para la ejecución, {fila: estado} para el funcionamiento)."""
    D.h("Condiciones previas")
    for n, xs, ini in (("la ejecución", c.CONDICIONES[0], B.A1203E), ("el funcionamiento", c.CONDICIONES[1], B.A1203F)):
        D.t(f"Condiciones previas para {n}", ["Condición", "Estado situacional"], [[CONDICION[k], v] for k, v in xs.items()])
        for k in range(5):
            E.pon("GEST", {f"G{ini + k}": "X", f"H{ini + k}": corto(xs[k])}) if k in xs else E.vacio("GEST", "G H", [ini + k])


def s_marco(c, D, E):
    """c.MARCO: [(nivel, resumen, indicadores, medios, supuestos)] con nivel fin, propósito, componente o acción."""
    D.h("Matriz del marco lógico")
    D.t("", ["Nivel", "Resumen narrativo", "Indicadores", "Medios de verificación", "Supuestos"], [[n.capitalize(), *x] for n, *x in c.MARCO])
    sig = {"fin": B.ML_FIN, "propósito": B.ML_PRO, "componente": B.ML_C, "acción": B.ML_A}
    for n, _, i, m, s in c.MARCO:
        E.pon("MARC", {f"{q}{sig[n]}": corto(x) for q, x in zip("EHK", (i, m, s))})
        sig[n] += 1
    E.vacio("MARC", "E H K", [r for r, t in ((sig["componente"], B.ML_C + B.ML_COMP), (sig["acción"], B.ML_A + B.ML_ACC)) if r < t])


# ================================================================== armar un caso
def armar(c, carpeta):
    E = Esperado()
    carpeta.mkdir(exist_ok=True)
    for v in carpeta.iterdir():
        if v.name[:2].isdigit():
            v.unlink()
    for nombre, titulo, secciones in c.DOCUMENTOS:
        D = M.Bloques(nombre, titulo, "scan" in nombre.lower())
        for s in secciones:
            s(c, D, E) if callable(s) else D.p(s)
        D.guarda(carpeta)
    E.conflictos.update(c.CONFLICTOS)
    for k, v in c.CORRIGE.items():  # lo que cambia la fe de erratas
        assert k in E.celdas, k
        E.celdas[k] = v
    E.prohibidos.update(c.PROHIBIDOS)
    for k in (f"COST!E{B.TOTAL}", f"COST!H{B.AP_NO}"):
        E.final[k] = round(E.final[k] + getattr(c, "SUBE", 0), 2)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: ftg-6b. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/ftg-6b/{carpeta.name}\n", encoding="utf-8")
    return E
