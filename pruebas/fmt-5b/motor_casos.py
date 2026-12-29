"""Motor de los casos de prueba del Formato N° 05-B (registro agregado de ideas de IOARR; plantilla conocimiento/plantillas/fmt-5b).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Los documentos hablan como un
informe de la Unidad Formuladora: no nombran los numerales del formato ni dicen qué casilla marcar.

Todo campo que el caso no da debe quedar vacío, salvo los de TOLERA.
"""
import datetime
import importlib.util
import json
import re
from pathlib import Path

from calculo import PLANTILLA
from calculo import pb as B

_e = importlib.util.spec_from_file_location("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
rural = importlib.util.module_from_spec(_e)
_e.loader.exec_module(rural)
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DEL FORMATO N° 05-B (no es un documento oficial)"
Bloques, F, cont, inicio, num = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.num
c = B.c
CAMPOS = json.loads((PLANTILLA / "campos.json").read_text(encoding="utf-8"))
OPT, AMS, AME, AMT, AMI, REP, REH = B.TIPOS
EJECUTA = ["por administración directa", "por administración indirecta, por contrata", "por una asociación público privada", "por obras por impuestos", "con núcleos ejecutores"]
FUENTES = ["recursos ordinarios", "recursos directamente recaudados", "recursos por operaciones oficiales de crédito", "donaciones y transferencias", "recursos determinados"]
TOLERA = set()


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "fmt-5b", "hojas": {"(principal)": B.P}}

    def x(self, *refs):
        self.pon("", {r: "X" for r in refs})


class Mudo:
    """Para los casos en prosa: lo esperado sale de los datos y el texto lo escribe el caso."""
    h = p = t = lambda self, *x: None  # noqa: E731


def espera(k, E, *secciones):
    for s in secciones:
        s(k, Mudo(), E)


codigo = lambda t: cont(" ".join(t.split()[1:])) if t and t[0].isdigit() else cont(t)  # noqa: E731  («20 Salud»: se mira el nombre)
persona = lambda t: cont(re.sub(r"^[A-ZÁ-Ú][a-zá-ú]{1,5}\. ", "", t))  # noqa: E731


def y_(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


# ================================================================== secciones: (caso, documento, esperado)
def s_idea(k, D, E):
    D.h("La idea de IOARR")
    D.p(f"Denominación de la idea agregada: «{k.NOMBRE}».")
    D.p(f"Las inversiones se harán en {k.UPS[0].lower() + k.UPS[1:]} de un mismo grupo funcional, hoy en funcionamiento.")
    E.pon("", {B.NOMBRE: [k.NOMBRE, inicio(k.NOMBRE, 8)], B.UPS: cont(k.UPS_CLAVE or k.UPS)})
    D.t("Ámbito de intervención", ["Departamento", "Provincia", "Distrito"], [[a, b or "–", d or "–"] for a, b, d in k.LUGARES])
    E.tabla("", B.LUG[0], B.LUG[-1], "B C D", k.LUGARES)


def s_costos(k, D, E):
    D.h("Inversiones previstas")
    D.t("Costo referencial por tipo de IOARR (S/)", ["Tipo de IOARR", "Costo referencial"], [[a, num(b)] for a, b in k.IOARR] + [["Total", num(sum(b for _, b in k.IOARR))]])
    e_costos(k, E)


def e_costos(k, E):
    E.tabla("", B.TIP[0], B.TIP[-1], "B E", k.IOARR)
    if k.TOTAL is not False:
        E.controles["costo-total"] = sum(b for _, b in k.IOARR)


def s_funcion(k, D, E):
    D.h("Responsabilidad funcional")
    D.t("", ["Clasificador", "Código y nombre"], [[a, b] for a, b in zip(["Función", "División funcional", "Grupo funcional", "Sector responsable"], k.FUNCION)])
    E.pon("", {f"D{r}": codigo(x) for r, x in zip(B.CADENA, k.FUNCION)})


def s_brecha(k, D, E):
    D.h("Alineamiento a la brecha")
    D.t("Indicadores de brecha", ["Servicio público", "Indicador", "Unidad de medida", "Ámbito del indicador", "Año", "Valor", "Contribución de las inversiones"],
        [[a, b, u, e, str(y), str(v), num(n)] for a, b, u, e, y, v, n in k.BRECHAS])
    for b, (s, i, u, e, y, v, n) in zip(B.BLOQUE, k.BRECHAS):
        E.pon("", {f"G{b}": codigo(s), f"H{b + 2}": inicio(i, 6), f"F{b + 4}": UNIDAD.get(u) or cont(u), f"H{b + 4}": cont(e), f"J{b + 4}": y, f"L{b + 4}": v, f"H{b + 6}": n})

# En los casos en prosa va en plural («se mide en locales educativos», «contados en establecimientos de salud»).
UNIDAD = {"Local educativo": [cont("Local educativo"), cont("Locales educativos")], "Establecimiento de salud": [cont("Establecimiento de salud"), cont("Establecimientos de salud")]}


def s_organos(k, D, E):
    D.h("Unidades responsables")
    D.t("", ["Órgano", "Sector", "Entidad", "Unidad", "Responsable"], [["Unidad Formuladora (UF)", *k.UF], ["Unidad Ejecutora de Inversiones (UEI)", *k.UEI], ["Unidad Ejecutora Presupuestal", *k.UE, "–"]])
    for sec, xs in (("4", k.UF), ("5", k.UEI), ("6", k.UE)):
        E.pon("", {f"D{r}": v for r, v in zip(B.ORGANOS[sec], (cont(xs[0]), inicio(xs[1], 5), inicio(xs[2], 4), persona(xs[3]) if len(xs) > 3 and xs[3] else None))})


def s_dinero(k, D, E):
    D.h("Ejecución y financiamiento")
    D.p(f"Las inversiones se ejecutarán {y_([EJECUTA[i] for i in k.EJECUTA])}. Fuente de financiamiento: {y_([FUENTES[i] for i in k.FUENTE])}.")
    D.p("Una parte se pagará con endeudamiento, es decir, con recursos por operaciones oficiales de crédito." if 2 in k.FUENTE else "Ninguna de las IOARR se financiará con recursos por operaciones oficiales de crédito.")
    if k.TRANSFIERE:
        D.t(f"{k.TRANSFIERE} Las Unidades Formuladoras que registrarán cada IOARR serán:", ["Entidad", "Unidad Formuladora"], [list(x) for x in k.UFS])
    e_dinero(k, E)


def e_dinero(k, E):
    E.x(*(f"E{B.MOD[i]}" for i in k.EJECUTA), *(f"E{B.FTE[i]}" for i in k.FUENTE), B.SI_CREDITO if 2 in k.FUENTE else B.NO_CREDITO)
    E.tabla("", B.UFS[0], B.UFS[-1], "B E", [(inicio(a, 6), inicio(b, 4)) for a, b in k.UFS])


POR_DEFECTO = dict(UPS_CLAVE=None, TOTAL=True, TRANSFIERE=None, UFS=[], CONFLICTOS={}, CORRIGE={}, PROHIBIDOS={}, FINAL={})


def armar(k, carpeta):
    for n, v in POR_DEFECTO.items():
        if not hasattr(k, n):
            setattr(k, n, v)
    E = Esperado()
    carpeta.mkdir(exist_ok=True)
    for v in carpeta.iterdir():
        if v.name[:2].isdigit():
            v.unlink()
    for nombre, titulo, secciones in k.DOCUMENTOS:
        D = Bloques(nombre, titulo, "scan" in nombre.lower())
        for s in secciones:
            s(k, D, E) if callable(s) else D.p(s)
        D.guarda(carpeta)
    E.vacias += [x["id"] for x in CAMPOS if x["id"] not in E.celdas and x["id"] not in E.vacias and x["celda"] not in TOLERA]
    E.conflictos.update(k.CONFLICTOS)
    for ref, v in k.CORRIGE.items():  # lo que cambia la fe de erratas
        assert ref in E.celdas, ref
        E.celdas[ref] = v
    E.final[B.COSTO] = sum(v for r, v in E.celdas.items() if r in {f"E{x}" for x in B.TIP})
    if E.controles:
        E.controles["costo-total"] = E.final[B.COSTO]  # con la fe de erratas
    E.final.update(k.FINAL)
    E.prohibidos.update(k.PROHIBIDOS)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(k), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {k.TITULO}\nPlantilla: fmt-5b. Lo genera generar_casos.py con los datos de {Path(k.__file__).name}.\n\n{k.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fmt-5b/{carpeta.name}\n", encoding="utf-8")
    return E
