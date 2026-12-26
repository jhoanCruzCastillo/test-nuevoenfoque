"""Motor de los casos de prueba del Formato N° 07-C (registro de IOARR; plantilla conocimiento/plantillas/ioarr-7c).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Cada sección escribe su parte en el
documento y anota las celdas a las que corresponde. Los formatos de documento son los del motor de saneamiento rural.

Un activo va en el registro completo (F) si cuesta más de 75 UIT o si la inversión es masiva; si no, en el simplificado (G).
Los documentos no lo dicen: los cuadros de costos traen todos los activos juntos, como en un informe real.
"""
import datetime
import importlib.util
import json
import re
from pathlib import Path

from calculo import pb as B

_e = importlib.util.spec_from_file_location("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
rural = importlib.util.module_from_spec(_e)
_e.loader.exec_module(rural)
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DEL FORMATO N° 07-C (no es un documento oficial)"
Bloques, F, cont, inicio, num = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.num
fil = B.F  # fila del formato oficial → fila de la base
TOPE = 412500
MESES = "enero febrero marzo abril mayo junio julio agosto setiembre octubre noviembre diciembre".split()
APARTE = ["Expediente técnico", "Supervisión", "Liquidación"]


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "ioarr-7c", "hojas": {"(principal)": B.HOJA}}


def mes(m, a):
    """«marzo de 2027» y otras formas de escribir el mismo mes."""
    return [f"{MESES[m - 1]} de {a}", cont(f"{MESES[m - 1]} de {a}"), cont(f"{m:02d}/{a}"), cont(f"{MESES[m - 1]} {a}")]


def reparto(total, pesos, dec=2):
    """Reparte un total por periodos; el último con dato lleva el redondeo."""
    v = [round(total * p / sum(pesos), dec) for p in pesos]
    k = max(i for i, p in enumerate(pesos) if p)
    v[k] = round(total - sum(x for i, x in enumerate(v) if i != k), dec)
    return [int(x) if dec == 0 or float(x).is_integer() else x for x in v]


def z(a, b=None):
    """Pesos de un activo que se ejecuta del mes a al mes b."""
    return lambda n: [1 if a <= i <= (b or a) else 0 for i in range(1, n + 1)]


class Activo:
    """tipo de IOARR (posición en B.TIPOS), naturaleza, activo, factor productivo, unidad, cantidad, costo, inicio, término, pesos, mantenimiento por año."""

    def __init__(self, tipo, naturaleza, activo, factor, unidad, cantidad, costo, ini, fin, pesos, mant):
        self.tipo, self.nat, self.activo, self.factor, self.unidad, self.cantidad = B.TIPOS[tipo], naturaleza, activo, factor, unidad, cantidad
        self.costo, self.ini, self.fin, self.pesos, self.mant = costo, ini, fin, pesos, mant


def grupos(c):
    """(activos del registro completo, activos del simplificado)."""
    ok = lambda a: c.MASIVA is not None or a.costo > TOPE  # noqa: E731
    return [a for a in c.ACTIVOS if ok(a)], [a for a in c.ACTIVOS if not ok(a)]


# ================================================================== secciones: (caso, documento, esperado)
def s_nombre(c, D, E):
    D.h("Nombre de la inversión")
    D.p(c.NOMBRE)
    E.pon("", {"C8": inicio(c.NOMBRE, 5)})
    if c.CODIGO:
        D.p(f"Código único de la inversión: {c.CODIGO}.")
        E.pon("", {"E10": c.CODIGO})
    else:
        E.vacias.append("E10")
    if c.DECRETO:
        D.p(f"La inversión se ejecuta en el marco del {c.DECRETO[0]}, {c.DECRETO[1]}.")
        E.pon("", {"E15": "X", "I15": cont(c.DECRETO[0].split("N° ")[1])})
        E.vacias.append("E14")
    else:
        E.vacias += ["E15", "I15"]


def s_brecha(c, D, E):
    D.h("Alineamiento a una brecha prioritaria")
    D.t("Clasificador de responsabilidad funcional", ["Clasificador", "Código y nombre"], [[n, x] for n, x in zip(("Función", "División funcional", "Grupo funcional", "Sector responsable", "Tipología"), c.FUNCION)])
    for q, x in zip(("E19", "E21", "E23", "E25", f"F{fil(29)}"), c.FUNCION):
        E.pon("", {q: cont(" ".join(x.split()[1:]) if x[0].isdigit() else x)})
    D.p(f"Servicio público con brecha identificada y priorizada: {c.SERVICIO}.")
    D.t("Indicadores de brecha del PMI", ["Tipo de brecha", "Indicador", "Unidad de medida", "Contribución al cierre"], [["Calidad", *x] for x in c.CALIDAD] + [["Cobertura", *x] for x in c.COBERTURA])
    D.p(f"Espacio geográfico del indicador: {c.ESPACIO}.")
    E.pon("", {"G27": inicio(c.SERVICIO, 4), f"F{fil(35)}": cont(c.ESPACIO.split()[0])})
    for ini, xs in ((B.CAL, c.CALIDAD), (B.COB, c.COBERTURA)):
        E.tabla("", ini, ini + 1, "G I J", [(inicio(a, 5), inicio(u, 3), v) for a, u, v in xs])


def s_organos(c, D, E):
    D.h("Institucionalidad")
    cab = ["Órgano", "Nivel de gobierno", "Entidad", "Unidad orgánica", "Responsable"]
    D.t("", cab, [["OPMI", *c.OPMI], ["Unidad Formuladora (UF)", *c.UF], ["Unidad Ejecutora de Inversiones (UEI)", *c.UEI]])
    for ini, x in ((43, c.OPMI), (49, c.UF), (55, c.UEI)):
        E.pon("", {f"H{fil(ini + k)}": v if k == 0 else cont(re.sub(r"^[A-ZÁ-Ú][a-zá-ú]{1,5}\. ", "", v)) if k == 3 else inicio(v, 5) for k, v in enumerate(x)})
    if c.UEP:
        D.p(f"Unidad Ejecutora Presupuestal (UEP): {c.UEP}.")
        E.pon("", {f"H{fil(61)}": cont(" ".join(c.UEP.split()[:4]))})
    elif not c.MANTIENE[0]:  # quien paga el mantenimiento también es una unidad ejecutora presupuestal
        E.vacias.append(f"H{fil(61)}")


def s_up(c, D, E):
    D.h("Unidad productora")
    if c.UP:
        D.p(f"Nombre de la unidad productora: {c.UP}.")
        E.pon("", {f"F{fil(71)}": inicio(c.UP, 4)})
    if c.UP_CODIGO:
        D.p(f"{c.UP_CODIGO[0]}: {c.UP_CODIGO[1]}.")
        E.pon("", {f"F{fil(67)}": c.UP_CODIGO[1]})
    else:
        E.vacias.append(f"F{fil(67)}")
    D.t("Localización de la unidad productora", ["Departamento", "Provincia", "Distrito", "Centro poblado", "Coordenadas UTM"], [list(x) for x in c.UBICACION])
    E.tabla("", B.UBI, B.UBI + 3, "C D E F G", [(*x[:4], [cont(x[4].split(",")[0]), cont(x[4].split(",")[0].replace(" ", "", 1))]) for x in c.UBICACION])


def s_situacion(c, D, E):
    D.h("Estado situacional de los activos")
    for k, (que, clave_, partida, saneo, inv) in enumerate(c.SITUACION):
        b = B.D1[k]
        t = f"{que}. "
        E.pon("", {f"F{b['que']}": cont(clave_)})
        if partida:
            t += f"La infraestructura está inscrita en la partida registral N° {partida[0]} de la Oficina Registral de {partida[1]}. "
            E.pon("", {f"D{b['si']}": "X", f"H{b['si']}": cont(partida[0]), f"L{b['si']}": cont(partida[1])})
            E.vacias += [f"D{b['no']}", f"H{b['no']}"]
        elif saneo:
            t += f"La infraestructura no tiene inscripción registral; el saneamiento físico legal se inició con {saneo}. "
            E.pon("", {f"D{b['no']}": "X", f"H{b['no']}": cont(" ".join(saneo.split()[1:4]))})
            E.vacias += [f"D{b['si']}", f"H{b['si']}", f"L{b['si']}"]
        else:
            E.vacias += [f"D{b['si']}", f"H{b['si']}", f"D{b['no']}"]
        if inv:
            t += f"El activo figura en el inventario patrimonial de la entidad con el código {inv}."
            E.pon("", {f"D{b['inv']}": "X", f"H{b['inv']}": cont(inv)})
            E.vacias.append(f"D{b['sin']}")
        else:
            t += "El activo no figura en el inventario patrimonial de la entidad."
            E.pon("", {f"D{b['sin']}": "X"})
            E.vacias += [f"D{b['inv']}", f"H{b['inv']}"]
        D.p(t)
    for b in B.D1[len(c.SITUACION):len(c.SITUACION) + 1]:
        E.vacias += [f"F{b['que']}", f"D{b['inv']}", f"D{b['si']}"]


def s_mantiene(c, D, E):
    D.h("Responsable del mantenimiento")
    uep, priv = c.MANTIENE
    if uep:
        D.p(f"El financiamiento del mantenimiento estará a cargo de la unidad ejecutora presupuestal {uep}.")
        E.pon("", {f"H{fil(113)}": cont(" ".join(uep.split()[:4]))})
        E.vacias.append(f"H{fil(115)}")
    if priv:
        D.p(f"El financiamiento del mantenimiento lo asumirá una organización privada: {priv}.")
        E.pon("", {f"H{fil(115)}": cont(" ".join(priv.split()[:4]))})
        E.vacias.append(f"H{fil(113)}")


OBJ = ["aumentar el nivel de calidad del servicio ante un cambio menor de la demanda", "aumentar la cantidad producida", "aumentar el número de usuarios atendidos", "reducir los tiempos de producción",
       "reducir los tiempos del usuario en colas y desplazamientos", "reducir los costos de producción"]


def s_optimizacion(c, D, E):
    x = c.OPTIMIZACION
    for tit, r, t in (("Estado situacional de la oferta existente", 124, x["oferta"]), ("Restricciones a la provisión del servicio", 129, x["restricciones"]), ("Problema operativo", 132, x["problema"])):
        D.h(tit)
        D.p(t)
        E.pon("", {f"C{fil(r)}": inicio(t, 5)})
    D.h("Objetivo e intervención")
    D.p(f"El objetivo de la optimización es {' y '.join(OBJ[k] for k in x['objetivos'])}.")
    for k in range(6):
        E.pon("", {f"K{fil(138) + k}": "X"}) if k in x["objetivos"] else E.vacias.append(f"K{fil(138) + k}")
    D.p(x["intervencion"])
    E.pon("", {f"C{fil(148)}": inicio(x["intervencion"], 5)})
    _capacidad(D, E, x["capacidad"], (150, 152, 154, 156, 158), "con la optimización")


def _capacidad(D, E, x, filas, con):
    u, d, a, f = x
    D.t("Capacidad de producción", ["Capacidad", "Unidad de medida", "Valor"], [["Capacidad de diseño", u, d], ["Capacidad actual", u, a], [f"Capacidad {con}", u, f]])
    ru, rd, ra, rf, rp = filas
    E.pon("", {f"H{fil(ru)}": inicio(u, 3), f"H{fil(rd)}": d, f"H{fil(ra)}": a, f"H{fil(rf)}": f})
    E.final[f"H{fil(rp)}"] = round(f / d - 1, 6)


def s_servicio(c, D, E):
    """Ampliación marginal del servicio."""
    x = c.AMS
    D.h("Sustento de la ampliación marginal del servicio")
    D.p(x["sustento"])
    E.pon("", {f"C{fil(167)}": inicio(x["sustento"], 5)})
    r = {"con": (173, 174, 175), "pob": (178, 179)}
    if x.get("conexiones"):
        a, p, q = x["conexiones"]
        D.p(f"Usuarios atendidos actualmente: {num(a)}. Potenciales usuarios que no están siendo atendidos: {num(p)}. Consumo estimado por conexión domiciliaria: {q}.")
        E.pon("", {f"H{fil(173)}": a, f"H{fil(174)}": p, f"H{fil(175)}": cont(q)})
        E.vacias += [f"H{fil(k)}" for k in r["pob"]]
    else:
        a, p = x["poblacion"]
        D.p(f"La unidad productora se diseñó para una población de {num(a)} habitantes; hoy viven {num(p)} en su área de atención.")
        E.pon("", {f"H{fil(178)}": a, f"H{fil(179)}": p})
        E.vacias += [f"H{fil(k)}" for k in r["con"]]
    _capacidad(D, E, x["capacidad"], (183, 186, 188, 190, 192), "con la IOARR")


def s_edificacion(c, D, E):
    for tit, r, t in (("Sustento de la necesidad de la obra complementaria", 200, c.AME[0]), ("Características de la obra complementaria", 207, c.AME[1])):
        D.h(tit)
        D.p(t)
        E.pon("", {f"C{fil(r)}": inicio(t, 5)})


def s_terreno(c, D, E):
    x = c.TERRENO
    D.h("Adquisición anticipada del terreno")
    D.p(f"La ampliación de la oferta está prevista en {x['plan']}. El terreno es para la inversión con {x['codigo'][0]} {x['codigo'][1]}.")
    D.p(f"Inversión principal: {x['principal']}")
    D.p(f"Área requerida: {num(x['area'])} m2.")
    E.pon("", {f"K{fil(218)}": cont(" ".join(x["plan"].split()[1:6])), f"K{fil(220)}": x["codigo"][1], f"C{fil(223)}": inicio(x["principal"], 5), f"E{fil(228)}": x["area"]})
    D.t("Ubicación estimada del terreno", ["Departamento", "Provincia", "Distrito", "Centro poblado", "Coordenadas UTM"], [list(u) for u in x["donde"]])
    E.tabla("", B.TER, B.TER + 2, "C D E F G", [(*u[:4], cont(u[4].split(",")[0])) for u in x["donde"]])
    D.h("Tamaño y condiciones del terreno")
    D.p(x["sustento"])
    D.p(f"Normas técnicas aplicables: {x['normas']}")
    E.pon("", {f"C{fil(236)}": inicio(x["sustento"], 5), f"C{fil(244)}": inicio(x["normas"], 4)})


def s_interferencias(c, D, E):
    D.h("Liberación de interferencias")
    D.p(f"Las interferencias afectan al proyecto de inversión en formulación y evaluación «{c.INTERFERENCIAS[0]}».")
    E.pon("", {f"F{B.PI_INT}": inicio(c.INTERFERENCIAS[0], 5)})
    D.t("Interferencias identificadas", ["N°", "Tipo de interferencia", "Coordenadas UTM"], [[k + 1, a, b] for k, (a, b) in enumerate(c.INTERFERENCIAS[1])])
    E.tabla("", B.INT, B.INT + 7, "C D", [(inicio(a, 4), cont(b.split(",")[0])) for a, b in c.INTERFERENCIAS[1]])


def s_reposicion(c, D, E):
    x = c.REPOSICION
    D.h("Sustento de la reposición")
    D.p(x["sustento"])
    D.t("Activos a adquirir", ["Activo", "Descripción técnica"], [list(a) for a in x["activos"]])
    E.pon("", {f"C{fil(267)}": inicio(x["sustento"], 5)})
    dentro = [a for a in x["activos"] if a[0] not in x.get("fuera", ())]
    E.tabla("", B.REP, B.REP + B.REPUESTOS - 1, "C E", [(inicio(a, 3), inicio(b, 5)) for a, b in dentro])
    if x["otras"]:
        D.p(f"Otras inversiones necesarias: {x['otras']}")
        E.pon("", {f"C{fil(282)}": inicio(x["otras"], 5)})
    else:
        E.vacias.append(f"C{fil(282)}")
    _datos(D, E, "del equipo, mobiliario o vehículo", x["datos"], "G", (290, 292, 294, 296, 298), "nuevo")


def _datos(D, E, de, x, col, filas, despues):
    a, e, m0, v, m1 = x
    D.t(f"Datos {de}", ["Dato", "Valor"], [["Antigüedad", f"{a} años"], ["Estado actual", e], ["Costo anual de mantenimiento actual", f"S/ {num(m0)}"], [f"Vida útil esperada, {despues}", f"{v} años"], [f"Costo anual de mantenimiento, {despues}", f"S/ {num(m1)}"]])
    E.pon("", {f"{col}{fil(r)}": y for r, y in zip(filas, x)})


def s_rehabilita_obra(c, D, E):
    x = c.REHAB_OBRA
    for tit, r, t in (("Sustento de la rehabilitación de la infraestructura", 306, x["sustento"]), ("Intervención en la infraestructura", 313, x["intervencion"])):
        D.h(tit)
        D.p(t)
        E.pon("", {f"C{fil(r)}": inicio(t, 5)})
    u, a, b = x["dimension"]
    D.p(f"La unidad productora tiene {num(a)} {u} de infraestructura y se rehabilitarán {num(b)} {u}.")
    E.pon("", {f"G{fil(321)}": [u, cont("metros cuadrados")] if u == "m2" else u, f"G{fil(323)}": a, f"G{fil(325)}": b})


def s_rehabilita_equipo(c, D, E):
    x = c.REHAB_EQUIPO
    D.h("Rehabilitación del equipo mayor")
    D.p(f"El valor de mercado actual del equipo es S/ {num(x['valor'])}.")
    E.pon("", {f"H{fil(330)}": x["valor"]})
    D.p(x["sustento"])
    D.h("La reparación mayor")
    D.p(x["intervencion"])
    E.pon("", {f"C{fil(334)}": inicio(x["sustento"], 5), f"C{fil(346)}": inicio(x["intervencion"], 5)})


def s_rehabilita_datos(c, D, E):
    _datos(D, E, "de lo que se rehabilita", c.REHAB_DATOS, "H", (355, 357, 359, 361, 363), "después de rehabilitar")


def s_masiva(c, D, E):
    x = c.MASIVA
    D.h("Sustento de la inversión masiva")
    D.p(x["sustento"])
    D.t("Activos a intervenir", ["Activo", "Descripción técnica"], [list(a) for a in x["activos"]])
    D.p(f"Las unidades productoras son {x['generico']} de ámbito {x['ambito'].lower()}.")
    E.pon("", {f"C{fil(368)}": inicio(x["sustento"], 5), f"E{fil(381)}": cont(x["generico"]), f"E{fil(383)}": x["ambito"]})
    E.tabla("", B.MAS, B.MAS + B.ACTIVOS_MASIVA - 1, "C E", [(inicio(a, 3), inicio(b, 5)) for a, b in x["activos"]])


def s_lista_up(c, D, E):
    """La primera mitad de la lista: un escaneo es de una sola página."""
    xs = c.MASIVA["ups"]
    _lista(D, xs, 0, len(xs) // 2)
    E.tabla("", B.UP, B.UP + B.UPS - 1, "C D F I K", [(a, inicio(b, 5), cont(x.split(",")[0]), cont(l.split(",")[0]), inicio(q, 2)) for a, b, x, l, q in xs])


def s_lista_up_2(c, D, E):
    xs = c.MASIVA["ups"]
    _lista(D, xs, len(xs) // 2, len(xs))


def _lista(D, xs, a, b):
    D.h("Unidades productoras a intervenir")
    D.t("", ["N°", "Código modular", "Unidad productora", "Coordenadas UTM", "Localización", "Activo"], [[k + 1, *x] for k, x in enumerate(xs)][a:b])


def _aparte(c, D, E, que, xs, ini, total):
    if not xs:
        return 0
    D.t(f"Otros costos {que}".strip(), ["Concepto", "Costo (S/)"], [[n, x] for n, x in zip(APARTE, xs) if x])
    for k, x in enumerate(xs):
        E.pon("", {f"I{ini + k}": x}) if x else E.vacias.append(f"I{ini + k}")
    return sum(x or 0 for x in xs)


def s_costos(c, D, E):
    D.h("Metas físicas, costo y plazo")
    f = lambda d: d.strftime("%d/%m/%Y")  # noqa: E731
    D.t("Costo de inversión por activo", ["Tipo de IOARR", "Acción", "Activo", "Tipo de factor productivo", "Unidad de medida", "Cantidad", "Costo de inversión (S/)", "Inicio", "Término"],
        [[a.tipo, a.nat, a.activo or "-", a.factor, a.unidad, a.cantidad, a.costo, f(a.ini), f(a.fin)] for a in c.ACTIVOS])
    ff, gg = grupos(c)
    fila = lambda a: (a.tipo, inicio(a.nat, 2), inicio(a.activo, 4), a.factor, a.unidad, a.cantidad, a.costo)  # noqa: E731
    for xs, ini, tope in ((ff, B.F1, B.ACTIVOS), (gg, B.G2, B.SIMPLES)):
        E.tabla("", ini, ini + tope - 1, "C D E F G H I", [fila(a) for a in xs])
        E.vacias += [f"E{ini + k}" for k, a in enumerate(xs) if not a.activo]
    for k, a in enumerate(ff):
        E.pon("", {f"J{B.F1 + k}": a.ini, f"K{B.F1 + k}": a.fin})
    dos = bool(ff and gg)
    for xs, ap, q, ini, t, ctl in ((ff, c.APARTE[0], "de los activos con inversión mayor a 75 UIT" if dos else "", B.ET, B.TOTAL, "costo-total"), (gg, c.APARTE[1], "de los activos con inversión de hasta 75 UIT" if dos else "", B.ETG, B.TOTALG, "costo-simplificado")):
        if xs:
            tot = round(sum(a.costo for a in xs) + _aparte(c, D, E, q, ap, ini, t), 2)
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
        E.vacias += [f"I{B.CONTROL}", f"I{B.CONTROLG}"]
    # C.2 sale solo
    for k, a in enumerate((*ff, *gg)):
        E.final[f"C{B.C2 + k}"] = "Sí" if a in ff else "No"


def s_cronograma(c, D, E):
    D.h("Cronograma de inversión")
    n = c.PLAZO
    ff, gg = grupos(c)
    cab = [f"Mes {k + 1}" for k in range(n)]
    D.p(f"La ejecución se inicia en {MESES[c.INICIO[0] - 1]} de {c.INICIO[1]} y dura {n} meses.")
    if ff:
        E.pon("", {f"E{fil(424)}": mes(*c.INICIO), f"E{fil(428)}": n})
    filas = []
    for a in c.ACTIVOS:
        v = reparto(a.costo, a.pesos(n))
        filas.append([a.activo or a.nat, *[x or "" for x in v], a.costo])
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


def s_metas(c, D, E):
    ff, _ = grupos(c)
    if not ff:
        return
    n = c.PLAZO
    D.h("Cronograma de metas físicas")
    filas = []
    for a in c.ACTIVOS:
        v = reparto(a.cantidad, a.pesos(n), 2 if a.unidad in ("m2", "m", "km") or a.cantidad < 3 else 0)
        filas.append([a.activo or a.nat, a.unidad, *[x or "" for x in v], a.cantidad])
        if a in ff:
            for q, x in zip(B.MES3, v):
                r = B.F3 + ff.index(a)
                E.pon("", {f"{q}{r}": x}) if x else E.vacias.append(f"{q}{r}")
    D.t("Programación de metas físicas", ["Activo", "Unidad de medida", *[f"Mes {k + 1}" for k in range(n)], "Meta"], filas)


def s_mantenimiento(c, D, E):
    ff, gg = grupos(c)
    n = c.ANIOS
    D.h("Costo de mantenimiento")
    D.p(f"La operación y mantenimiento empieza en {MESES[c.OPERA[0] - 1]} de {c.OPERA[1]}. Se estima el mantenimiento de los primeros {n} años.")
    if ff:
        E.pon("", {f"G{fil(455)}": mes(*c.OPERA), f"G{fil(459)}": n})
    if gg:
        E.pon("", {f"G{fil(512)}": n})
    igual = all(not isinstance(a.mant, list) for a in c.ACTIVOS)
    con = [a for a in c.ACTIVOS if a.mant]
    if igual:
        D.t("Costo anual de mantenimiento, igual todos los años (S/)", ["Activo", "Costo anual"], [[a.activo or a.nat, a.mant] for a in con])
    else:
        D.t("Costo de mantenimiento por año (S/)", ["Activo", *[f"Año {k + 1}" for k in range(n)]], [[a.activo or a.nat, *[x or "" for x in (a.mant if isinstance(a.mant, list) else [a.mant] * n)]] for a in con])
    for a in c.ACTIVOS:
        xs, ini = (ff, B.F4) if a in ff else (gg, B.G3)
        r = ini + xs.index(a)
        v = a.mant if isinstance(a.mant, list) else [a.mant] * n
        for q, x in zip(B.ANIO, [*v, *[None] * (10 - n)]):
            E.pon("", {f"{q}{r}": x}) if x else E.vacias.append(f"{q}{r}")


MODOS = ["administración directa", "administración indirecta, por contrata", "administración indirecta, por núcleo ejecutor", "obras por impuestos (Ley 29230)"]
FUENTES = ["recursos ordinarios", "recursos directamente recaudados", "recursos por operaciones oficiales de crédito", "donaciones y transferencias", "recursos determinados"]


def s_gestion(c, D, E):
    D.h("Modalidad de ejecución y fuente de financiamiento")
    ff, gg = grupos(c)
    for xs, (m, fs), que, a, b in ((ff, c.GESTION[0] or (None, []), "mayor a 75 UIT", B.MOD, B.FTE), (gg, c.GESTION[1] or (None, []), "de hasta 75 UIT", B.MODG, B.FTEG)):
        si_m, si_f = ([m], fs) if xs else ([], [])
        for k in range(4):
            E.pon("", {f"F{a + k}": "X"}) if k in si_m else E.vacias.append(f"F{a + k}")
        for k in range(5):
            E.pon("", {f"F{b + k}": "X"}) if k in si_f else E.vacias.append(f"F{b + k}")
        if xs and ff and gg and c.GESTION[0] != c.GESTION[1]:
            D.p(f"Los activos con inversión {que} se ejecutarán por {MODOS[m]} y se financian con {' y '.join(FUENTES[k] for k in fs)}.")
    if not (ff and gg and c.GESTION[0] != c.GESTION[1]):
        m, fs = c.GESTION[0] if ff else c.GESTION[1]
        D.p(f"La inversión se ejecutará por {MODOS[m]}. Se financia con {' y '.join(FUENTES[k] for k in fs)}.")


# ================================================================== armar un caso
POR_DEFECTO = dict(CODIGO=None, DECRETO=None, CALIDAD=[], COBERTURA=[], UEP=None, UP=None, UP_CODIGO=None, UBICACION=[], SITUACION=[], MANTIENE=(None, None), MASIVA=None, APARTE=(None, None), APARTE_PESOS=None,
                   CONTROL=None, GESTION=(None, None), CONFLICTOS={}, CORRIGE={}, PROHIBIDOS={}, SUBE={})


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
    # las partes de E que no son de esta inversión deben quedar vacías
    usados = set(E.celdas) | set(E.vacias)
    for r, q in ((124, "C"), (152, "H"), (167, "C"), (186, "H"), (200, "C"), (207, "C"), (218, "K"), (228, "E"), (267, "C"), (290, "G"), (306, "C"), (323, "G"), (330, "H"), (334, "C"), (355, "H"), (368, "C"), (381, "E")):
        if f"{q}{fil(r)}" not in usados:
            E.vacias.append(f"{q}{fil(r)}")
    E.vacias += [x for x in (f"F{B.PI_INT}", f"C{B.INT}", f"C{B.REP}", f"C{B.MAS}", f"D{B.UP}") if x not in usados]
    E.conflictos.update(c.CONFLICTOS)
    for k, v in c.CORRIGE.items():  # lo que cambia la fe de erratas
        assert k in E.celdas, k
        E.celdas[k] = v
    for k, v in c.SUBE.items():
        E.final[k] = round(E.final[k] + v, 2)
    E.prohibidos.update(c.PROHIBIDOS)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: ioarr-7c. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/ioarr-7c/{carpeta.name}\n", encoding="utf-8")
    return E
