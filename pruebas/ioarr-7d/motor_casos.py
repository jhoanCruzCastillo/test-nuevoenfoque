"""Motor de los casos de prueba del Formato N° 07-D (IOARR de emergencia; plantilla conocimiento/plantillas/ioarr-7d).

Es el motor del Formato N° 07-C (../ioarr-7c/motor_casos.py), cargado con las filas de este formato. Aquí van las secciones que
cambian: el decreto de emergencia y el registro fuera de plazo, la responsabilidad funcional sin brecha, quién opera y mantiene,
las capacidades sin la de diseño, y los costos sin mantenimiento por año.
"""
import importlib.util
import json
import re
from pathlib import Path

from calculo import pb as B

_e = importlib.util.spec_from_file_location("motor_7c", Path(__file__).resolve().parents[1] / "ioarr-7c" / "motor_casos.py")
M = importlib.util.module_from_spec(_e)
_e.loader.exec_module(M)  # su «from calculo import pb» toma el calculo.py de esta carpeta
assert M.B is B
AVISO = M.AVISO = M.rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DEL FORMATO N° 07-D (no es un documento oficial)"
Activo, Bloques, F, cont, inicio, num, fil, z, mes, reparto, grupos = M.Activo, M.Bloques, M.F, M.cont, M.inicio, M.num, M.fil, M.z, M.mes, M.reparto, M.grupos
MESES, APARTE, s_metas = M.MESES, M.APARTE, M.s_metas


class Esperado(M.rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "ioarr-7d", "hojas": {"(principal)": B.HOJA}}


def texto(D, E, titulo, r, t, n=5):
    if titulo:
        D.h(titulo)
    D.p(t)
    E.pon("", {f"C{fil(r)}": inicio(t, n)})


# ================================================================== secciones: (caso, documento, esperado)
def s_nombre(c, D, E):
    D.h("Nombre de la inversión")
    D.p(c.NOMBRE)
    E.pon("", {"C7": inicio(c.NOMBRE, 5)})
    if c.CODIGO:
        D.p(f"Código único de la inversión: {c.CODIGO}.")
        E.pon("", {"E9": c.CODIGO})
    else:
        E.vacias.append("E9")


def s_emergencia(c, D, E):
    ds, prorroga, por = c.DECRETO
    D.h("Declaratoria de estado de emergencia")
    D.p(f"Con el Decreto Supremo N° {ds} se declaró el estado de emergencia en {por}." + (f" El plazo fue prorrogado con el Decreto Supremo N° {prorroga}." if prorroga else ""))
    E.pon("", {"E11": cont(ds)})
    if c.FUERA_DE_PLAZO:
        D.h("Registro posterior al plazo de la emergencia")
        D.p(c.FUERA_DE_PLAZO)
        E.pon("", {f"F{B.FUERA}": inicio(c.FUERA_DE_PLAZO, 5)})
    else:
        E.vacias.append(f"F{B.FUERA}")


def s_funcion(c, D, E):
    D.h("Responsabilidad funcional")
    D.t("Clasificador de responsabilidad funcional", ["Clasificador", "Código y nombre"], [[n, x] for n, x in zip(("Función", "División funcional", "Grupo funcional", "Sector responsable", "Servicio", "Tipología de inversión"), c.FUNCION)])
    for r, x in zip((17, 19, 21, 23, 25, 27), c.FUNCION):
        E.pon("", {f"E{fil(r)}": cont(" ".join(x.split()[1:]) if x[0].isdigit() else x)})


def s_organos(c, D, E):
    D.h("Institucionalidad")
    D.t("", ["Órgano", "Nivel de gobierno", "Entidad", "Unidad orgánica", "Responsable"], [["OPMI", *c.OPMI], ["Unidad Formuladora (UF)", *c.UF], ["Unidad Ejecutora de Inversiones (UEI)", *c.UEI]])
    for ini, x in ((32, c.OPMI), (38, c.UF), (44, c.UEI)):
        E.pon("", {f"H{fil(ini + k)}": v if k == 0 else cont(re.sub(r"^[A-ZÁ-Ú][a-zá-ú]{1,5}\. ", "", v)) if k == 3 else inicio(v, 5) for k, v in enumerate(x)})
    if c.UE:
        D.p(f"Unidad Ejecutora presupuestal (UE): {c.UE}.")
        E.pon("", {f"H{fil(50)}": cont(" ".join(c.UE.split()[:4]))})
    elif not c.MANTIENE[0]:
        E.vacias.append(f"H{fil(50)}")


def s_up(c, D, E):
    D.h("Unidad productora")
    D.p(f"Nombre de la unidad productora: {c.UP}.")
    E.pon("", {f"F{B.UPN}": inicio(c.UP, 4)})
    if c.UP_CODIGO:
        D.p(f"{c.UP_CODIGO[0]}: {c.UP_CODIGO[1]}.")
        E.pon("", {f"F{fil(56)}": c.UP_CODIGO[1]})
    else:
        E.vacias.append(f"F{fil(56)}")
    D.t("Localización de la unidad productora", ["Departamento", "Provincia", "Distrito", "Centro poblado", "Coordenadas UTM"], [list(x) for x in c.UBICACION])
    E.tabla("", B.UBI, B.UBI + 3, "C D E F G", [(*x[:4], [cont(x[4].split(",")[0]), cont(x[4].split(",")[0].replace(" ", "", 1))]) for x in c.UBICACION])


def s_mantiene(c, D, E):
    D.h("Operación y mantenimiento")
    ue, opera, paga = c.MANTIENE
    for x, celda, t in ((ue, f"H{fil(84)}", "El financiamiento de la operación y mantenimiento estará a cargo de la unidad ejecutora {}."), (opera, f"D{fil(87)}", "La operación y el mantenimiento no estarán a cargo de una unidad ejecutora sino de una entidad privada: {}."),
                        (paga, f"H{fil(90)}", "El financiamiento del mantenimiento lo asumirá una organización privada: {}.")):
        if x:
            D.p(t.format(x))
            E.pon("", {celda: cont(" ".join(x.split()[:4]))})
        else:
            E.vacias.append(celda)


OBJ = ["aumentar el nivel de calidad del servicio ante un cambio menor de la demanda", "reducir los tiempos de producción", "reducir los tiempos del usuario en colas y desplazamientos", "reducir los costos de producción"]


def s_optimizacion(c, D, E):
    x = c.OPTIMIZACION
    for tit, r, t in (("Estado situacional de la oferta existente", 99, x["oferta"]), ("Restricciones a la provisión del servicio", 104, x["restricciones"]), ("Problema operativo", 107, x["problema"])):
        texto(D, E, tit, r, t)
    D.h("Objetivo e intervención")
    D.p(f"El objetivo de la optimización es {' y '.join(OBJ[k] for k in x['objetivos'])}.")
    for k in range(4):
        E.pon("", {f"K{fil(111) + k}": "X"}) if k in x["objetivos"] else E.vacias.append(f"K{fil(111) + k}")
    texto(D, E, "", 119, x["intervencion"])
    _capacidad(D, E, x["capacidad"], (123, 125, 127, 129), "con la optimización")


def _capacidad(D, E, x, filas, con):
    """(unidad, capacidad de diseño o None, actual, final): la de diseño no la pide el formato, pero los informes suelen traerla."""
    u, d, a, f = x
    D.t("Capacidad de producción", ["Capacidad", "Unidad de medida", "Valor"], [*([["Capacidad de diseño", u, d]] if d else []), ["Capacidad actual", u, a], [f"Capacidad {con}", u, f]])
    ru, ra, rf, rp = filas
    E.pon("", {f"H{fil(ru)}": inicio(u, 3), f"H{fil(ra)}": a, f"H{fil(rf)}": f})
    E.final[f"H{fil(rp)}"] = round(f / a - 1, 6)
    if d:
        E.prohibidos[f"H{fil(ra)}"] = [d]


def s_servicio(c, D, E):
    """Ampliación marginal del servicio."""
    x = c.AMS
    texto(D, E, "Sustento de la ampliación marginal del servicio", 137, x["sustento"])
    con, pob = (145, 146, 147), (150, 151)
    if x.get("conexiones"):
        a, p, q = x["conexiones"]
        D.p(f"Usuarios atendidos actualmente: {num(a)}. Potenciales usuarios que no están siendo atendidos: {num(p)}. Consumo estimado por conexión domiciliaria: {q}.")
        E.pon("", {f"H{fil(145)}": a, f"H{fil(146)}": p, f"H{fil(147)}": cont(q)})
        E.vacias += [f"H{fil(k)}" for k in pob]
    else:
        a, p = x["poblacion"]
        D.p(f"La unidad productora se diseñó para una población de {num(a)} habitantes; hoy viven {num(p)} en su área de atención.")
        E.pon("", {f"H{fil(150)}": a, f"H{fil(151)}": p})
        E.vacias += [f"H{fil(k)}" for k in con]
    _capacidad(D, E, x["capacidad"], (155, 157, 159, 161), "con la IOARR")


def s_edificacion(c, D, E):
    texto(D, E, "Sustento de la necesidad de la obra complementaria", 168, c.AME[0])
    texto(D, E, "Características de la obra complementaria", 175, c.AME[1])


def s_reposicion(c, D, E):
    x = c.REPOSICION
    texto(D, E, "Sustento de la reposición", 183, x["sustento"])
    D.t("Activos a adquirir", ["Activo", "Descripción técnica"], [list(a) for a in x["activos"]])
    E.tabla("", B.REP, B.REP + B.REPUESTOS - 1, "C E", [(inicio(a, 3), inicio(b, 5)) for a, b in x["activos"] if a not in x.get("fuera", ())])
    if x["otras"]:
        D.p(f"Otras inversiones necesarias: {x['otras']}")
        E.pon("", {f"C{fil(197)}": inicio(x["otras"], 5)})
    else:
        E.vacias.append(f"C{fil(197)}")
    M._datos(D, E, "del equipo, mobiliario o vehículo", x["datos"], "G", (205, 207, 209, 211, 213), "nuevo")


def s_rehabilita_obra(c, D, E):
    texto(D, E, "Sustento de la rehabilitación de la infraestructura", 220, c.REHAB_OBRA[0])
    texto(D, E, "Intervención en la infraestructura", 228, c.REHAB_OBRA[1])


def s_rehabilita_equipo(c, D, E):
    x = c.REHAB_EQUIPO
    D.h("Rehabilitación del equipo mayor")
    D.p(f"El valor de mercado del equipo es S/ {num(x['valor'])}.")
    E.pon("", {f"H{fil(236)}": x["valor"]})
    texto(D, E, "", 240, x["sustento"])
    texto(D, E, "La reparación mayor", 252, x["intervencion"])


def s_rehabilita_datos(c, D, E):
    M._datos(D, E, "de lo que se rehabilita", c.REHAB_DATOS, "H", (259, 261, 263, 265, 267), "después de rehabilitar")


def s_masiva(c, D, E):
    x = c.MASIVA
    texto(D, E, "Sustento de la inversión masiva", 272, x["sustento"])
    D.t("Activos a intervenir", ["Activo", "Descripción técnica"], [list(a) for a in x["activos"]])
    E.tabla("", B.MAS, B.MAS + B.ACTIVOS_MASIVA - 1, "C E", [(inicio(a, 3), inicio(b, 5)) for a, b in x["activos"]])


def s_lista_up(c, D, E):
    D.h("Unidades productoras a intervenir")
    D.t("", ["N°", "Código", "Unidad productora", "Coordenadas UTM", "Localización"], [[k + 1, *x] for k, x in enumerate(c.MASIVA["ups"])])
    E.tabla("", B.UP, B.UP + B.UPS - 1, "C D F I", [(a, cont(x.split(",")[0]), inicio(b, 5), cont(loc.split(",")[0])) for a, b, x, loc in c.MASIVA["ups"]])


def s_costos(c, D, E):
    D.h("Metas físicas, costo y plazo")
    f = lambda d: d.strftime("%d/%m/%Y")  # noqa: E731
    D.t("Costo de inversión por activo", ["Tipo de IOARR", "Acción", "Activo", "Tipo de factor de producción", "Unidad de medida", "Cantidad", "Costo de inversión (S/)", "Inicio", "Término"],
        [[a.tipo, a.nat, a.activo, a.factor, a.unidad, a.cantidad, a.costo, f(a.ini), f(a.fin)] for a in c.ACTIVOS])
    ff, gg = grupos(c)
    for xs, ini, tope in ((ff, B.F1, B.ACTIVOS), (gg, B.G2, B.SIMPLES)):
        E.tabla("", ini, ini + tope - 1, "C D E F G H I", [(a.tipo, inicio(a.nat, 2), inicio(a.activo, 4), a.factor, a.unidad, a.cantidad, a.costo) for a in xs])
    for k, a in enumerate(ff):
        E.pon("", {f"J{B.F1 + k}": a.ini, f"K{B.F1 + k}": a.fin})
    dos = bool(ff and gg)
    for xs, ap, q, ini, t, ctl in ((ff, c.APARTE[0], "de los activos con inversión mayor a 75 UIT" if dos else "", B.ET, B.TOTAL, "costo-total"), (gg, c.APARTE[1], "de los activos con inversión de hasta 75 UIT" if dos else "", B.ETG, B.TOTALG, "costo-simplificado")):
        if xs:
            tot = round(sum(a.costo for a in xs) + M._aparte(c, D, E, q, ap, ini, t), 2)
            E.final[f"I{t}"] = tot
            E.controles[ctl] = tot
        else:
            E.vacias += [f"I{ini + k}" for k in range(3)]
    if len(E.controles) == 1:
        D.p(f"El costo total de inversión es S/ {num(sum(E.controles.values()))}.")
    if c.CONTROL:
        D.p(f"Aparte del costo total de inversión se prevé el control concurrente, por S/ {num(c.CONTROL)}.")
        E.pon("", {f"I{B.CONTROL}": c.CONTROL})
    else:
        E.vacias.append(f"I{B.CONTROL}")
    for k, a in enumerate((*ff, *gg)):  # C.2 sale solo
        E.final[f"C{B.C2 + k}"] = "Sí" if a in ff else "No"


def s_cronograma(c, D, E):
    D.h("Cronograma de inversión")
    n = c.PLAZO
    ff, gg = grupos(c)
    cab = [f"Mes {k + 1}" for k in range(n)]
    D.p(f"La ejecución se inicia en {MESES[c.INICIO[0] - 1]} de {c.INICIO[1]} y dura {n} meses.")
    if ff:
        E.pon("", {f"E{fil(332)}": mes(*c.INICIO), f"E{fil(336)}": n})
    filas = []
    for a in c.ACTIVOS:
        v = reparto(a.costo, a.pesos(n))
        filas.append([a.activo, *[x or "" for x in v], a.costo])
        xs, ini, cols = (ff, B.F2, B.MES) if a in ff else (gg, B.G2, B.MESG)
        r = ini + xs.index(a)
        for q, x in zip(cols, v):
            E.pon("", {f"{q}{r}": x}) if x else E.vacias.append(f"{q}{r}")
    D.t("Programación financiera por activo (S/)", ["Activo", *cab, "Total"], filas)
    if ff and c.APARTE[0]:
        filas = []
        for k, (x, p) in enumerate(zip(c.APARTE[0], c.APARTE_PESOS)):
            if x:
                v = reparto(x, p(n))
                filas.append([APARTE[k], *[y or "" for y in v], x])
                for q, y in zip(B.MES, v):
                    E.pon("", {f"{q}{B.F2O + k}": y}) if y else E.vacias.append(f"{q}{B.F2O + k}")
        D.t("Programación financiera de otros costos (S/)", ["Concepto", *cab, "Total"], filas)


MODOS = ["administración directa", "administración indirecta, por contrata", "obras por impuestos (Ley 29230)"]


def s_gestion(c, D, E):
    D.h("Modalidad de ejecución y fuente de financiamiento")
    ff, gg = grupos(c)
    for xs, (m, fs), que, a, b in ((ff, c.GESTION[0] or (None, []), "mayor a 75 UIT", B.MOD, B.FTE), (gg, c.GESTION[1] or (None, []), "de hasta 75 UIT", B.MODG, B.FTEG)):
        si_m, si_f = ([m], fs) if xs else ([], [])
        for k in range(3):
            E.pon("", {f"F{a + k}": "X"}) if k in si_m else E.vacias.append(f"F{a + k}")
        for k in range(5):
            E.pon("", {f"F{b + k}": "X"}) if k in si_f else E.vacias.append(f"F{b + k}")
        if xs and ff and gg and c.GESTION[0] != c.GESTION[1]:
            D.p(f"Los activos con inversión {que} se ejecutarán por {MODOS[m]} y se financian con {' y '.join(M.FUENTES[k] for k in fs)}.")
    if not (ff and gg and c.GESTION[0] != c.GESTION[1]):
        m, fs = c.GESTION[0] if ff else c.GESTION[1]
        D.p(f"La inversión se ejecutará por {MODOS[m]}. Se financia con {' y '.join(M.FUENTES[k] for k in fs)}.")


# ================================================================== armar un caso
POR_DEFECTO = dict(CODIGO=None, FUERA_DE_PLAZO=None, UE=None, UP=None, UP_CODIGO=None, UBICACION=[], MANTIENE=(None, None, None), MASIVA=None, APARTE=(None, None), APARTE_PESOS=None, CONTROL=None, GESTION=(None, None),
                   CONFLICTOS={}, CORRIGE={}, PROHIBIDOS={}, SUBE={})


def armar(c, carpeta):
    for k, v in POR_DEFECTO.items():
        if not hasattr(c, k):
            setattr(c, k, v)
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
    # las partes de E que no son de esta inversión, y los datos que ningún documento trae, deben quedar vacíos
    usados = set(E.celdas) | set(E.vacias)
    sin = [f"C{fil(r)}" for r in B.TEXTOS] + [f"H{fil(r)}" for r in (123, 125, 127, 145, 150, 155, 157, 159, 236, 259, 261)] + [f"G{fil(r)}" for r in (205, 207, 211)] + [f"C{B.REP}", f"C{B.MAS}", f"F{B.UP}", f"F{B.UPN}", f"C{B.UBI}"]
    E.vacias += [x for x in sin if x not in usados]
    E.conflictos.update(c.CONFLICTOS)
    for k, v in c.CORRIGE.items():  # lo que cambia la fe de erratas
        assert k in E.celdas, k
        E.celdas[k] = v
    for k, v in c.SUBE.items():
        E.final[k] = round(E.final[k] + v, 2)
    E.prohibidos.update(c.PROHIBIDOS)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: ioarr-7d. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/ioarr-7d/{carpeta.name}\n", encoding="utf-8")
    return E
