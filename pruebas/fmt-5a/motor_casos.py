"""Motor de los casos de prueba del Formato N° 05-A (idea de proyecto o programa; plantilla conocimiento/plantillas/fmt-5a).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Los documentos hablan como un
informe de la Unidad Formuladora: no nombran los numerales del formato ni dicen qué casilla marcar.

Todo campo que el caso no da debe quedar vacío, salvo los de TOLERA (respuestas que un lector puede deducir con razón).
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
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DEL FORMATO N° 05-A (no es un documento oficial)"
Bloques, F, cont, inicio, num = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.num
c = B.c
CAMPOS = json.loads((PLANTILLA / "campos.json").read_text(encoding="utf-8"))
PREGUNTAS = json.loads((PLANTILLA / "anexos.json").read_text(encoding="utf-8"))["hojas"][0]["campos"]
FACTORES = ["Infraestructura", "Equipo", "Mobiliario", "Vehículo", "Terreno", "Intangible", "Infraestructura natural"]
OTROS = ["Gestión del proyecto", "Expediente técnico", "Supervisión", "Liquidación"]
PROGRAMA = ["Proyectos de inversión", "Inversiones IOARR", "Gestión del programa", "Estudios de base"]
RIESGOS = ["Desarrollo del proyecto", "Construcción", "Ambiental", "Licitación", "Mercado", "Operacionales", "Social", "Administrativos", "Financiero", "Otros"]
BENEFICIOS = ["Ahorro o liberación de recursos (directo)", "Mayor consumo del bien o del servicio (directo)", "Beneficios indirectos", "Externalidades positivas", "Beneficios intangibles", "Otros beneficios"]
DOCUMENTO = ["una ficha técnica simplificada", "la ficha técnica estándar aprobada por el Sector", "una ficha técnica para proyectos de baja y mediana complejidad", "un estudio de preinversión a nivel de perfil"]
ELABORA = ["por administración directa, con el equipo de la Unidad Formuladora", "por administración indirecta, con un consultor contratado", "de forma mixta: el equipo de la Unidad Formuladora con estudios contratados"]
EJECUTA = ["por administración directa", "por administración indirecta, por contrata", "por una asociación público privada cofinanciada", "por obras por impuestos", "por convenio con otra entidad", "por un contrato de gobierno a gobierno",
           "con catálogos electrónicos de acuerdo marco para los equipos"]
FUENTES = ["recursos ordinarios", "recursos directamente recaudados", "recursos por operaciones oficiales de crédito", "donaciones y transferencias", "recursos determinados"]
FINANCIA = ["recursos de la propia entidad", "el FIDT", "recursos del sector del Gobierno Nacional", "un convenio con un gobierno local", "un convenio con un gobierno regional"]
MARCA_NAT = dict(zip(("ampliación", "recuperación", "mejoramiento y ampliación", "creación", "mejoramiento"), ("H118", "K118", "R118", "V118", "AA118")))
FASES = ["formulación y evaluación", "ejecución", "funcionamiento"]
TOLERA = {c(x) for x in "M21 O21 Y21 AH21 F29 J8 E261 J261 E253 H253 R253 AL53 AN53 AA53 AE53 F104".split()}


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "fmt-5a", "hojas": {"(principal)": B.P, "TEST": B.TEST}}

    def x(self, *refs):
        self.pon("", {r: "X" for r in refs})


codigo = lambda t: cont(" ".join(t.split()[1:])) if t and t[0].isdigit() else cont(t)  # noqa: E731  («22 Educación»: se mira el nombre)
persona = lambda t: cont(re.sub(r"^[A-ZÁ-Ú][a-zá-ú]{1,5}\. ", "", t))  # noqa: E731


def y_(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


# ================================================================== secciones: (caso, documento, esperado)
def s_idea(k, D, E):
    D.h("La idea de inversión")
    D.p(f"{'Programa' if k.TIPO == 'PROGRAMA' else 'Proyecto'} de inversión: «{k.NOMBRE}».")
    E.x(B.PROGRAMA if k.TIPO == "PROGRAMA" else B.PROYECTO)
    E.pon("", {c("J10"): inicio(k.NOMBRE, 6)})
    if k.CODIGO:
        D.p(f"Código de idea asignado por el Banco de Inversiones: {k.CODIGO}.")
        E.pon("", {c("J12"): str(k.CODIGO)})
    if k.TIPO != "PROGRAMA":
        D.p({"PI": "Es un proyecto de inversión corriente: interviene en una sola unidad productora y un solo servicio.",
             "PRED": "Se formula como proyecto de inversión para redes de servicio (PRED), porque interviene en varias unidades productoras de una misma red.",
             "PMP": f"Se formula como proyecto de inversión multipropósito (PMP), tipología «{k.PMP}»."}[k.TIPO] if not k.ENFOQUE_TEXTO else k.ENFOQUE_TEXTO)
        E.x(c({"PI": "D37", "PRED": "J37", "PMP": "R37"}[k.TIPO]))
        if k.PMP:
            E.pon("", {c("D39"): k.PMP})
    if k.BIM is False:
        D.p("No se usará la metodología BIM.")
        E.x(c("F29"))
    elif k.BIM:
        D.p(f"Se usará la metodología BIM en {y_(['la fase de ' + FASES[i] for i in k.BIM])}.")
        E.x(c("D29"), *(c(("D32", "F32", "H32")[i]) for i in k.BIM))


def s_competencia(k, D, E):
    D.h("Competencia y vinculación de la idea")
    if k.TIPO == "PROGRAMA":
        return
    D.p(k.COMPETENCIA)
    E.x(c("O21" if k.CONVENIO or k.DISPOSITIVO else "M21"))
    if k.CONVENIO:
        m, n, f = k.CONVENIO
        D.p(f"La formulación y evaluación se hace con el Convenio N° {n}, suscrito según el modelo {m} de la Directiva y vigente hasta el {f:%d/%m/%Y}.")
        E.x(c("W21"))
        E.pon("", {c("D44"): f"Modelo {m}", c("H44"): cont(n), c("M44"): f})
    if k.DISPOSITIVO:
        n, nom, f, enf, tip, fun = k.DISPOSITIVO
        D.p(f"La competencia la habilita la {n}, «{nom}», publicada en El Peruano el {f:%d/%m/%Y}: faculta a formular y evaluar proyectos de inversión {'multipropósito (PMP), tipología «' + tip + '»' if enf == 'PMP' else 'para redes de servicio (PRED)' if enf == 'PRED' else ''} de la función {fun}.")
        E.x(c("AF21"), c({"PI": "R49", "PRED": "AB49", "PMP": "AK49"}[enf]))
        E.pon("", {c("C50"): cont(n.split("N° ")[-1]), c("F50"): inicio(nom, 4), c("K50"): f, c("P51"): tip, c("P53"): codigo(fun)})
    D.p("La idea contribuye al cierre de una brecha del PMI, se vincula a la Política General de Gobierno y responde a un objetivo estratégico del PEI de la entidad.")
    E.x(c("M22"), c("M23"), c("M24"))


def s_organos(k, D, E):
    D.h("Órganos responsables")
    cab = ["Órgano", "Nivel de gobierno", "Sector", "Entidad", "Unidad orgánica", "Responsable"]
    D.t("", cab, [["OPMI", *k.OPMI], ["Unidad Formuladora (UF)", *k.UF], *[["UF secundaria", *x] for x in k.UF2], ["Unidad Ejecutora de Inversiones (UEI)", *k.UEI], *[["UEI secundaria", *x] for x in k.UEI2]])
    val = lambda x: [x[0], codigo(x[1]), inicio(x[2], 5), inicio(x[3], 5), persona(x[4])]  # noqa: E731
    for ini, x in ((59, k.OPMI), (66, k.UF), (78, k.UEI)):
        E.pon("", {c(f"J{ini + i}"): v for i, v in enumerate(val(x))})
    for ini, xs in ((B.UFS, k.UF2), (B.UEIS, k.UEI2)):
        E.tabla("", ini[0], ini[-1], "B E G N AA", [val(x) for x in xs])
    D.t("Unidades ejecutoras presupuestales que financian la inversión", ["Entidad", "Código", "Unidad ejecutora"], [list(k.UE), *map(list, k.UE2)])
    E.pon("", {c("J90"): inicio(k.UE[0], 5), c("J91"): cont(k.UE[1]), c("J92"): inicio(k.UE[2], 4)})
    E.tabla("", B.UES[0], B.UES[-1], "B J Q", [(inicio(a, 5), cont(b), inicio(n, 4)) for a, b, n in k.UE2])


def s_funcion(k, D, E):
    D.h("Responsabilidad funcional")
    cab = ["Función", "División funcional", "Grupo funcional", "Sector responsable", "Servicio", "Tipología"]
    D.t("Responsabilidad funcional principal", ["Clasificador", "Código y nombre"], [[a, b] for a, b in zip(cab, k.FUNCION)])
    E.pon("", {c(f"F{101 + i}"): codigo(x) for i, x in enumerate(k.FUNCION)})
    if k.SERVICIOS2:
        D.t("Otros servicios de la misma intervención", ["Grupo funcional", "Servicio"], [list(x) for x in k.SERVICIOS2])
        for i, (g, s) in enumerate(k.SERVICIOS2):
            E.pon("", {c("F108", i): codigo(g), c("F109", i): codigo(s)})
    if k.FUNCION2:
        D.t("Otras responsabilidades funcionales de la inversión", cab, [list(x) for x in k.FUNCION2])
        E.tabla("", B.FUN2[0], B.FUN2[-1], "B F M X AD AM", [[codigo(v) for v in x] for x in k.FUNCION2])


def s_lugar(k, D, E):
    D.h("Ámbito de la intervención")
    D.p(f"Por su naturaleza, la intervención es de {k.NATURALEZA}.")
    E.x(c(MARCA_NAT[k.NATURALEZA]))
    D.t("Área de influencia", ["Departamento", "Provincia", "Distrito", "Centro poblado", "Coordenadas (latitud, longitud)"], [list(x) for x in k.AREA])
    E.tabla("", B.AREA[0], B.AREA[-1], "E H N W AC", [(*x[:4], cont(x[4].split(",")[0])) for x in k.AREA])
    D.t("Unidades productoras", ["Código", "Unidad productora", "Tipo", "Departamento", "Provincia", "Distrito", "Centro poblado", "Coordenadas (latitud, longitud)"],
        [[x[0] or "–", x[1], x[2].capitalize(), *x[3:7], x[7] or "–"] for x in k.UPS])
    E.tabla("", B.UP[0], B.UP[-1], "B F S W AD AL AM AO", [(cont(x[0]) if x[0] else None, inicio(x[1], 5), *x[2:7], cont(x[7].split(",")[0]) if x[7] else None) for x in k.UPS])
    for que, filas, xs in (("se superpone con el área natural protegida", B.ANP, k.ANP), ("está en el ecosistema", B.ECO, k.ECOSISTEMA), ("está en una zona de peligro por", B.PEL, k.PELIGRO)):
        for up, x in xs:
            D.p(f"Según el visor GeoInvierte, {up} {que} {x}.")
        E.tabla("", filas[0], filas[-1], "B F", [([cont(a.split(" ", 1)[1]), cont(k.UPS[0][1])], cont(b)) for a, b in xs])  # el puente es parte de la vía: valen los dos nombres


def s_poblacion(k, D, E):
    D.h("Población afectada")
    cab = ["Población", "Tipo", "Unidad de medida", "Cantidad", "Año", "Departamento", "Provincia", "Distrito", "Centro poblado"]
    D.t("", cab, [[x[0], t, x[1], num(x[2]), str(x[3]), *x[4:]] for t, xs in (("Directa", k.DIRECTA), ("Indirecta", k.INDIRECTA)) for x in xs])
    for filas, xs in ((B.DIR, k.DIRECTA), (B.IND, k.INDIRECTA)):
        E.tabla("", filas[0], filas[-1], "B G H J K P V AA", [(inicio(x[0], 3), *x[1:]) for x in xs])


def s_brecha(k, D, E):
    D.h("Alineamiento a brechas y planes")
    D.t("Indicadores de brecha", ["Servicio", "Indicador de brecha", "Tipo", "Valor actual", "Unidad de medida", "Contribución de la inversión"], [[a, b, t.capitalize(), v, u, num(n)] for a, b, t, v, u, n in k.BRECHAS])
    E.tabla("", B.BRE[0], B.BRE[-1], "B F O R V AA", [(codigo(a), inicio(b, 6), t, [cont(str(v).split()[0]), str(v).split()[0]], cont(u), n) for a, b, t, v, u, n in k.BRECHAS])
    for i, (e, lin, oei, aei) in enumerate(k.PLANES):
        D.p(f"Política General de Gobierno 2026-2031 (D.S. N° 127-2026-PCM): {B.EJES[e - 1].rstrip('.')}; lineamiento {lin}. Plan Estratégico Institucional: {oei}; {aei}.")
        E.fila("", B.PLA[0] + i, "B G R AA", (B.EJES[e - 1], cont(lin.split()[0]), cont(oei.split()[0]), cont(aei.split()[0])))


def s_problema(k, D, E):
    D.h("Problema y alternativas")
    for h, d in k.HIPOTESIS:
        D.p(f"Hipótesis del problema: {h}")
        D.p(d)
    E.tabla("", B.HIP[0], B.HIP[-1], "B F", [(inicio(h, 5), inicio(d, 5)) for h, d in k.HIPOTESIS])
    D.p("Posibles soluciones, que se analizarán en la formulación:")
    for i, a in enumerate(k.ALTERNATIVAS):
        D.p(f"Alternativa {i + 1}: {a}")
    E.tabla("", B.ALT[0], B.ALT[-1], "B", [(inicio(a, 5),) for a in k.ALTERNATIVAS])


def s_costos(k, D, E):
    D.h("Costo referencial de la inversión")
    if k.TIPO == "PROGRAMA":
        filas, total = list(zip(PROGRAMA, k.COSTOS)), sum(k.COSTOS)
        D.t("Costo del programa (S/)", ["Componente del programa", "Costo referencial"], [[a, num(b)] for a, b in filas] + [["Costo total del programa", num(total)]])
        E.pon("", {f"J{r}": v for r, v in zip(B.PROG, k.COSTOS) if v})
        E.final[B.TOTALP], E.controles["costo-programa"] = total, total
        return
    a, b = sum(k.COSTOS), sum(k.OTROS)
    D.t("Costo por tipo de factor productivo (S/, con costos directos e indirectos)", ["Factor productivo", "Costo referencial"], [[n, num(v)] for n, v in zip(FACTORES, k.COSTOS) if v] + [["Subtotal", num(a)]])
    D.t("Otros costos de inversión (S/)", ["Concepto", "Costo referencial"], [[n, num(v)] for n, v in zip(OTROS, k.OTROS) if v] + [["Subtotal", num(b)], ["Costo total de inversión", num(a + b)]])
    E.pon("", {f"J{r}": v for r, v in zip([*B.FACTOR, *B.OTROS], [*k.COSTOS, *k.OTROS]) if v})
    E.final.update({B.SA: a, B.SB: b, B.TOTAL: a + b})
    E.controles["costo-total"] = a + b


def s_sostenible(k, D, E):
    D.h("Operación y mantenimiento")
    D.p(k.OYM)
    E.x(c("M247" if k.OYM_SI else "O247"))
    if k.ENTIDAD:
        cod, nom, desc = k.ENTIDAD
        D.p(f"Entidad a cargo de la operación y mantenimiento: {nom} (código {cod}){'; ' + desc if desc else ''}.")
        E.pon("", {c("E253"): cont(cod), c("H253"): inicio(nom, 4), c("R253"): cont(desc.split()[-1]) if desc else None})
    if k.ENTIDAD2:
        D.t("Otras entidades que participan en la operación y mantenimiento", ["Código", "Entidad", "Descripción"], [list(x) for x in k.ENTIDAD2])
        E.tabla("", B.ENT2[0], B.ENT2[-1], "B F L", [(cont(a), inicio(b, 4), inicio(d, 3)) for a, b, d in k.ENTIDAD2])
    if k.UE_OYM:
        D.p(f"El presupuesto de operación y mantenimiento lo pondrá la unidad ejecutora {k.UE_OYM[0]} – {k.UE_OYM[1]}.")
        E.pon("", {c("E261"): cont(k.UE_OYM[0]), c("J261"): inicio(k.UE_OYM[1], 4)})
    if k.PRIVADA:
        D.p(f"La operación y el mantenimiento estarán a cargo de una organización que no es una unidad ejecutora: {k.PRIVADA}.")
        E.pon("", {c("E268"): inicio(k.PRIVADA, 4)})


def s_riesgos(k, D, E):
    for titulo, noms, xs, filas in (("Riesgos identificados", RIESGOS, k.RIESGOS, B.RIE), ("Beneficios sociales esperados", BENEFICIOS, k.BENEFICIOS, B.BEN)):
        D.t(titulo, ["Tipo", "Descripción"], [[noms[i], t] for i, t in xs.items()])
        for i, t in xs.items():
            E.x(f"B{filas[i]}")
            E.pon("", {f"G{filas[i]}": inicio(t, 5)})


def s_documento(k, D, E):
    D.h("Documento técnico, ejecución y financiamiento")
    D.p(f"La viabilidad se declarará con {DOCUMENTO[k.DOCUMENTO]}. {'Elaborarlo' if k.DOCUMENTO == 3 else 'Elaborarla'} costará cerca de S/ {num(k.COSTO_DOC)} y se hará {ELABORA[k.ELABORA]}.")
    D.p(f"La inversión se ejecutará {y_([EJECUTA[i] for i in k.EJECUTA])}. Fuente de financiamiento: {y_([FUENTES[i] for i in k.FUENTE])}. La inversión se financiará con {y_([FINANCIA[i] for i in k.FINANCIA])}.")
    E.x(f"D{B.DOC[k.DOCUMENTO]}", f"D{B.ELA[k.ELABORA]}", *(f"D{B.MOD[i]}" for i in k.EJECUTA), *(f"D{B.FTE[i]}" for i in k.FUENTE), *(f"D{B.FIN[i]}" for i in k.FINANCIA))
    E.pon("", {c("H320"): k.COSTO_DOC})


def s_posterior(k, D, E):
    m, a, b = k.ACTUALIZADO
    D.h("Actualización después de la verificación de la OPMI")
    D.p(f"El costo actualizado de elaborar el documento técnico es de S/ {num(m)}. Su elaboración empezará el {a:%d/%m/%Y} y terminará el {b:%d/%m/%Y}.")
    E.pon("", {c("H376"): m, c("H379"): a, c("K379"): b})


def s_test(k, D, E):
    D.h("Análisis de riesgo o incertidumbre (Anexo N° 10)")
    D.t("", ["N°", "Pregunta", "Respuesta"], [[str(i + 1), re.sub(r"^Pregunta \d+: ", "", q["etiqueta"]), q["validacion"]["valores"][r].rstrip(".")] for i, (q, r) in enumerate(zip(PREGUNTAS, k.TEST))])
    E.pon("TEST", {q["celda"]: q["validacion"]["valores"][r] for q, r in zip(PREGUNTAS, k.TEST)})


POR_DEFECTO = dict(CODIGO=None, ENFOQUE_TEXTO=None, PMP=None, BIM=None, COMPETENCIA="", CONVENIO=None, DISPOSITIVO=None, UF2=[], UEI2=[], UE2=[], SERVICIOS2=[], FUNCION2=[], ANP=[], ECOSISTEMA=[], PELIGRO=[], INDIRECTA=[], OTROS=[],
                   ENTIDAD=None, ENTIDAD2=[], UE_OYM=None, PRIVADA=None, TEST=None, ACTUALIZADO=None, CONFLICTOS={}, CORRIGE={}, PROHIBIDOS={}, FINAL={})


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
    E.vacias += [x["id"] for x in [*CAMPOS, *PREGUNTAS] if x["id"] not in E.celdas and x["id"] not in E.vacias and x["celda"] not in TOLERA]
    E.conflictos.update(k.CONFLICTOS)
    for ref, v in k.CORRIGE.items():  # lo que cambia la fe de erratas
        assert ref in E.celdas, ref
        E.celdas[ref] = v
    E.final.update(k.FINAL)
    E.prohibidos.update(k.PROHIBIDOS)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(k), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {k.TITULO}\nPlantilla: fmt-5a. Lo genera generar_casos.py con los datos de {Path(k.__file__).name}.\n\n{k.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fmt-5a/{carpeta.name}\n", encoding="utf-8")
    return E
