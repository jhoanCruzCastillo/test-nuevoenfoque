"""Motor de los casos de prueba de la ficha simplificada de riego tecnificado (plantilla conocimiento/plantillas/fts-riego-tecnificado).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos datos salen los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Cada sección escribe su parte en el
documento y anota las celdas a las que corresponde. Los totales (oferta, demanda, costos, VAN) se calculan aquí, aparte de la
ficha: verificar_casos.py los compara. Los formatos de documento son los del motor de saneamiento rural.

Uso:  python pruebas/fts-riego-tecnificado/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import importlib.util
import json
import re
import unicodedata
import warnings
from pathlib import Path

import openpyxl

from calculo import PLANTILLA, modulo, pb as B

warnings.filterwarnings("ignore")
rural = modulo("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FICHA DE RIEGO TECNIFICADO (no es un documento oficial)"
Bloques, F, cont, inicio, pct = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.pct
_A = json.loads((PLANTILLA / "anexos.json").read_text(encoding="utf-8"))
HOJAS = {"(principal)": B.P, **{h["codigo"]: h["hoja"] for h in _A["hojas"]}}
sin_tildes = lambda t: unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()  # noqa: E731
UBIGEO = {sin_tildes(" | ".join(f.split(" | ")[1:])): f.split(" | ")[0] for f in _A["catalogos"]["ubigeo"]}
_L = openpyxl.load_workbook(PLANTILLA / "base.xlsx")
rotulo = lambda h, r: re.sub(r"\s+", " ", str(_L[h][r].value)).strip()  # noqa: E731
FUENTE = {rotulo(B.P, f"B{f}"): f for f in range(102, 108)}
PELIGRO = {rotulo(B.SOS, f"B{f}"): f for f in range(29, 43)}
ACCION = {f: rotulo(B.COS, f"C{f}").split(" (")[0] for f in (*range(22, 37), 38, 39, 40)}
UNIDAD = {f: rotulo(B.COS, f"E{f}") for f in ACCION}
MESES = "Enero Febrero Marzo Abril Mayo Junio Julio Agosto Setiembre Octubre Noviembre Diciembre".split()
DIAS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
CUL = "CDEF"
_G = getattr
fecha = lambda d: d.strftime("%d/%m/%Y")  # noqa: E731
diez = lambda v: list(v) if isinstance(v, (list, tuple)) else [v] * 10  # noqa: E731


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "fts-riego-tecnificado", "hojas": HOJAS}


# ================================================================== cálculos, aparte de la ficha
def redondea(x):
    return int(x + .5)


def oferta(c):
    q, h, a, f = c.OFERTA
    return [q[m] * 3.6 * redondea(DIAS[m] / f[m]) * h[m] * a[m] if f[m] else 0 for m in range(12)]


def demanda(c, cedula, kcs, ef):
    """Demanda por mes de los cultivos de una cédula regados con una misma eficiencia."""
    out = []
    for m in range(12):
        ha = sum(x[2][m] for x in cedula)
        kc = sum(x[2][m] * k[m] for x, k in zip(cedula, kcs)) / ha if ha else 0
        out.append(max(0, c.ETO[m] * kc - c.PEF[m]) / ef * 10 * DIAS[m] * ha)
    return out


def demanda_con(c):
    t = [0] * 12
    for _, met, ef in c.CON:
        i = [k for k, x in enumerate(c.CEDULA_CON) if x[0] == met]
        t = [a + b for a, b in zip(t, demanda(c, [c.CEDULA_CON[k] for k in i], [c.KC_CON[k] for k in i], ef / 100))]
    return t


def costos(c):
    com = sum(x[1] * x[2] for x in c.COMUNES.values())
    par = c.HA * c.PARCELARIA[1]
    k, a = c.CAPACITACION[0] * c.CAPACITACION[1], c.ASISTENCIA[0] * c.ASISTENCIA[1]
    return {"et": c.EXPEDIENTE, "com": com, "par": par, "cap": k, "asi": a, "total": c.EXPEDIENTE + com + par + k + a}


def bombeo(b):
    """b = (Hp, horas al día, días al año, tarifa o None, (gal/Hp-h, S/ por gal) o None)"""
    if not b:
        return 0
    hp, h, d, tar, comb = b
    return h * d * (hp * .7457 * (tar or 0) + (hp * comb[0] * comb[1] if comb else 0))


def oym(xs, b):
    return sum(xs) + bombeo(b)


def vnp(estac, perm):
    e = sum(ha * (r * p - k) for _, ha, r, p, k in estac)
    return [e + sum(diez(ha)[y] * (diez(r)[y] * diez(p)[y] - diez(k)[y]) for _, ha, r, p, k in perm) for y in range(10)]


def van(c):
    con, sin = vnp(*c.BENEF_CON), vnp(*c.BENEF_SIN)
    om = oym(c.OYM_CON, c.BOMBEO_CON) - oym(c.OYM_SIN, c.BOMBEO_SIN)
    rep = c.REPOSICION or (0, 0)
    return -costos(c)["total"] + sum((con[y] - sin[y] - om - (rep[0] if y + 1 == rep[1] else 0)) / 1.08 ** (y + 1) for y in range(10))


# ================================================================== secciones: (caso, documento, esperado)
def s_nombre(c, D, E):
    D.h("Nombre del proyecto")
    D.p(" ".join(c.NOMBRE) + ".")
    if c.CODIGO:
        D.p(f"Código único de inversiones (CUI): {c.CODIGO}.")
        E.pon("", {"G10": str(c.CODIGO)})
    else:
        D.p("El proyecto todavía no está registrado en el Banco de Inversiones.")
        E.vacias.append("G10")
    E.pon("", {"B23": c.NOMBRE[0], "E23": inicio(re.sub(r"^(?:del|de la|de) ", "", c.NOMBRE[1], flags=re.I), 5), "G23": cont(c.LUGAR[2])})


def s_brecha(c, D, E):
    D.h("Alineamiento a una brecha prioritaria")
    D.p(f"El servicio con brecha es el de provisión de agua para riego y el indicador, el porcentaje de superficie agrícola sin riego tecnificado. El proyecto contribuye al cierre de la brecha con {c.HA} hectáreas que pasan a riego tecnificado.")
    E.pon("", {"G18": c.HA})
    E.controles["area"] = c.HA


def s_institucional(c, D, E):
    D.h("Responsabilidad funcional e institucional")
    s, p, n, (fo, fp), (ro, rp) = c.UF
    D.t("Unidad Formuladora", ["Dato", "Detalle"], [["Sector", s], ["Pliego", p], ["Nombre de la Unidad Formuladora", n], ["Persona responsable de formular la ficha técnica", f"{fo}, {fp}"], ["Persona responsable de la Unidad Formuladora", f"{ro}, {rp}"]])
    E.pon("", {"E35": s, "E37": cont(p), "E39": inicio(n, 5), "E41": cont(fo), "I41": cont(fp), "E43": cont(ro), "I43": cont(rp)})
    s, p, n, (ro, rp), o = c.UEI
    D.t("Unidad Ejecutora de Inversiones", ["Dato", "Detalle"], [["Sector", s], ["Pliego", p], ["Nombre de la Unidad Ejecutora de Inversiones", n], ["Persona responsable de la UEI", f"{ro}, {rp}"], ["Órgano técnico responsable de la ejecución", o]])
    E.pon("", {"E48": s, "E50": cont(p), "E52": inicio(n, 5), "E54": cont(ro), "I54": cont(rp), "E56": inicio(o, 4)})


def s_ubicacion(c, D, E):
    D.h("Localización del proyecto")
    r, p, d, l = c.LUGAR
    D.t("Localización geográfica", ["Región", "Provincia", "Distrito", "Localidad"], [[r, p, d, l]])
    e, n, z = c.UTM
    D.p(f"El área de riego se ubica en las coordenadas UTM WGS84 {e} m E y {n} m N, zona {z}, a {c.ALTURA} msnm, en la región natural {c.REGION}.")
    E.pon("", {"E63": r, "E64": p, "E65": d, "E66": cont(l), "E73": UBIGEO[sin_tildes(" | ".join((d, p, r)))], "F70": e, "H70": n, "J70": z, "E71": c.ALTURA, "E72": c.REGION})
    v = c.HIDRO
    D.t("Localización hidrográfica", ["Vertiente", "Cuenca", "Subcuenca", "Microcuenca"], [[x or "No determinada" for x in v]])
    for q, x in zip("CEGI", v):
        E.pon("", {f"{q}77": cont(x)}) if x else E.vacias.append(f"{q}77")


def s_vias(c, D, E):
    D.h("Vías de acceso")
    en_min = _G(c, "MINUTOS", False)
    est = {"B": "Bueno", "R": "Regular", "M": "Malo"}
    D.t("Accesos al área del proyecto", ["Desde", "Hasta", "Distancia (km)", "Tiempo (min)" if en_min else "Tiempo (horas)", "Tipo de vía", "Estado"],
        [[a, b, k, round(t * 60) if en_min else t, v, est[s]] for a, b, k, t, v, s in c.VIAS])
    E.tabla("", 82, 85, "B C D E F G", [(cont(a), cont(b), k, t, inicio(v, 2), s) for a, b, k, t, v, s in c.VIAS])


def s_oua(c, D, E):
    D.h("Organizaciones de usuarios de agua")
    nom = ["Autoridad Administrativa del Agua (AAA)", "Administración Local del Agua (ALA)", "Junta de usuarios", "Comisión de usuarios", "Comité de usuarios", "Otras organizaciones"]
    D.t("", ["Organización", "Nombre"], [[n, x] for n, x in zip(nom, c.OUA) if x])
    for f, x in zip(range(90, 96), c.OUA):
        E.pon("", {f"E{f}": cont(x)}) if x else E.vacias.append(f"E{f}")
    D.p("La organización de usuarios " + ("está formalizada: cuenta con reconocimiento vigente de la Autoridad Nacional del Agua." if c.FORMAL else "todavía no está formalizada por la Autoridad Nacional del Agua; el trámite está en curso."))
    E.pon("", {("F96" if c.FORMAL else "H96"): "X"})
    E.vacias.append("H96" if c.FORMAL else "F96")


def s_fuentes(c, D, E):
    D.h("Fuentes hídricas del proyecto")
    D.t("Captación", ["Tipo de fuente", "Nombre", "Este (m)", "Norte (m)", "Zona", "Altitud (msnm)"], [[k, *v] for k, v in c.FUENTES.items()])
    for k, f in FUENTE.items():
        if k in c.FUENTES:
            n, e, no, z, a = c.FUENTES[k]
            E.fila("", f, "C D E F G", (cont(n), e, no, z, a))
        else:
            E.vacio("", "C D E F G", [f])


def s_situacion(c, D, E):
    D.h("Descripción de la situación actual")
    for x in c.SITUACION:
        D.p(x)
    E.pon("", {"B117": cont(c.CLAVE_SITUACION)})


def s_problema(c, D, E):
    D.h("Problema y objetivo central")
    D.p(f"Problema central: {c.PROBLEMA}")
    D.p(f"Objetivo central: {c.OBJETIVO}")
    E.pon("", {"B122": inicio(c.PROBLEMA, 6), "B157": inicio(c.OBJETIVO, 6)})


def s_poblacion(c, D, E):
    D.h("Población afectada y población objetivo")
    for que, v, f, cols in (("Población afectada", c.AFECTADA, 140, ("Junta de usuarios", "Comisión de usuarios", "Nivel mayor de la OUA")), ("Población objetivo", c.OBJETIVA, 147, ("Comité de usuarios", "Bloque de riego", "Grupo de gestión empresarial"))):
        tipo, orgs, u, p, fu = v
        D.t(que, ["Dato", "Valor"], [["Tipo de población", tipo], *[[n, x] for n, x in zip(cols, orgs) if x], ["Número de usuarios (familias)", u], ["Número de personas", p]])
        D.p(f"Fuente de la {que.lower()}: {fu}.")
        E.pon("", {f"D{f}": tipo, f"D{f + 1}": u, f"D{f + 2}": p, f"D{f + 3}": inicio(fu, 3)})
        for q, x in zip("FHJ", orgs):
            E.pon("", {f"{q}{f}": cont(x)}) if x else E.vacias.append(f"{q}{f}")


def s_indicadores(c, D, E):
    D.h("Indicadores del objetivo")
    D.t("", ["Indicador", "Unidad", "Valor actual", "Meta", "Fuente de verificación"], [[n, u, a, m, fu] for (n, a, m, fu), u in zip(c.INDICADORES, ("kg/ha", "%"))])
    for f, (n, a, m, fu) in zip((162, 163), c.INDICADORES):
        E.fila("", f, "B G H I", (inicio(n, 3), a, m, inicio(fu, 3)))


def s_involucrados(c, D, E):
    D.h("Matriz de involucrados")
    D.t("", ["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"], [list(x) for x in c.INVOLUCRADOS])
    E.tabla("", 174, 177, "B D E F G I", [(cont(a), b, inicio(e, 3), p, inicio(i, 3), inicio(k, 3)) for a, b, e, p, i, k in c.INVOLUCRADOS])


def s_alternativas(c, D, E):
    D.h("Alternativas de solución")
    D.p(f"Alternativa 1: {c.ALTERNATIVAS[0]}.")
    D.p(f"Alternativa 2: {c.ALTERNATIVAS[1]}." if c.ALTERNATIVAS[1] else "No se plantea una segunda alternativa: la solución técnica es única.")
    E.pon("", {"D182": inicio(c.ALTERNATIVAS[0], 3), "D183": inicio(c.ALTERNATIVAS[1], 3)})


def s_horizonte(c, D, E):
    D.h("Horizonte de evaluación")
    n, sus = c.HORIZONTE
    D.p(f"El horizonte de evaluación es de {n} años. {sus}")
    E.pon("BAL", {"G10": n, "B13": cont(c.CLAVE_HORIZONTE)})


def s_acreditacion(c, D, E):
    D.h("Acreditación hídrica")
    lic, acr, doc = c.ACREDITA
    D.p(f"El agua del proyecto está sustentada con {'la licencia de uso de agua' if lic == 'SI' else 'la acreditación de disponibilidad hídrica'} otorgada mediante {doc}, por un caudal autorizado de {c.CAUDAL} l/s." + ("" if lic == "SI" else " Los usuarios no tienen todavía licencia de uso de agua."))
    E.pon("BAL", {"E30": cont(re.search(r"\d+-\d{4}", doc)[0]), "E34": c.CAUDAL, ("F29" if lic == "SI" else "I29"): "SI"})
    if lic != "SI":
        E.pon("BAL", {"F29": "NO"})


def s_oferta(c, D, E):
    D.h("Oferta hídrica")
    q, h, a, f = c.OFERTA
    vol = oferta(c)
    E.controles["oferta-anual"] = round(sum(vol), 2)
    if len(set(h)) == len(set(a)) == 1 and _G(c, "OFERTA_EN_TEXTO", False):
        D.p(f"En todos los meses se riegan {a[0]} ha, con un tiempo de riego por dotación de {h[0]} horas por hectárea.")
        D.t("Turnos y caudal por mes", ["Mes", "Caudal asignado (l/s)", "Frecuencia: cada cuántos días", "Volumen disponible (m3)"], [[MESES[m], q[m], f[m], round(vol[m], 2)] for m in range(12)] + [["Total", "", "", round(sum(vol), 2)]])
    else:
        D.t("Oferta hídrica del proyecto", ["Mes", "Caudal asignado (l/s)", "Tiempo de riego por dotación (hr/ha)", "Área de riego (ha)", "Frecuencia de la dotación (días)", "Volumen ofertado (m3)"],
            [[MESES[m], q[m], h[m], a[m], f[m], round(vol[m], 2)] for m in range(12)] + [["Total", "", "", "", "", round(sum(vol), 2)]])
    for m, col in enumerate(B.MES_O):
        E.pon("OFE", {f"{col}7": q[m], f"{col}9": h[m], f"{col}10": a[m], f"{col}13": f[m]})
    D.p(f"Fuente de la oferta: {c.FUENTE_OFERTA}.")
    E.pon("BAL", {"D51": inicio(c.FUENTE_OFERTA, 4)})


def s_clima(c, D, E):
    D.h("Datos del clima")
    D.t("Evapotranspiración y precipitación efectiva (mm/día)", ["Dato", *[m[:3] for m in MESES]], [["Evapotranspiración de referencia, Eto", *c.ETO], ["Precipitación efectiva", *c.PEF]])
    for m, col in enumerate(B.MES_D):
        E.pon("DEM", {f"{col}10": c.ETO[m], f"{col}13": c.PEF[m]})


def _cedula(c, D, E, xs, f0, que):
    if _G(c, "CEDULA_ACOSTADA", False):
        D.t(f"Cédula de cultivo {que} (hectáreas por mes)", ["Cultivo", "Método de riego", *[m[:3] for m in MESES]], [[n, met.capitalize(), *[x or "" for x in ha]] for met, n, ha in xs])
    else:
        D.t(f"Cédula de cultivo {que} (hectáreas por mes)", ["Mes", *[f"{n} ({met.lower()})" for met, n, _ in xs], "Total"], [[MESES[m], *[x[2][m] or "" for x in xs], round(sum(x[2][m] for x in xs), 2)] for m in range(12)])
    for q, (met, n, ha) in zip(CUL, xs):
        E.pon("BAL", {f"{q}{f0}": cont(met) if f0 == 61 else met, f"{q}{f0 + 1}": cont(n)})
        for m, x in enumerate(ha):
            E.pon("BAL", {f"{q}{f0 + 2 + m}": x}) if x else E.vacias.append(f"BAL!{q}{f0 + 2 + m}")
    for q in CUL[len(xs):]:
        E.vacio("BAL", q, range(f0, f0 + 4))


def s_cedula_sin(c, D, E):
    D.h("Demanda hídrica sin proyecto")
    met, ef = c.SIN
    D.p(f"Hoy las {c.HA} ha se riegan por {met.lower()}, con una eficiencia de aplicación de {pct(ef)}.")
    E.pon("BAL", {"E58": cont(met), "E59": pct(ef), "D77": inicio(c.FUENTE_SIN, 4)})
    _cedula(c, D, E, c.CEDULA_SIN, 61, "sin proyecto")
    D.p(f"Fuente de la demanda sin proyecto: {c.FUENTE_SIN}.")


def s_cedula_con(c, D, E):
    D.h("Demanda hídrica con proyecto")
    D.t("Sistemas de riego que se instalarán", ["Método de riego", "Área (ha)", "Eficiencia de aplicación (%)"], [[m.capitalize(), a, ef] for a, m, ef in c.CON])
    for f, (a, m, ef) in zip((81, 85), c.CON):
        E.pon("BAL", {f"E{f}": a, f"E{f + 1}": m, f"E{f + 2}": ef})
    if len(c.CON) == 1:
        E.vacio("BAL", "E", [85, 86, 87])
    _cedula(c, D, E, c.CEDULA_CON, 90, "con proyecto")
    d = sum(demanda_con(c))
    D.p(f"La demanda hídrica total con proyecto es de {rural.num(round(d, 2))} m3 al año. Fuente de la demanda con proyecto: {c.FUENTE_CON}.")
    E.controles["demanda-con"] = round(d, 2)
    E.pon("BAL", {"D106": inicio(c.FUENTE_CON, 4)})


def s_kc(c, D, E):
    D.h("Coeficientes de cultivo (Kc)")
    for que, xs, kcs, f0 in (("sin proyecto", c.CEDULA_SIN, c.KC_SIN, 19), ("con proyecto", c.CEDULA_CON, c.KC_CON, 48)):
        orden = list(range(len(xs)))
        if _G(c, "KC_AL_REVES", False):
            orden.reverse()
        rep = [x[1] for x in xs]
        D.t(f"Kc por mes, cultivos {que}", ["Cultivo", *[m[:3] for m in MESES]], [[xs[k][1] + (f" ({xs[k][0].lower()})" if rep.count(xs[k][1]) > 1 else ""), *[x or "" for x in kcs[k]]] for k in orden])
        for k in range(len(xs)):
            for m, col in enumerate(B.MESES):
                E.pon("KC", {f"{col}{f0 + k}": kcs[k][m]}) if kcs[k][m] else E.vacias.append(f"KC!{col}{f0 + k}")


def s_tecnico(c, D, E):
    D.h("Análisis técnico")
    for f, n, x in zip((149, 152, 155), ("tamaño", "localización", "tecnología"), c.TECNICO):
        D.p(f"Análisis de {n}. {x}")
        E.pon("BAL", {f"B{f}": cont(" ".join(x.split()[2:8]))})


def s_descripcion(c, D, E):
    D.h("Descripción de la alternativa de solución")
    D.p(c.DESCRIPCION)
    E.pon("COS", {"C11": cont(" ".join(c.DESCRIPCION.split()[1:8]))})


def s_presupuesto(c, D, E):
    D.h("Presupuesto de inversión")
    k = costos(c)
    fil = [["1", "Expediente técnico", "Estudios", "", "", "", k["et"]], ["2", "Obras comunes", "", "", "", "", round(k["com"], 2)]]
    for i, (f, (tipo, meta, cu, cap)) in enumerate(c.COMUNES.items(), 1):
        cola = f"{cap} {rotulo(B.COS, f'I{f}')}" if cap else ""
        fil.append([f"2.{i}", ACCION[f], tipo or "", cola, f"{rural.num(meta)} {UNIDAD[f]}", cu, round(meta * cu, 2)])
        E.pon("COS", {f"D{f}": tipo, f"F{f}": meta, f"G{f}": cu, f"J{f}": cap})
        if not cap and f <= 30:
            E.vacias.append(f"COS!J{f}")
    t, cu = c.PARCELARIA
    fil += [["3", "Obras a nivel parcelario", t, "", f"{c.HA} ha", cu, round(k["par"], 2)],
            ["4", "Capacitación en operación y mantenimiento del sistema de riego", "Módulo de capacitación", "", f"{c.CAPACITACION[0]} gbl", c.CAPACITACION[1], k["cap"]],
            ["5", "Asistencia técnica en el manejo de cultivos con riego tecnificado", "Módulo de capacitación", "", f"{c.ASISTENCIA[0]} gbl", c.ASISTENCIA[1], k["asi"]],
            ["", "Costo total de inversión", "", "", "", "", round(k["total"], 2)]]
    D.t("Presupuesto a precios de mercado (S/)", ["Ítem", "Descripción", "Tipo", "Capacidad", "Metrado", "Costo unitario (S/)", "Parcial (S/)"], fil)
    E.pon("COS", {"H20": c.EXPEDIENTE, "D38": t, "G38": cu, "F39": c.CAPACITACION[0], "G39": c.CAPACITACION[1], "F40": c.ASISTENCIA[0], "G40": c.ASISTENCIA[1], "C43": inicio(c.FUENTE_COSTOS, 4)})
    for f in range(22, 37):
        if f not in c.COMUNES:
            E.vacio("COS", "F G", [f])
    D.p(f"Fuente de los costos: {c.FUENTE_COSTOS}.")
    if c.HP:
        D.p(f"La potencia acumulada del equipo de bombeo es de {c.HP} Hp.")
        E.pon("COS", {"C45": c.HP})
    else:
        D.p("El sistema trabaja con la presión que da el desnivel del terreno; no necesita equipo de bombeo.")
        E.vacias.append("COS!C45")
    E.controles.update({"costo-total": round(k["total"], 2), "obras-comunes": round(k["com"], 2), "obras-parcelarias": round(k["par"], 2)})
    E.final["COS!F57"] = round(k["total"], 2)


COMP = ["Estudio definitivo (expediente técnico)", "Instalación de equipos de riego", "Capacitación en operación y mantenimiento", "Asistencia técnica en el manejo de cultivos"]


def s_plazos(c, D, E):
    D.h("Plazos de ejecución")
    D.t("", ["Componente", "Fecha de inicio", "Fecha de término"], [[n, fecha(a), fecha(b)] for n, (a, b) in zip(COMP, c.PLAZOS)])
    for f, (a, b) in zip(range(52, 56), c.PLAZOS):
        E.pon("COS", {f"I{f}": a, f"J{f}": b})


def s_avance(c, D, E):
    D.h("Cronograma de ejecución física")
    n = 4 + max((k for r in c.AVANCE for k, x in enumerate(r[4:], 1) if x), default=0)
    D.t("Porcentaje de avance por periodo", ["Componente", "Año 1, meses 1-3", "Año 1, meses 4-6", "Año 1, meses 7-9", "Año 1, meses 10-12", "Año 2", "Año 3"][: n + 1], [[m, *[pct(x) if x else "" for x in r[:n]]] for m, r in zip(COMP, c.AVANCE)])
    if _G(c, "AVANCE_EN_SOLES", False):
        k = costos(c)
        D.t("Cronograma valorizado (S/)", ["Componente", "Trimestre I", "Trimestre II", "Trimestre III", "Trimestre IV", "Año 2", "Año 3"][: n + 1], [[m, *[round(x * t, 2) if x else "" for x in r[:n]]] for m, r, t in zip(COMP, c.AVANCE, (k["et"], k["com"] + k["par"], k["cap"], k["asi"]))])
    for f, r in zip(range(88, 92), c.AVANCE):
        for q, x in zip("DEFGHI", r):
            E.pon("COS", {f"{q}{f}": pct(x)}) if x else E.vacias.append(f"COS!{q}{f}")


def s_financiamiento(c, D, E):
    D.h("Financiamiento y modalidad de ejecución")
    k, p = costos(c), c.PUBLICO if c.PUBLICO is not None else .8
    D.p(f"El Estado financia el 100 % de las obras comunes" + (f" y el {pct(c.PUBLICO)} del costo de las obras parcelarias" + (", porque todos los beneficiarios conducen 2 hectáreas o menos" if c.PUBLICO == 1 else "") if c.PUBLICO is not None else "") + f". Aporte de los beneficiarios: S/ {rural.num(round(k['par'] * (1 - p), 2))}.")
    E.pon("COS", {"J64": pct(c.PUBLICO)}) if c.PUBLICO is not None else None
    D.p(f"Modalidad de ejecución: {c.MODALIDAD[0]}.")
    E.pon("COS", {"D79": c.MODALIDAD[1]})


def s_oym(c, D, E):
    D.h("Operación, mantenimiento y reposición")
    s, n = oym(c.OYM_SIN, c.BOMBEO_SIN), oym(c.OYM_CON, c.BOMBEO_CON)
    fil = [[x, a, b] for x, a, b in zip(("Mano de obra", "Materiales", "Herramientas"), c.OYM_SIN, c.OYM_CON)]
    if c.BOMBEO_SIN or c.BOMBEO_CON:
        fil.append(["Gastos de impulsión (bombeo)", round(bombeo(c.BOMBEO_SIN), 2), round(bombeo(c.BOMBEO_CON), 2)])
    D.t("Costos anuales de operación y mantenimiento del riego (S/)", ["Insumo", "Sin proyecto", "Con proyecto"], fil + [["Total anual", round(s, 2), round(n, 2)]])
    for q, xs in (("C", c.OYM_SIN), ("H", c.OYM_CON)):
        for f, x in zip((117, 118, 119), xs):
            E.pon("COS", {f"{q}{f}": x})
    for q, b, que in (("D", c.BOMBEO_SIN, "sin proyecto"), ("I", c.BOMBEO_CON, "con proyecto")):
        if not b:
            E.vacio("COS", q, [127, 128, 131, 134, 135])
            continue
        hp, h, d, tar, comb = b
        D.p(f"Bombeo {que}: motor {'eléctrico' if tar else 'a combustión'} de {hp} Hp, que trabaja {h} horas al día durante {d} días al año, " + (f"con una tarifa de S/ {tar} por kWh." if tar else f"con un consumo de {comb[0]} galones por Hp y hora y un precio del combustible de S/ {comb[1]} por galón."))
        E.pon("COS", {**({"D125": hp} if q == "D" else {}), f"{q}127": h, f"{q}128": d, **({f"{q}131": tar} if tar else {f"{q}134": comb[0], f"{q}135": comb[1]})})
        E.vacio("COS", q, [134, 135] if tar else [131])
    if c.REPOSICION:
        D.p(f"Costo de reposición: S/ {rural.num(c.REPOSICION[0])} para {c.REPONE}, en el año {c.REPOSICION[1]} de operación, a cargo de los usuarios.")
        E.pon("COS", {"G107": c.REPOSICION[0], "G109": c.REPOSICION[1]})
    else:
        E.vacio("COS", "G", [107, 109])
    E.controles.update({"om-sin": round(s, 2), "om-con": round(n, 2)})


def _beneficios(c, D, E, par, est, perm, que):
    estac, pe = par
    if estac:
        D.t(f"Cultivos estacionales, {que}", ["Cultivo", "Área (ha)", "Rendimiento (kg/ha)", "Precio en chacra (S/ por kg)", "Costo de producción (S/ por ha)"], [list(x) for x in estac])
        for q, x in zip("CDEFG", estac):
            E.pon("BEN", {f"{q}{est}": cont(x[0]), f"{q}{est + 1}": x[1], f"{q}{est + 2}": x[2], f"{q}{est + 3}": x[3], f"{q}{est + 6}": x[4]})
    for q in "CDEFG"[len(estac):][:2]:
        E.vacio("BEN", q, [est, est + 1, est + 2, est + 3, est + 6])
    for r, x in zip(perm, pe):
        nom = ("Área (ha)", "Rendimiento (kg/ha)", "Precio en chacra (S/ por kg)", "Costo de producción (S/ por ha)")
        if all(not isinstance(v, (list, tuple)) for v in x[1:]):
            D.p(f"Cultivo permanente {que}: {x[0].lower()}, {x[1]} ha, con un rendimiento de {rural.num(x[2])} kg/ha, un precio en chacra de S/ {x[3]} por kg y un costo de producción de S/ {rural.num(x[4])} por ha, iguales todos los años.")
        else:
            D.t(f"Cultivo permanente {que}: {x[0]}", ["Concepto", *[f"Año {k}" for k in range(1, 11)]], [[n, *diez(v)] for n, v in zip(nom, x[1:])])
        E.pon("BEN", {f"B{r}": cont(x[0])})
        for d, v in zip((1, 2, 3, 6), x[1:]):
            todos = any(isinstance(w, (list, tuple)) for w in x[1:])
            for k, col in enumerate(B.ANIOS):
                if k == 0 or todos:
                    E.pon("BEN", {f"{col}{r + d}": diez(v)[k]})
    for r in perm[len(pe):]:
        E.vacias.append(f"BEN!B{r}")


def s_benef_sin(c, D, E):
    D.h("Producción agrícola sin proyecto")
    _beneficios(c, D, E, c.BENEF_SIN, 14, (25, 35), "sin proyecto")


def s_benef_con(c, D, E):
    D.h("Producción agrícola con proyecto")
    _beneficios(c, D, E, c.BENEF_CON, 49, (61, 71), "con proyecto")


def s_rentabilidad(c, D, E):
    D.h("Rentabilidad")
    D.p(f"Con una tasa de descuento de 8 % y diez años de operación, el valor actual neto (VAN) del proyecto es de S/ {rural.num(round(van(c), 2))}.")
    E.controles["van"] = round(van(c), 2)
    E.final["BEN!C103"] = round(van(c), 6)


def s_sostenibilidad(c, D, E):
    D.h("Sostenibilidad")
    D.p(f"Responsable de la operación y mantenimiento: {c.OPERADOR}.")
    D.t("Acuerdos que garantizan la operación y mantenimiento", ["Documento", "Compromiso"], [list(x) for x in c.ACUERDOS])
    E.pon("SOS", {"B11": inicio(c.OPERADOR, 4)})
    E.tabla("SOS", 16, 17, "E F", [(inicio(a, 3), inicio(b, 4)) for a, b in c.ACUERDOS])


def s_riesgos(c, D, E):
    D.h("Gestión del riesgo en contexto de cambio climático")
    if c.PELIGROS:
        D.p("En el área del proyecto se han producido desastres naturales en los últimos diez años.")
        D.t("Peligros y medidas de reducción del riesgo", ["Peligro", "Nivel", "Medida", "Costo (S/)"], [[k, n.capitalize(), m, x if x is not None else "Sin costo adicional"] for k, (n, m, x) in c.PELIGROS.items()])
        E.pon("SOS", {"C24": "X"})
        E.vacias.append("SOS!C23")
    else:
        D.p("El área del proyecto no ha sido afectada por desastres naturales: es una zona segura.")
        E.pon("SOS", {"C23": "X"})
        E.vacias.append("SOS!C24")
    for k, f in PELIGRO.items():
        if k in (c.PELIGROS or {}):
            n, m, x = c.PELIGROS[k]
            E.pon("SOS", {f"D{f}": n, f"E{f}": inicio(m, 4), f"J{f}": x})
        else:
            E.vacio("SOS", "D E J", [f])


def s_ambiente(c, D, E):
    D.h("Certificación ambiental")
    D.p("El proyecto cuenta con la certificación ambiental aprobada por la DGAAA del MIDAGRI." if c.CERTIFICADO else "El proyecto aún no cuenta con la certificación ambiental de la DGAAA; se solicitará con el expediente técnico.")
    E.pon("SOS", {("C51" if c.CERTIFICADO else "C50"): "X"})
    E.vacias.append("SOS!C50" if c.CERTIFICADO else "SOS!C51")
    for n, xs, f0 in (("ejecución", c.IMPACTOS[0], 57), ("operación", c.IMPACTOS[1], 61)):
        if xs:
            D.t(f"Impactos durante la {n}", [f"Impacto negativo durante la {n}", "Medida de mitigación", "Costo (S/)"], [[a, b, x if x is not None else "Incluido en la obra"] for a, b, x in xs])
        E.tabla("SOS", f0, f0 + 2, "C F J", [(inicio(a, 3), inicio(b, 4), x) for a, b, x in xs])


def s_fecha(c, D, E):
    D.h("Fecha de formulación")
    D.p(f"Ficha técnica formulada el {c.FECHA.day} de {MESES[c.FECHA.month - 1].lower()} de {c.FECHA.year}.")
    E.pon("SOS", {"E86": c.FECHA})


IDENTIDAD = [s_nombre, s_brecha, s_institucional, s_ubicacion, s_vias, s_oua, s_fuentes]
DIAGNOSTICO = [s_situacion, s_problema, s_poblacion, s_indicadores, s_involucrados, s_alternativas]
AGUA = [s_horizonte, s_acreditacion, s_oferta, s_clima, s_cedula_sin, s_cedula_con, s_kc]
INVERSION = [s_descripcion, s_presupuesto, s_plazos, s_avance, s_financiamiento, s_oym]
CIERRE = [s_benef_sin, s_benef_con, s_rentabilidad, s_sostenibilidad, s_riesgos, s_ambiente, s_fecha]


# ================================================================== armar un caso
def armar(c, carpeta):
    E = Esperado()
    carpeta.mkdir(exist_ok=True)
    for v in carpeta.iterdir():
        if v.name[:2].isdigit():
            v.unlink()
    faltan = {s.__name__ for s in (*IDENTIDAD, *DIAGNOSTICO, *AGUA, s_tecnico, *INVERSION, *CIERRE)}
    for nombre, titulo, secciones in c.DOCUMENTOS:
        D = Bloques(nombre, titulo, "scan" in nombre.lower())
        for s in secciones:
            s(c, D, E) if callable(s) else D.p(s)
            faltan.discard(getattr(s, "__name__", ""))
        D.guarda(carpeta)
    assert faltan == set(getattr(c, "SIN_SECCION", ())), faltan
    E.conflictos.update(c.CONFLICTOS)
    for k, v in c.CORRIGE.items():  # lo que cambia la fe de erratas
        assert k in E.celdas, k
        E.celdas[k] = v
    E.prohibidos.update(c.PROHIBIDOS)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: fts-riego-tecnificado. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fts-riego-tecnificado/{carpeta.name}\n", encoding="utf-8")
    return E
