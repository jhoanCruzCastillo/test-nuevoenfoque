"""Motor de los casos de prueba del Formato N° 07-E (IOARR por peligro inminente u ocurrencia de desastres; plantilla
conocimiento/plantillas/ioarr-7e).

Reutiliza las ayudas del motor del Formato N° 07-C (../ioarr-7c/motor_casos.py), cargado con las filas de este formato. Las
secciones van aquí: son pocas y ninguna es igual, porque este formato no separa los activos por su monto.
"""
import importlib.util
import json
from pathlib import Path

from calculo import pb as B

_e = importlib.util.spec_from_file_location("motor_7c", Path(__file__).resolve().parents[1] / "ioarr-7c" / "motor_casos.py")
M = importlib.util.module_from_spec(_e)
_e.loader.exec_module(M)  # su «from calculo import pb» toma el calculo.py de esta carpeta
assert M.B is B
AVISO = M.AVISO = M.rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DEL FORMATO N° 07-E (no es un documento oficial)"
Bloques, cont, inicio, num, fil, z, reparto = M.Bloques, M.cont, M.inicio, M.num, M.fil, M.z, M.reparto
MESES, APARTE = M.MESES, M.APARTE


class Esperado(M.rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "ioarr-7e", "hojas": {"(principal)": B.HOJA}}


class Activo:
    """tipo de IOARR (posición en B.TIPOS), acción, activo, factor productivo, unidad, cantidad, costo, pesos por mes."""

    def __init__(self, tipo, accion, activo, factor, unidad, cantidad, costo, pesos):
        self.tipo, self.accion, self.activo, self.factor, self.unidad, self.cantidad, self.costo, self.pesos = B.TIPOS[tipo], accion, activo, factor, unidad, cantidad, costo, pesos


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


def s_emergencia(c, D, E):
    ds, prorroga, por = c.DECRETO
    D.h("Declaratoria de estado de emergencia")
    D.p(f"Con el Decreto Supremo N° {ds} se declaró el estado de emergencia {por}, por 60 días calendario." + (f" El plazo fue prorrogado con el Decreto Supremo N° {prorroga}." if prorroga else ""))
    E.pon("", {"E12": cont(ds)})
    if c.SINPAD:
        D.p(f"Código SINPAD de la emergencia: {c.SINPAD}.")
        E.prohibidos["E10"] = [c.SINPAD]
        E.prohibidos[f"F{fil(55)}"] = [c.SINPAD]
    if c.FUERA_DE_PLAZO:
        D.h("Registro posterior al plazo de la emergencia")
        D.p(c.FUERA_DE_PLAZO)
        E.pon("", {f"F{B.FUERA}": inicio(c.FUERA_DE_PLAZO, 5)})
    else:
        E.vacias.append(f"F{B.FUERA}")


def s_funcion(c, D, E):
    D.h("Responsabilidad funcional")
    D.t("Clasificador de responsabilidad funcional", ["Clasificador", "Código y nombre"], [[n, x] for n, x in zip(("Función", "División funcional", "Grupo funcional", "Sector responsable"), c.FUNCION)])
    for r, x in zip((17, 19, 21, 23), c.FUNCION):
        E.pon("", {f"E{fil(r)}": cont(" ".join(x.split()[1:]) if x[0].isdigit() else x)})


def s_organos(c, D, E):
    D.h("Institucionalidad")
    D.t("", ["Órgano", "Nivel de gobierno", "Entidad", "Unidad orgánica", "Responsable"], [["OPMI", *c.OPMI], ["Unidad Formuladora (UF)", *c.UF], ["Unidad Ejecutora de Inversiones (UEI)", *c.UEI]])
    for ini, x in ((28, c.OPMI), (34, c.UF), (40, c.UEI)):
        E.pon("", {f"H{fil(ini + k)}": v if k == 0 else cont(" ".join(v.split()[-3:])) if k == 3 else inicio(v, 5) for k, v in enumerate(x)})
    if c.UEP:
        D.p(f"Unidad Ejecutora Presupuestal (UEP): {c.UEP}.")
        E.pon("", {f"H{fil(46)}": cont(" ".join(c.UEP.split()[:4]))})
    else:
        E.vacias.append(f"H{fil(46)}")


def s_mantiene(c, D, E):
    D.h("Operación y mantenimiento")
    D.p(f"La operación y el mantenimiento de los activos estarán a cargo de {c.MANTIENE[0]}{c.MANTIENE[1]}.")
    E.pon("", {f"H{fil(49)}": cont(c.MANTIENE[0].split(" ", 1)[1] if c.MANTIENE[0].split()[0] in ("la", "el") else c.MANTIENE[0])})


def s_up(c, D, E):
    D.h("Unidad productora")
    D.p(f"Nombre de la unidad productora: {c.UP}.")
    E.pon("", {f"F{B.UPN}": inicio(c.UP, 4)})
    if c.UP_CODIGO:
        D.p(f"{c.UP_CODIGO[0]}: {c.UP_CODIGO[1]}.")
        E.pon("", {f"F{fil(55)}": c.UP_CODIGO[1]})
    else:
        E.vacias.append(f"F{fil(55)}")
    D.t("Localización de la unidad productora", ["Departamento", "Provincia", "Distrito", "Centro poblado", "Coordenadas UTM"], [list(x) for x in c.UBICACION])
    E.tabla("", B.UBI, B.UBI + 3, "C D E F G", [(*x[:4], [cont(x[4].split(",")[0]), cont(x[4].split(",")[0].replace(" ", "", 1))]) for x in c.UBICACION])


def s_situacion(c, D, E):
    """La situación va en un texto o en varias partes con su título («antes», «después», «otros peligros»); en la ficha es una sola celda."""
    for tit, t in c.SITUACION:
        D.h(tit)
        D.p(t)
    E.pon("", {f"C{B.SITUACION}": inicio(c.SITUACION[0][1], 5)})


def s_solucion(c, D, E):
    D.h("Características de la solución planteada")
    D.p(c.SOLUCION)
    E.pon("", {f"C{B.SOLUCION}": inicio(c.SOLUCION, 5)})


def s_costos(c, D, E):
    D.h("Metas físicas y costo")
    D.t("Costo de inversión por activo", ["Tipo de IOARR", "Acción", "Activo", "Tipo de factor productivo", "Unidad de medida", "Cantidad", "Costo de inversión (S/)"],
        [[c.TIPO_EN_DOC.get(a.tipo, a.tipo), a.accion, a.activo, c.FACTOR_EN_DOC.get(a.factor, a.factor), a.unidad, a.cantidad, a.costo] for a in c.ACTIVOS])
    E.tabla("", B.D2, B.D2 + B.ACTIVOS - 1, "C D E F G H I", [(a.tipo, inicio(a.accion, 2), inicio(a.activo, 4), a.factor, a.unidad, a.cantidad, a.costo) for a in c.ACTIVOS])
    tot = round(sum(a.costo for a in c.ACTIVOS) + M._aparte(c, D, E, "", c.APARTE, B.ET, B.TOTAL), 2)
    E.final[f"I{B.TOTAL}"] = E.controles["costo-total"] = tot
    D.p(f"El costo total de inversión es S/ {num(tot)}.")
    if c.CONTROL:
        D.p(f"Aparte del costo total de inversión se prevé el control concurrente, por S/ {num(c.CONTROL)}.")
        E.pon("", {f"I{B.CONTROL}": c.CONTROL})
    else:
        E.vacias.append(f"I{B.CONTROL}")


def _serie(E, cols, r, v):
    for q, x in zip(cols, v):
        E.pon("", {f"{q}{r}": x}) if x else E.vacias.append(f"{q}{r}")


def s_cronograma(c, D, E):
    D.h("Cronograma de ejecución financiera")
    n = c.PLAZO
    cab = [f"Mes {k + 1}" for k in range(n)]
    D.p(f"La ejecución se inicia en {MESES[c.INICIO[0] - 1]} de {c.INICIO[1]} y dura {n} meses.")
    filas = []
    for k, a in enumerate(c.ACTIVOS):
        v = reparto(a.costo, a.pesos(n))
        filas.append([a.activo, *[x or "" for x in v], a.costo])
        _serie(E, B.MES, B.D3 + k, v)
    D.t("Programación financiera por activo (S/)", ["Activo", *cab, "Total"], filas)
    filas = []
    for k, (x, p) in enumerate(zip(c.APARTE, c.APARTE_PESOS)):
        if x:
            v = reparto(x, p(n))
            filas.append([APARTE[k], *[y or "" for y in v], x])
            _serie(E, B.MES, B.D3O + k, v)
    D.t("Programación financiera de otros costos (S/)", ["Concepto", *cab, "Total"], filas)


def s_metas(c, D, E):
    D.h("Cronograma de ejecución física")
    n = c.PLAZO
    filas = []
    for k, a in enumerate(c.ACTIVOS):
        v = reparto(a.cantidad, a.pesos(n), 2 if a.unidad in ("m2", "m", "km", "m3") or a.cantidad < 3 else 0)
        filas.append([a.activo, a.unidad, *[x or "" for x in v], a.cantidad])
        _serie(E, B.MES4, B.D4 + k, v)
    D.t("Programación de metas físicas", ["Activo", "Unidad de medida", *[f"Mes {k + 1}" for k in range(n)], "Meta"], filas)


MODOS = ["administración directa", "administración indirecta, por contrata", "administración indirecta, por núcleo ejecutor", "obras por impuestos (Ley 29230)"]


def s_modalidad(c, D, E):
    D.h("Modalidad de ejecución")
    D.p(f"La inversión se ejecutará por {MODOS[c.MODALIDAD]}.")
    for k in range(4):
        E.pon("", {f"F{B.MOD + k}": "X"}) if k == c.MODALIDAD else E.vacias.append(f"F{B.MOD + k}")


# ================================================================== armar un caso
POR_DEFECTO = dict(CODIGO=None, SINPAD=None, FUERA_DE_PLAZO=None, UEP=None, UP_CODIGO=None, CONTROL=None, TIPO_EN_DOC={}, FACTOR_EN_DOC={}, CONFLICTOS={}, CORRIGE={}, PROHIBIDOS={}, SUBE={})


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
            s(c, D, E) if callable(s) else D.t(*s) if isinstance(s, tuple) else D.p(s)
        D.guarda(carpeta)
    E.conflictos.update(c.CONFLICTOS)
    for k, v in c.CORRIGE.items():  # lo que cambia la fe de erratas
        assert k in E.celdas, k
        E.celdas[k] = v
    for k, v in c.SUBE.items():
        E.final[k] = round(E.final[k] + v, 2)
    for k, v in c.PROHIBIDOS.items():
        E.prohibidos[k] = [*E.prohibidos.get(k, []), *v]
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: ioarr-7e. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/ioarr-7e/{carpeta.name}\n", encoding="utf-8")
    return E
