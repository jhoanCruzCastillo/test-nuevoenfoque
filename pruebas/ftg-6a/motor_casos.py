"""Motor de los casos de prueba del Formato N° 06-A (ficha técnica general simplificada; plantilla conocimiento/plantillas/ftg-6a).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Cada sección escribe su parte en el
documento y anota las celdas a las que corresponde. Los formatos de documento son los del motor de saneamiento rural.

Uso:  python pruebas/ftg-6a/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import re
import datetime
import importlib.util
import json
import unicodedata
from pathlib import Path

_e = importlib.util.spec_from_file_location("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
rural = importlib.util.module_from_spec(_e)
_e.loader.exec_module(rural)
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DEL FORMATO N° 06-A (no es un documento oficial)"
Bloques, F, cont, inicio, pct = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.pct

_P = Path(__file__).resolve().parents[2] / "conocimiento/plantillas/ftg-6a"
_sp = importlib.util.spec_from_file_location("preparar_6a", _P / "preparar_base.py")
B = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(B)
_A = json.loads((_P / "anexos.json").read_text(encoding="utf-8"))
HOJAS = {"(principal)": B.P, **{h["codigo"]: h["hoja"] for h in _A["hojas"]}}
sin_tildes = lambda t: unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode().replace("nasca", "nazca").replace("echarati", "echarate")  # noqa: E731
UBIGEO = {sin_tildes(" | ".join(f.split(" | ")[1:])): f.split(" | ")[0] for f in _A["catalogos"]["ubigeo"]}
OTROS = ["Gestión del proyecto", "Expediente técnico", "Supervisión", "Liquidación", "Estudio de línea de base"]
MESES = "enero febrero marzo abril mayo junio julio agosto setiembre octubre noviembre diciembre".split()
TSD = .08
AMPLIO = " ".join(B.ANIO_B)


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "ftg-6a", "hojas": HOJAS}


def mes(m, a):
    """«marzo de 2027» y otras formas de escribir el mismo mes."""
    return [f"{MESES[m - 1]} de {a}", cont(f"{MESES[m - 1]} de {a}"), cont(f"{m:02d}/{a}"), cont(f"{MESES[m - 1]} {a}")]


def reparto(total, pesos, dec=2):
    """Reparte un total por periodos; el último con dato lleva el redondeo."""
    v = [round(total * p / sum(pesos), dec) for p in pesos]
    k = max(i for i, p in enumerate(pesos) if p)
    v[k] = round(total - sum(x for i, x in enumerate(v) if i != k), dec)
    return [int(x) if dec == 0 or float(x).is_integer() else x for x in v]


def acciones(c):
    """[(k, j, acción)] de los componentes y de las medidas (k = 5), en el orden de la ficha."""
    return [(k, j, a) for k, (_, xs) in enumerate(c.COMPONENTES) for j, a in enumerate(xs)] + [(5, j, a) for j, a in enumerate(c.MEDIDAS)]


def costo(a):
    """Costo total de una acción: (nombre, activo, tipo, unidad, cantidad, unidad de dimensión, dimensión, costo unitario)."""
    return round(a[7] * (a[6] or a[4]), 2)


def inversion(c):
    return round(sum(costo(a) for _, _, a in acciones(c)) + sum(x or 0 for x in c.OTROS), 2)


# ================================================================== secciones: (caso, documento, esperado)
def s_general(c, D, E):
    D.h("Datos de la Unidad Formuladora")
    D.t("", ["Dato", "Detalle"], [["Nivel de gobierno", c.UF[0]], ["Entidad", c.UF[1]], ["Unidad Formuladora", c.UF[2]], ["Responsable de la Unidad Formuladora", c.UF[3]]])
    E.pon("", {"R9": c.UF[0], "R11": inicio(c.UF[1], 5), "R13": inicio(c.UF[2], 5), "R15": inicio(c.UF[3], 5)})
    D.h("Clasificación funcional")
    D.t("", ["Clasificador", "Código y nombre"], [[n, x] for n, x in zip(("Función", "División funcional", "Grupo funcional", "Sector responsable", "Tipología del proyecto"), c.FUNCION)])
    for r, x in zip((21, 23, 25, 27, 29), c.FUNCION):
        E.pon("", {f"G{r}": cont(" ".join(x.split()[1:]) if x[0].isdigit() else x)})


def s_nombre(c, D, E):
    D.h("Nombre del proyecto")
    D.p(" ".join(c.NOMBRE) + ".")
    E.pon("", {"B36": c.NOMBRE[0], "J36": inicio(re.sub(r"^(?:del|de la|de) ", "", c.NOMBRE[1]), 5), "Q36": cont(c.LUGAR)})


def s_brecha_ind(c, D, E):
    D.h("Contribución al cierre de brechas")
    D.p(f"Servicio público con brecha identificada y priorizada en el PMI: {c.SERVICIO}.")
    D.t("Indicadores de brecha", ["Indicador", "Unidad de medida", "Espacio geográfico", "Año", "Valor"], [list(x) for x in c.INDICADORES])
    D.p(f"El proyecto contribuye al cierre de la brecha con una capacidad de producción de {c.CONTRIBUCION[0]} {c.CONTRIBUCION[1]}.")
    E.pon("", {"M43": inicio(c.SERVICIO, 4), f"M{B.F(B.P, 50)}": c.CONTRIBUCION[0]})
    E.tabla("", 47, 49, "B M Q U Y", [(inicio(a, 5), b, inicio(e, 2), y, v) for a, b, e, y, v in c.INDICADORES])


def s_localidades(c, D, E):
    D.h("Área de estudio y área de influencia")
    for que, xs, ini in (("Área de estudio", c.ESTUDIO, B.A201), ("Área de influencia", c.INFLUENCIA, B.A202)):
        if xs is c.ESTUDIO and ini == B.A202:
            D.p("El área de influencia coincide con el área de estudio: comprende las mismas localidades.")
        else:
            D.t(que, ["Departamento", "Provincia", "Distrito", "Localidad"], [list(x) for x in xs])
        E.tabla("AREA", ini, ini + 9, "C G K O S", [(*x, UBIGEO[sin_tildes(" | ".join((x[2], x[1], x[0])))]) for x in xs])


def s_croquis(c, D, E):
    D.h("Croquis de ubicación")
    D.p(f"Leyenda: {c.CROQUIS[0]}")
    D.p(f"Fuente del croquis: {c.CROQUIS[1]}.")
    E.pon("AREA", {f"T{B.F(B.AREA, 27)}": cont(c.CROQUIS[0].split(";")[0]), f"G{B.F(B.AREA, 28)}": inicio(c.CROQUIS[1], 4)})


def s_up(c, D, E):
    D.h("Unidad productora")
    D.p(f"Nombre de la unidad productora: {c.UP}.")
    E.pon("UP", {"F5": inicio(c.UP, 4)})
    if c.UP_CODIGO:
        D.p(f"Código de la unidad productora: {c.UP_CODIGO}.")
        E.pon("UP", {"J7": c.UP_CODIGO})
    else:
        E.vacias.append("UP!J7")
    D.t("Localización", ["Departamento", "Provincia", "Distrito", "Localidad", "Coordenadas (latitud, longitud)"], [list(x) for x in c.UBICACION])
    E.tabla("UP", B.A303, B.A303 + 5, "C F I L O", [(*x[:4], cont(x[4].split(",")[0])) for x in c.UBICACION])


def s_diagnostico(c, D, E):
    D.h("Diagnóstico de la unidad productora")
    for t in c.DIAGNOSTICO:
        D.p(t)
    E.pon("UP", {f"B{B.F(B.UP, 21)}": cont(c.CLAVE_DIAG)})


def s_problema(c, D, E):
    D.h("Problema central")
    d, i, di, u, v = c.PROBLEMA
    D.p(d)
    D.t("Indicador del problema", ["Indicador", "Descripción", "Unidad de medida", "Valor"], [[i, di, u, v]])
    E.pon("PROB", {"B7": inicio(d, 5), "F7": inicio(i, 5), "J7": inicio(di, 4), "M7": u, "N7": v})


def s_causas(c, D, E):
    for tit, xs, filas, letra, tope in (("Causas del problema", c.CAUSAS, B.CAUSA, "C", 5), ("Efectos del problema", c.EFECTOS, B.EFECTO, "E", 3)):
        uno = "Causa" if letra == "C" else "Efecto"
        D.h(tit)
        fil = []
        for k, (d, sust, ind) in enumerate(xs):
            for j, x in enumerate(ind):
                fil.append([f"{letra}D {k + 1}: {d}" if not j else "", sust if not j else "", f"{letra}I {k + 1}.{j + 1}: {x}"])
            E.pon("PROB", {f"B{filas[k]}": inicio(d, 5), f"F{filas[k]}": inicio(sust, 5), **{f"J{filas[k] + j}": inicio(x, 5) for j, x in enumerate(ind)}})
            E.vacio("PROB", "J", [filas[k] + j for j in range(len(ind), 3)])
        for k in range(len(xs), tope):
            E.vacio("PROB", "B F J", [filas[k]])
        D.t("", [f"{uno} direct{'a' if letra == 'C' else 'o'}", "Sustento (evidencias)", f"{uno}s indirect{'a' if letra == 'C' else 'o'}s"], fil)


def s_objetivos(c, D, E):
    D.h("Objetivo central, medios y fines")
    D.p(f"Objetivo central: {c.OBJETIVO}")
    E.pon("PROB", {f"B{B.OBJ}": inicio(c.OBJETIVO, 5)})
    fil = []
    for k, (m, xs) in enumerate(c.MEDIOS):
        fil += [[f"MF {k + 1}: {m}" if not j else "", f"{k + 1}.{j + 1} {a}"] for j, a in enumerate(xs)]
        fs = B.MEDIO[k]
        E.pon("PROB", {f"C{fs[0]}": inicio(m, 5), **{f"G{fs[j]}": inicio(a, 5) for j, a in enumerate(xs)}})
        E.vacio("PROB", "G", fs[len(xs):len(xs) + 2])
    for fs in B.MEDIO[len(c.MEDIOS):]:
        E.vacio("PROB", "C G", fs[:1])
    D.t("Medios fundamentales y acciones", ["Medio fundamental", "Acciones"], fil)
    D.t("Fines", ["Fin directo", "Fines indirectos"], [[f"FD {k + 1}: {d}" if not j else "", f"FI {k + 1}.{j + 1}: {x}"] for k, (d, ind) in enumerate(c.FINES) for j, x in enumerate(ind)])
    for k, r in enumerate(B.FIN):
        if k < len(c.FINES):
            d, ind = c.FINES[k]
            E.pon("PROB", {f"B{r}": inicio(d, 5), **{f"F{r + j}": inicio(x, 5) for j, x in enumerate(ind)}})
        else:
            E.vacio("PROB", "B F", [r])


def s_alternativas(c, D, E):
    D.h("Alternativas de solución")
    for k, t in enumerate(c.ALTERNATIVAS):
        D.p(f"Alternativa {k + 1}: {t}")
        E.pon("PROB", {f"B{B.ALTERNATIVA[k]}": inicio(t, 5)})
    E.vacio("PROB", "B", B.ALTERNATIVA[len(c.ALTERNATIVAS):])


def s_horizonte(c, D, E):
    D.h("Horizonte de evaluación")
    una = lambda x: f"{x} meses" if c.HORIZONTE_EN_MESES else f"{x} años" if x != 1 else "1 año"  # noqa: E731
    D.t("", ["Fase", *[f"Alternativa {k + 1}" for k in range(len(c.HORIZONTE))]],
        [["Ejecución (expediente técnico, ejecución física y liquidación)", *[una(a) for a, _ in c.HORIZONTE]], ["Funcionamiento", *[f"{b} años" for _, b in c.HORIZONTE]]])
    for q, x in zip("HJL", c.HORIZONTE):
        E.pon("HORI", {f"{q}7": round(x[0] / 12, 2) if c.HORIZONTE_EN_MESES else x[0], f"{q}10": x[1]})
        E.final[f"HORI!{q}12"] = (round(x[0] / 12, 2) if c.HORIZONTE_EN_MESES else x[0]) + x[1]
    E.vacio("HORI", " ".join("HJL"[len(c.HORIZONTE):]), [7, 10])


def s_servicio(c, D, E):
    D.h("Definición y caracterización del servicio")
    D.p(c.CARACTERIZACION)
    E.pon("BREC", {f"B{B.A601}": inicio(c.CARACTERIZACION, 5)})


ANIOS = [f"Año {k + 1}" for k in range(10)]


def _cuadro(c, D, E, titulo, ini, filas):
    D.t(titulo, ["Servicio", "Descripción", "Unidad de medida", *ANIOS], [[a, b, u, *v] for a, b, u, v in filas])
    E.tabla("BREC", ini, ini + 5, f"B C E {AMPLIO}", [(inicio(a, 4), inicio(b, 3), u, *v) for a, b, u, v in filas])


def s_demanda(c, D, E):
    D.h("Demanda del servicio")
    _cuadro(c, D, E, "Demanda proyectada", B.A602, c.DEMANDA)
    D.p(c.SUPUESTOS[0])
    E.pon("BREC", {f"B{B.F(B.BREC, 21)}": inicio(c.SUPUESTOS[0], 5)})


def s_oferta(c, D, E):
    D.h("Oferta del servicio")
    _cuadro(c, D, E, "Oferta optimizada sin proyecto", B.A603, c.OFERTA)
    D.p(c.SUPUESTOS[1])
    E.pon("BREC", {f"B{B.F(B.BREC, 33)}": [inicio(c.SUPUESTOS[1], 5), *getattr(c, "OFERTA_TAMBIEN", [])]})


def s_balance(c, D, E):
    D.h("Brecha del servicio")
    _cuadro(c, D, E, "Balance oferta – demanda (demanda con proyecto menos oferta optimizada)", B.A604,
            [(a, b, u, [round(x - y, 2) for x, y in zip(v, o[3])]) for (a, b, u, v), o in zip(c.DEMANDA, c.OFERTA)])


def s_tecnico(c, D, E):
    for (tit, q), t in zip((("Análisis de tamaño", "B10"), ("Análisis de localización", "B16"), ("Análisis de tecnología", "B22")), c.TECNICO):
        D.h(tit)
        D.p(t)
        E.pon("TECN", {q: inicio(t, 5)})


def s_costos(c, D, E):
    D.h("Costos de inversión a precios de mercado")
    cab = ["N°", "Acción", "Activo", "Tipo de factor productivo", "Unidad física", "Cantidad", "Dimensión física", "Metrado", "Costo unitario (S/)", "Costo total (S/)"]
    fila = lambda n, a: [n, a[0], a[1], a[2], a[3], a[4], a[5] or "", a[6] or "", a[7] if a[7] not in c.SIN_UNITARIO else "", costo(a)]  # noqa: E731
    for k, (nombre, xs) in enumerate(c.COMPONENTES):
        D.t(f"Componente {k + 1}: {nombre}", cab, [fila(f"{k + 1}.{j + 1}", a) for j, a in enumerate(xs)])
        E.pon("COST", {f"B{B.C801[k][0]}": inicio(nombre, 5)})
    if c.MEDIDAS:
        D.t("Medidas de reducción del riesgo y de mitigación ambiental", cab, [fila(f"M.{j + 1}", a) for j, a in enumerate(c.MEDIDAS)])
    hechas = set()
    for k, j, a in acciones(c):
        r = B.C801[k][1][j]
        hechas.add(r)
        E.pon("COST", {f"B{r}": inicio(a[0], 5), f"E{r}": inicio(a[1], 2), f"G{r}": a[2], f"I{r}": a[3], f"J{r}": a[4], f"K{r}": a[5], f"L{r}": a[6], f"N{r}": costo(a)})
        if a[7] in c.SIN_UNITARIO:
            E.vacio("COST", "M", [r])
        else:
            E.pon("COST", {f"M{r}": a[7]})
        if not a[6]:
            E.vacio("COST", "K L", [r])
    for k, (t, fs) in enumerate(B.C801):
        libres = [r for r in fs if r not in hechas][:2]
        E.vacio("COST", "B N", libres)
        if k < 5 and k >= len(c.COMPONENTES):
            E.vacio("COST", "B", [t])
    dir_ = round(sum(costo(a) for _, _, a in acciones(c)), 2)
    otros = round(sum(x or 0 for x in c.OTROS), 2)
    D.t("Otros costos de inversión", ["Concepto", "Costo (S/)"], [[n, x] for n, x in zip(OTROS, c.OTROS) if x] + [["Subtotal de otros costos", otros]])
    for k, x in enumerate(c.OTROS):
        E.pon("COST", {f"E{B.OTROS + k}": x}) if x else E.vacio("COST", "E", [B.OTROS + k])
    D.p(f"El subtotal de los componentes es S/ {rural.num(dir_)} y el costo total de inversión, S/ {rural.num(inversion(c))}, a precios de mercado.")
    E.controles |= {"costo-directo": dir_, "otros-costos": otros, "costo-total": inversion(c)}
    E.final |= {f"COST!M{B.SUB}": dir_, f"COST!E{B.TOTAL}": inversion(c)}


def s_reinversion(c, D, E):
    D.h("Reinversiones")
    if not c.REINVERSION:
        D.p("No se prevén reinversiones durante el funcionamiento.")
        return E.vacio("COST", "B D F", [B.A802])
    D.t("Costos de reposición de activos (S/)", ["Reinversión", "Activo", "Tipo de factor productivo", *ANIOS], [[g if not j else "", a, t, *[v.get(n + 1, "") for n in range(10)]] for g, xs in c.REINVERSION for j, (a, t, v) in enumerate(xs)])
    for k, (g, xs) in enumerate(c.REINVERSION):
        E.pon("COST", {f"B{B.A802 + 3 * k}": inicio(g, 4)})
        for j, (a, t, v) in enumerate(xs):
            r = B.A802 + 3 * k + j
            E.pon("COST", {f"D{r}": inicio(a, 3), f"F{r}": t, **{f"{B.ANIO_R[n - 1]}{r}": x for n, x in v.items()}})
            E.vacio("COST", " ".join(q for n, q in enumerate(B.ANIO_R) if n + 1 not in v), [r])
    E.vacio("COST", "B D F", [B.A802 + 3 * len(c.REINVERSION)] if len(c.REINVERSION) < 3 else [])


def s_oym(c, D, E):
    D.h("Operación y mantenimiento")
    D.p(f"La fecha prevista de inicio de operaciones es {MESES[c.OPERA[0] - 1]} de {c.OPERA[1]} y el horizonte de funcionamiento es de {c.HORIZONTE[0][1]} años.")
    E.pon("COST", {f"G{B.FECHA_OP}": mes(*c.OPERA), f"G{B.HOR_F}": c.HORIZONTE[0][1]})
    nom = ["Sin proyecto – Operación", "Sin proyecto – Mantenimiento", "Con proyecto – Operación", "Con proyecto – Mantenimiento"]
    filas = [v if isinstance(v, list) else [v] * 10 for v in c.OYM]
    if any(isinstance(v, list) for v in c.OYM):
        D.t("Costos por año a precios de mercado (S/)", ["Costo", *ANIOS], [[n, *v] for n, v in zip(nom, filas)])
    else:
        D.t("Costo anual a precios de mercado (S/), igual en los diez años", ["Costo", "Costo anual"], [[n, v] for n, v in zip(nom, c.OYM)])
    for k, v in enumerate(filas):
        E.fila("COST", B.A803 + k, AMPLIO, v)
    for k in (0, 1):
        E.final[f"COST!F{B.A803 + 4 + k}"] = filas[2 + k][0] - filas[k][0]


def _periodos(c):
    tipo, num, (m, a) = c.CRONOGRAMA
    agr = num > 12  # la ficha tiene 12 columnas: los meses se juntan en trimestres
    junta = lambda v: [round(sum(x or 0 for x in v[i:i + 3]), 2) for i in range(0, num, 3)] if agr else v  # noqa: E731
    uno = {"Meses": "Mes", "Bimestres": "Bimestre", "Trimestres": "Trimestre", "Cuatrimestres": "Cuatrimestre"}[tipo]
    return tipo, num, m, a, agr, junta, [f"{uno} {k + 1}" for k in range(num)]


def _orden(c):
    xs = acciones(c)
    return [xs[i] for i in c.ORDEN] if c.ORDEN else xs


def s_financiero(c, D, E):
    D.h("Cronograma de metas financieras")
    tipo, num, m, a, agr, junta, cab = _periodos(c)
    D.p(f"La ejecución se inicia en {MESES[m - 1]} de {a} y se programa en {num} {tipo.lower()}.")
    E.pon("COST", {f"F{B.INI_E}": mes(m, a), f"F{B.TIPO_P}": "Trimestres" if agr else tipo, f"F{B.NUM_P}": (num + 2) // 3 if agr else num})
    fil = []
    for k, j, x in _orden(c):
        v = reparto(costo(x), c.PESOS[x[0]])
        fil.append([x[0], *[y or "" for y in v], costo(x)])
        for q, y in zip(B.PER_4, junta(v)):
            E.pon("COST", {f"{q}{B.C804[k][1][j]}": y}) if y else E.vacio("COST", q, [B.C804[k][1][j]])
    D.t("Programación financiera de las acciones (S/)", ["Acción", *cab, "Total"], fil)
    fil = []
    for i, (n, t) in enumerate(zip(OTROS, c.OTROS)):
        if not t:
            E.vacio("COST", " ".join(B.PER_O[:2]), [B.OTROS4 + i])
            continue
        v = reparto(t, c.PESOS[n])
        fil.append([n, *[y or "" for y in v], t])
        for q, y in zip(B.PER_O, junta(v)):
            E.pon("COST", {f"{q}{B.OTROS4 + i}": y}) if y else E.vacio("COST", q, [B.OTROS4 + i])
    D.t("Programación financiera de otros costos (S/)", ["Concepto", *cab, "Total"], fil)
    E.final[f"COST!P{B.TOTAL4}"] = inversion(c)


def s_fisico(c, D, E):
    D.h("Cronograma de metas físicas")
    tipo, num, m, a, agr, junta, cab = _periodos(c)
    fil = []
    for k, j, x in _orden(c):
        meta, u = (x[6], x[5]) if x[6] else (x[4], x[3])
        v = reparto(meta, c.PESOS[x[0]], 2 if x[6] or meta == 1 else 0)
        fil.append([x[0], u, *[y or "" for y in v], meta])
        for q, y in zip(B.PER_5, junta(v)):
            E.pon("COST", {f"{q}{B.C805[k][1][j]}": y}) if y else E.vacio("COST", q, [B.C805[k][1][j]])
    D.t("Programación de metas físicas", ["Acción", "Unidad de medida", *cab, "Meta total"], fil)


def s_aporte(c, D, E):
    D.h("Financiamiento")
    if c.APORTE:
        D.p(f"Los beneficiarios sí aportan a la inversión: S/ {rural.num(c.APORTE)}, en {c.APORTE_EN}. El resto se financia con fondos públicos.")
        E.pon("COST", {f"C{B.AP_SI}": "X", f"H{B.AP_SI}": c.APORTE})
        E.vacias.append(f"COST!C{B.AP_NO}")
    else:
        D.p("Los beneficiarios no aportan a la inversión: todo se financia con fondos públicos.")
        E.pon("COST", {f"C{B.AP_NO}": "X"})
        E.vacias += [f"COST!C{B.AP_SI}", f"COST!H{B.AP_SI}"]
    E.final[f"COST!H{B.AP_NO}"] = round(inversion(c) - (c.APORTE or 0), 2)


FUENTES = ["recursos ordinarios", "recursos directamente recaudados", "recursos por operaciones oficiales de crédito", "donaciones y transferencias", "recursos determinados"]
MODOS = ["administración directa", "administración indirecta, por contrata", "asociación público privada", "administración indirecta, por núcleo ejecutor", "obras por impuestos (Ley 29230)"]


def s_gestion(c, D, E):
    D.h("Modalidad de ejecución y fuente de financiamiento")
    D.p(f"El proyecto se ejecutará por {MODOS[c.MODALIDAD]}. Se financia con {' y '.join(FUENTES[k] for k in c.FUENTES)}.")
    for ini, si in ((B.A1102, [c.MODALIDAD]), (B.A1103, c.FUENTES)):
        for k in range(5):
            E.pon("GEST", {f"G{ini + k}": "X"}) if k in si else E.vacio("GEST", "G", [ini + k])
    D.h("Requerimientos institucionales y normativos")
    D.p(c.REQUISITOS)
    E.pon("GEST", {f"B{B.A1104}": inicio(c.REQUISITOS, 5)})


def social(c):
    """Los siete indicadores de cada alternativa, con inversión y costos sociales al 85 % del precio de mercado."""
    out = []
    sin_, con_ = (sum((v if isinstance(v, list) else [v] * 10)[0] for v in c.OYM[i:i + 2]) for i in (0, 2))
    crf = TSD / (1 - (1 + TSD) ** -10)
    for f in c.ALT_COSTO:
        inv, inc = inversion(c) * f * .85, (con_ - sin_) * .85
        van = lambda i, inv=inv, inc=inc: -inv + sum((c.BENEFICIO - inc) / (1 + i) ** t for t in range(1, 11))  # noqa: E731
        if c.BENEFICIO:
            a, b = -.9, 5
            for _ in range(80):
                m = (a + b) / 2
                a, b = (m, b) if van(m) > 0 else (a, m)
            out.append([round(van(TSD), 2), round(a, 4), round(van(TSD) * crf, 2), None, None, None, None])
        else:
            vac = inv + sum(inc / (1 + TSD) ** t for t in range(1, 11))
            out.append([None, None, None, round(vac, 2), round(vac * crf, 2), round(vac / c.CAPACIDAD, 2), round(vac / c.BENEFICIARIOS, 2)])
    return out


def s_social(c, D, E):
    D.h("Evaluación social")
    xs = social(c)
    nom = ["Valor actual neto social (S/)", "Tasa interna de retorno social", "Valor anual equivalente (S/)", "Valor actual de los costos sociales (S/)", "Costo anual equivalente (S/)", "Costo por capacidad de producción (S/)", "Costo por beneficiario directo (S/)"]
    D.p(f"Se aplicó la metodología {'costo – beneficio' if c.BENEFICIO else 'costo – eficiencia'}, con una tasa social de descuento de 8 %.")
    D.t("Indicadores a precios sociales", ["Indicador", *[f"Alternativa {k + 1}" for k in range(len(xs))]], [[n, *[pct(x[i]) if i == 1 else x[i] for x in xs]] for i, n in enumerate(nom) if xs[0][i] is not None])
    for q, x in zip("FGH", xs):
        for i, v in enumerate(x):
            E.pon("EVAL", {f"{q}{9 + i}": pct(v) if i == 1 else v}) if v is not None else E.vacio("EVAL", q, [9 + i])
    E.vacio("EVAL", " ".join("FGH"[len(xs):]), [9, 12])


def s_sostenible(c, D, E):
    D.h("Sostenibilidad")
    nom = ["Órgano técnico responsable de la operación y mantenimiento", "Disponibilidad oportuna de recursos", "Arreglos institucionales para el funcionamiento", "Capacidad de gestión del operador"]
    D.t("Capacidad institucional", ["Aspecto", "Descripción", "Fuente de información"], [[n, a, b or "-"] for n, (a, b) in zip(nom, c.SOSTIENE)])
    for k, (a, b) in enumerate(c.SOSTIENE):
        E.pon("SOST", {f"G{7 + k}": inicio(a, 5), f"K{7 + k}": inicio(b, 3)})


def s_riesgos(c, D, E):
    D.h("Gestión integral de los riesgos")
    D.t("Matriz de riesgos", ["Tipo de riesgo", "Descripción", "Probabilidad de ocurrencia", "Impacto", "Medidas de mitigación"], [list(x) for x in c.RIESGOS])
    E.tabla("SOST", B.A1002, B.A1002 + 7, "B E H J L", [(inicio(a, 2), inicio(b, 4), p, i, inicio(m, 4)) for a, b, p, i, m in c.RIESGOS])


PASO = {"ET": ("Expediente técnico", "Elaboración del expediente técnico"), "SUP": ("Supervisión", "Supervisión del proyecto"), "EJE": ("Ejecución", None)}
SELEC = ["Convocatoria", "Integración de bases", "Buena pro", "Suscripción del contrato"]


def s_plan(c, D, E):
    D.h("Plan de implementación")
    a, m = c.DURACION
    D.p(f"El plan de implementación dura {a} año{'s' if a != 1 else ''} y {m} mes{'es' if m != 1 else ''}.")
    E.pon("GEST", {"F4": a, "G4": m})
    f = lambda d: d.strftime("%d/%m/%Y")  # noqa: E731
    cab = ["Actividad", "Inicio", "Fin", "Órgano responsable"]
    for e, (nom, ult) in PASO.items():
        ini, sel, p, q, x = B.PASOS[e]
        fil = []
        sel_, ultimo = c.PLAN[e]
        for r, n, v in zip(range(p, q + 1), SELEC, sel_ or [None] * 4):
            if v:
                fil.append([n, f(v[0]), f(v[1]), v[2]])
                E.pon("GEST", {f"F{r}": v[0], f"G{r}": v[1], f"H{r}": inicio(v[2], 3)})
            else:
                E.vacio("GEST", "F G H", [r])
        if ultimo:
            fil.append([ult, f(ultimo[0]), f(ultimo[1]), ultimo[2]])
            E.pon("GEST", {f"F{x}": ultimo[0], f"G{x}": ultimo[1], f"H{x}": inicio(ultimo[2], 3)})
        if fil:
            D.t(f"Etapa: {nom}", cab, fil)
    D.t("Ejecución contractual", cab, [[n, f(i), f(g), o] for n, i, g, o in c.PLAN["ACC"]])
    E.tabla("GEST", B.A111, B.A111 + 9, "B F G H", [(inicio(n, 4), i, g, inicio(o, 3)) for n, i, g, o in c.PLAN["ACC"]])
    D.t("Cierre", cab, [[n, f(i), f(g), o] for n, (i, g, o) in zip(("Recepción", "Liquidación física y financiera", "Transferencia"), c.PLAN["CIERRE"])])
    for r, (i, g, o) in zip(B.CIERRE, c.PLAN["CIERRE"]):
        E.pon("GEST", {f"F{r}": i, f"G{r}": g, f"H{r}": inicio(o, 3)})


def s_ambiente(c, D, E):
    D.h("Impacto ambiental")
    for n, xs, ini, tope in (("ejecución", c.IMPACTOS[0], B.AMB_E, 5), ("funcionamiento", c.IMPACTOS[1], B.AMB_F, 4)):
        D.t(f"Durante la {n}" if n[0] == "e" else f"Durante el {n}", ["Impacto negativo", "Medida de mitigación", "Costo (S/)"], [[a, b, x if x is not None else "Incluido en gastos generales"] for a, b, x in xs])
        E.tabla("AMBI", ini, ini + tope - 1, "B F I", [(inicio(a, 3), inicio(b, 4), x) for a, b, x in xs])
        E.vacio("AMBI", "I", [ini + k for k, x in enumerate(xs) if x[2] is None])


def s_conclusion(c, D, E):
    D.h("Conclusiones y recomendaciones")
    for t in c.CONCLUSIONES:
        D.p(t)
    E.pon("CONC", {"B6": cont(c.CLAVE_CONC)})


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
    for k in (f"COST!E{B.TOTAL}", f"COST!H{B.AP_NO}"):
        E.final[k] = round(E.final[k] + getattr(c, "SUBE", 0), 2)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: ftg-6a. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/ftg-6a/{carpeta.name}\n", encoding="utf-8")
    return E
