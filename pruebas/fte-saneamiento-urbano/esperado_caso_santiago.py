"""Arma caso-santiago/esperado.json: lo que el llenado debe proponer con los documentos del caso «Santiago» (FTE
Saneamiento Urbano, plantilla conocimiento/plantillas/fte-saneamiento-urbano).

Sale de los mismos datos con que generar_caso_santiago.py escribe los documentos (no de lo que propuso la IA).
Formato: pruebas/llenado/evaluar.mjs.

  celdas      lo que debe proponer (la 1.ª opción). Las fe de erratas (tasa de crecimiento, horas de bombeo con proyecto)
              van con el valor corregido.
  conflictos  los 3 conflictos puestos a propósito: antigüedad del reservorio, pago mensual por el agua y tasa de
              percolación del sector de las UBS.
  vacias      lo que los documentos no dan (quién formuló la ficha, ingreso de Santa Dominguita, código de la UP, todo lo
              de la planta de tratamiento de aguas residuales, acarreo, alternativa 3, filas que sobran…).
  prohibidos  las trampas: el dato que corrigió la fe de erratas, datos de la alternativa 2, utilidad e IGV, el parcial
              en vez del costo unitario…
  controles   ids de plantilla.json (llenado.controles) con el total que traen los documentos.
  final       celdas con fórmula: se miran con --final (comprobadas llenando la ficha en blanco con lo esperado y
              recalculándola con Collabora).

Los ids son «<código de hoja>!<celda>» (celda sola en la hoja principal «Aspectos Generales»).

Uso:  python pruebas/fte-saneamiento-urbano/esperado_caso_santiago.py
"""
import datetime
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_santiago as g  # noqa: E402

HOJAS = {"(principal)": "Aspectos Generales", "AREA": "Área de Estudio e Influencia", "UPAP": "UP Agua Potable", "UPAS": "UP Alcantarillado - Tratamiento",
         "PELI": "Exp UP a peligros", "GEST": "Diagnóstico de Gestión Operativ", "POBL": "Diagnóstico de la Población", "DEMA": "Estimación de la Demanda",
         "OFER": "Estimación de la Oferta", "ALTE": "Alternativa Técnica", "INVE": "Costos de inversión", "OYM": "Costos de O&M",
         "FLUJ": "Flujo de Costos a Precio de Mer", "BENE": "Beneficio social", "PSOC": "Costos a precios sociales", "EVAL": "Evaluación social",
         "SOST": "Sostenibilidad", "MML": "Matriz ML"}

cont = lambda t: {"~": t}  # noqa: E731
inicio = lambda t, n=3: cont(" ".join(str(t).split()[:n]).rstrip(",;:"))  # noqa: E731  (texto libre: cómo empieza)
fecha = lambda d: d.strftime("%d/%m/%Y")  # noqa: E731
celdas, vacias, prohibidos, conflictos, final = {}, [], {}, {}, {}


def pon(hoja, datos, destino=celdas):
    for c, v in datos.items():
        if v is None or v == "":
            continue
        cid = f"{hoja}!{c}" if hoja else c
        assert destino is not celdas or cid not in celdas, cid
        destino[cid] = fecha(v) if isinstance(v, datetime.date) else v


def fila(hoja, f, cols, valores):
    cols = cols.split()
    assert len(cols) == len(valores), (hoja, f, len(cols), len(valores))
    pon(hoja, {f"{c}{f}": v for c, v in zip(cols, valores)})


def vacio(hoja, cols, filas):
    vacias.extend(f"{hoja}!{c}{f}" if hoja else f"{c}{f}" for f in filas for c in cols.split())


# ================================================================== 1. aspectos generales (01; la UEI, solo en la resolución 06)
pon("", {"I9": "GOBIERNO REGIONAL", "I10": cont("Regional de Ica"), "I11": cont("Unidad Formuladora"), "I12": cont("Huamaní Legua"),
         "I16": "GOBIERNO REGIONAL", "I17": cont("Regional de Ica"), "I18": cont("Subgerencia de Obras"), "I19": cont("Anicama Pecho"),
         "C28": cont("AMPLIACIÓN Y MEJORAMIENTO DEL SERVICIO DE AGUA POTABLE")})
vacias.append("I13")  # nadie figura como responsable de formular: no es la responsable de la UF
pon("", {"I13": [cont("Huamaní"), cont("Anicama")], "I17": [cont("EPS"), cont("Aguas del Valle")], "I18": [cont("EPS"), cont("Aguas del Valle")]}, prohibidos)
for k, s in enumerate(g.SISTEMAS):
    fila("", 32 + k, "C I N", s)
for k, loc in enumerate(g.LOCALIDADES):
    fila("", 39 + k, "D G K N R", ("ICA", "ICA", "SANTIAGO", cont(g.corto(loc)), g.UBIGEO))
vacio("", "C I N", [35])  # la planta de tratamiento no se interviene
vacio("", "D G K N R", [42])
vacias.append("C45")

# ================================================================== 2.1 (04, foto 03, taller 05)
pon("AREA", {"AF13": g.REGION, "AF22": g.REGION, "O48": "NO"})
for k, (suelo, alt, temp, prec, hum) in enumerate(g.FISICO.values()):
    fila("AREA", 34 + k, "N Q U W Z AD", (inicio(suelo, 2), alt, [temp, temp.replace("-", " - "), temp.replace("-", " a ")], prec, hum, cont("SENAMHI")))
for k, (nom, fe, q, qmin, cota, e, n, uso, sn, doc, cal) in enumerate(g.FUENTES):
    fila("AREA", 42 + k, "C I K L M O Q T W AB", (cont(nom.split()[-1]), fe, q, qmin, cota, e, n, uso, sn, "*"))
    if sn == "SI":
        pon("AREA", {f"X{42 + k}": cont(doc.split("N° ")[1][:9])})
    # El documento del pozo P-3 no se anota: está «en trámite» (vacío o esa nota).
for k, (p, ant, fr, inte, gr, cam, car, expo, up) in enumerate(g.PELIGROS):
    fila("AREA", 54 + k, "C G H L O S T", (p, ant, fr, inte, gr, cam, inicio(car) if car else None))
    marca = {"Bajo": "G", "Medio": "I", "Alto": "K"}[expo]
    pon("PELI", {f"{marca}{10 + k}": "X", f"M{10 + k}": up})
    vacio("PELI", " ".join(c for c in "GIK" if c != marca), [10 + k])
vacio("AREA", "N Q U W Z AD", [37])
vacio("AREA", "C I K L M O Q T W X AB", [45])
vacio("AREA", "C G H L O S T", [58])
vacio("AREA", "C", [28])
vacio("PELI", "G I K M", [14])

# ================================================================== 2.2.1 a 2.2.7 (02, 04, 05)
for k, (serv, nom, e, n, anp, arq, inun) in enumerate(g.UPS):
    fila("UPAP", 11 + k, "E L W X Z AF AJ AM", (serv, nom, e, n, cont("Santiago"), anp, arq, inun))
    fila("PELI", 23 + k, "I K M O Q S", g.VULNERABILIDAD[k])
vacio("UPAP", "T", range(11, 14))
vacio("UPAP", "E L W X Z AF AJ AM", [13, 14])  # la PTAR de Yaurilla es de otra UP; no hay UBS existentes
vacio("PELI", "I K M O Q S", [25])
nf, tipo, nombres, sist = g.UP_AGUA_FUENTES
fila("UPAP", 29, "E L N Q AC", (cont("Agua Potable"), nf, tipo, cont("P-1"), sist))
vacio("UPAP", "E L N Q AC", [30])
for k, a in enumerate(g.ACTIVOS_AGUA):
    act, um, c, umd, cd, suelo, fre, fal, ant, est, op, lug, doc, e, n, desc = a
    fila("UPAP", 42 + k, "C H I K L M N O Q R T W Y AA AC", (act, um, c, umd, cd, inicio(suelo, 2), fre, fal, est, op, inicio(lug, 2), doc, e, n, inicio(desc)))
    if act == "Reservorio":
        conflictos[f"UPAP!P{42 + k}"] = [ant, g.RESERVORIO_TALLER]  # CONFLICTO 1
    else:
        pon("UPAP", {f"P{42 + k}": ant})
vacio("UPAP", "C H I K L M P Q T Y AA AC", [42 + len(g.ACTIVOS_AGUA), 65, 88])
fila("UPAS", 11, "C E F G H I J K L M", (cont("Alcantarillado Sanitario"), cont("Santiago"), *g.UP_ALC[2:9], inicio(g.UP_ALC[9])))
vacio("UPAS", "C E F G H I J K L M", [12])
for k, a in enumerate(g.ACTIVOS_ALC):
    fila("UPAS", 22 + k, "C E F G H I J K L M N O P Q R", (*a[:5], inicio(a[5], 2), *a[6:14], inicio(a[14])))
vacio("UPAS", "C E F G H L P Q R", [22 + len(g.ACTIVOS_ALC), 32])
vacio("UPAS", "C D E F G K N O P", [46])  # 2.2.4: la planta de tratamiento no es de esta UP ni se interviene
vacio("UPAS", "C E F G", [55])
vacio("UPAS", "C F G H I J N O P", [65, 72])
u = g.AREA_UBS
fila("UPAS", 83, "C F G I", (cont("Santa Dominguita"), u[1], u[2], inicio(u[4], 2)))
conflictos["UPAS!H83"] = [u[3], g.PERCOLACION_TALLER]  # CONFLICTO 3
vacio("UPAS", "C F G H I", [84])
# 2.2.5 b) no se anota: hoy solo hay letrinas de hoyo seco, que no están en la lista de la celda; lo que no puede ir es una UBS.
pon("UPAS", {"C92": ["UBS con arrastre hidráulico", "UBS sin arrastre hidráulico (compostera)", "UBS colectivo"]}, prohibidos)

# ================================================================== 2.2.8 gestión (02; conflicto con 09)
for k, s in enumerate(g.GESTION):
    fila("GEST", 12 + k, "C E F G H I K L M N O P R", (*s[:6], *s[7:13], inicio(s[13])))
conflictos["GEST!J12"] = [g.GESTION[0][6], g.PAGO_AGUA_ENCUESTA]  # CONFLICTO 2
pon("GEST", {"J13": g.GESTION[1][6]})
vacio("GEST", "C E F G H I J K L R", [14])
pon("GEST", {"E22": g.POB_24H, "G22": g.VIV_CLORO})
for clave_m, ini in (("agua", 35), ("alc", 56)):
    for k, m in enumerate(g.MANTENIMIENTO[clave_m]):
        fila("GEST", ini + k, "C F G I J K", (m[0], inicio(m[1]), inicio(m[2]), m[3], m[4], inicio(m[5])))
    vacio("GEST", "C F G I J K", [ini + len(g.MANTENIMIENTO[clave_m])])
vacio("GEST", "C F G I J K", [71, 83])

# ================================================================== 2.3 a 2.6 (02, 05, 01)
pon("POBL", {"M11": g.ANIO_BASE, "K18": g.TASA, "K21": g.VIV_CLORO, "K22": g.HORAS_HOY, **{f"M{f}": v for f, v in g.FUENTES_DATO.items()}})
pon("POBL", {"K18": [g.TASA_DICE]}, prohibidos)  # FE DE ERRATAS
for k, cp in enumerate(g.LOCALIDADES):
    pon("POBL", {f"G{27 + k}": g.POB[cp], f"I{27 + k}": g.VIV[cp], f"K{27 + k}": g.INGRESO[cp], f"M{27 + k}": g.FUENTE_LOCALIDAD[cp]})
    # Santa Dominguita no tiene agua ni alcantarillado: 0 o vacío son correctos, así que sus filas de acceso no se anotan.
    pon("POBL", {f"{c}{f + k}": v[cp] or None for c, f, v in (("L", 58, g.AGUA_POB), ("R", 58, g.AGUA_VIV), ("L", 68, g.SAN_POB), ("R", 68, g.SAN_VIV))})
vacias.append("POBL!K29")  # el ingreso de Santa Dominguita no se levantó
pon("POBL", {"K29": [g.INGRESO[g.STGO], g.INGRESO[g.VENTA]]}, prohibidos)
vacio("POBL", "G I K M", [30])
vacio("POBL", "L R", [61, 71])
pon("POBL", dict(zip(("K38", "K39", "K40"), g.CISTERNA)))
vacio("POBL", "H J L N", [46, 47, 48, 49])  # nadie acarrea
for k, (inv, pos, inte, estr, comp) in enumerate(g.INVOLUCRADOS):
    fila("POBL", 76 + k, "C G J P T", (inicio(inv), pos, inicio(inte), inicio(estr), inicio(comp)))
vacio("POBL", "C G J P T", [81, 82])
pon("POBL", {"F87": cont("limitado acceso y baja continuidad"), "F101": cont("diarreicas"), "F107": cont("acceso continuo"), "F119": cont("enfermedades diarreicas"),
             "C139": cont("Achirana")})
for s, c in (("agua", "F"), ("alc", "J"), ("ubs", "R"), ("gestion", "V")):
    for arbol, f1, f2 in ((g.CAUSAS, 92, 95), (g.MEDIOS, 111, 113)):
        pon("POBL", {f"{c}{f1}": inicio(arbol[s][0], 3), **{f"{c}{f2 + i}": inicio(x, 3) for i, x in enumerate(arbol[s][1])}})
        vacias.extend(f"POBL!{c}{f2 + i}" for i in range(len(arbol[s][1]), 5))
vacio("POBL", "N", [92, 95, 96, 111, 113, 114])  # tratamiento de aguas residuales
for alt, f in ((1, 125), (2, 130)):
    fila("POBL", f, "D G L", (cont("agua potable"), cont("Agua Potable"), cont("P-3") if alt == 1 else cont("Achirana")))
    fila("POBL", f + 1, "D G L", (cont("alcantarillado"), cont("Alcantarillado"), cont("colectores") if alt == 1 else "*"))
    # Las UBS van en la fila f+2 o f+3 (el formato las pone de ejemplo en la 4.ª) y los intangibles pueden ir o no: no se anotan.
pon("POBL", {"L125": [cont("Achirana")], "L130": [cont("P-3")]}, prohibidos)
pon("POBL", {"P146": g.BRECHA["agua"], "P147": g.BRECHA["san"], "P153": g.BRECHA["cloro"], "P155": g.BRECHA["horas"]})
# POBL!L149 y P149 (aguas residuales) no se anotan: el proyecto no trata aguas residuales (0 o vacío).

# ================================================================== 3.1 a 3.3 (04)
pon("DEMA", {"F8": g.MESES_EJECUCION, "J8": g.FUNCIONAMIENTO})
pon("DEMA", {"F8": [g.MESES_OBRA, g.MESES_EJECUCION - g.MESES_OBRA, 1]}, prohibidos)  # son 14 meses con el expediente técnico
for f, _rot, _pct, sin, con in g.DEMANDA:
    if f not in (23, 25):  # la cobertura actual de agua la calcula la ficha; la de UBS es 0 hoy (0 o vacío)
        pon("DEMA", {f"H{f}": sin})
    pon("DEMA", {f"J{f}": con})
pon("DEMA", {"J30": [g.BOMBEO_CON_DICE]}, prohibidos)  # FE DE ERRATAS
for k, (cm, sm, alc, ccm, csm) in enumerate(g.CONEXIONES.values()):
    pon("DEMA", {f"R{16 + 2 * k}": cm, f"R{17 + 2 * k}": sm, f"T{16 + 2 * k}": alc, f"Z{17 + 3 * k}": ccm, f"Z{18 + 3 * k}": csm})
for f, _rot, act, opt in g.OFERTA:
    pon("OFER", {f"H{f}": act, f"J{f}": opt})
# OFER!H14:J15 (planta y conducción de agua), H29:J30 (planta de aguas residuales y emisor) y H36:J36 (UBS) no se anotan: no existen (0 o vacío).

# ================================================================== 3.5 (04), 3.6.1 (07) y 3.6.3 / 3.6.4 (08)
for s, f in (("agua", 10), ("alc", 13), ("ubs", 19)):
    loc, tam, tec, plan = g.ANALISIS_TECNICO[s]
    pon("ALTE", {f"G{f}": inicio(loc, 4), f"G{f + 1}": inicio(tam, 3), f"G{f + 2}": inicio(tec, 3), f"N{f}": inicio(plan, 3)})
vacio("ALTE", "G", [16, 17, 18])
vacio("ALTE", "N", [16])
pon("INVE", {"M9": g.GG, "Q80": g.CONTROL_CONCURRENTE, "I93": g.PERIODO})
# INVE!N9 y P9 no se anotan: por administración directa van vacíos o en 0 %. Lo que no puede ir es una utilidad o el IGV.
pon("INVE", {"N9": [0.05, 0.08, 0.1, g.GG], "P9": [0.18]}, prohibidos)
pon("INVE", {"I93": ["Trimestre", "Mes"]}, prohibidos)
PER = "IJKLMNOP"
FIN_SECCION = {"agua": 115, "alc": 125, "ubs": 138, "int": 144}
for s, alte, inve, fis, fin, tot in (("agua", 27, 12, 95, 160, 11), ("alc", 50, 35, 115, 181, 34), ("ubs", 80, 57, 135, 203, 56), ("int", 99, 61, 139, 207, None)):
    if tot:
        pon("INVE", {f"J{tot}": g.MITIGACION[s], f"K{tot}": g.FLETE[s]})
    ini, ter = g.FECHAS_FISICAS[s]
    pon("INVE", {f"G{fis}": ini, f"H{fis}": ter})
    for k, (nat, comp, um, cant, cu, factor, umf, cf, umd, cd, mat, doc, av, fi, ft) in enumerate(g.COMP[s]):
        pon("INVE", {f"D{inve + k}": nat, f"E{inve + k}": comp, f"F{inve + k}": [um, cont(um[:5])], f"G{inve + k}": cant, f"H{inve + k}": cu})
        pon("INVE", {f"{c}{fis + k}": a for c, a in zip(PER, av) if a})
        pon("ALTE", {f"C{alte + k}": nat, f"E{alte + k}": comp, f"G{alte + k}": factor, f"I{alte + k}": umf, f"J{alte + k}": cf})
        if s != "int":
            pon("ALTE", {f"K{alte + k}": umd, f"L{alte + k}": cd, f"M{alte + k}": mat if mat == '1/2"' else inicio(mat, 3), f"O{alte + k}": inicio(doc, 3)})
            pon("INVE", {f"G{fin + k}": fi, f"H{fin + k}": ft})
        if cant > 1:  # el parcial de la fila no es el costo unitario
            pon("INVE", {f"H{inve + k}": [g.r2(cant * cu)]}, prohibidos)
    n = len(g.COMP[s])
    vacio("INVE", "D E F G H", [inve + n])
    vacio("ALTE", "C E G I J", [alte + n])
    vacio("INVE", " ".join(PER), list(range(fis + n, FIN_SECCION[s])))  # el cronograma no sigue con los componentes de otro sistema
pon("INVE", {"G207": g.COMP["int"][0][13]})
# Los componentes de la alternativa 2 (canal La Achirana) no entran en el presupuesto ni en las metas.
for k, c in enumerate(g.COMP_ALT2):
    pon("INVE", {f"E{12 + k}": [c[1]]}, prohibidos)
    pon("ALTE", {f"E{27 + k}": [c[1]]}, prohibidos)
# Tratamiento de aguas residuales: nada.
vacio("INVE", "D E F G H", [46])
vacio("INVE", "J K", [45])
vacio("INVE", " ".join(PER), range(125, 135))
vacio("INVE", "G H", [125, 192])
vacio("ALTE", "C E G I J K L M O", [64])
for k, ((f1, f2, f3), (_rot, um, cant, cu, av, ini, ter)) in enumerate(zip(((69, 146, 214), (70, 147, 215), (72, 149, 217), (73, 150, 218), (75, 152, 220), (77, 154, 222)), g.INDIRECTOS)):
    pon("INVE", {f"F{f1}": [um, cont(um)], f"G{f1}": cant, f"H{f1}": cu, f"G{f2}": ini, f"H{f2}": ter, f"G{f3}": ini, f"H{f3}": ter})
    pon("INVE", {f"{c}{f2}": a for c, a in zip(PER, av) if a})

# ================================================================== 3.7 (09)
for (s, nom, f0), filas in g.OYM.items():
    con_cols = "F H I" if s == "ubs" else "F G I"  # en las UBS el costo unitario va en la columna H
    for k, par in enumerate(filas):
        if not par:
            vacio("OYM", f"{con_cols} L M N", [f0 + k])
            continue
        for cols, trio in ((con_cols, par[0]), ("L M N", par[1])):
            if trio:
                fila("OYM", f0 + k, cols, trio)
            else:
                vacio("OYM", cols, [f0 + k])
pon("OYM", {"G17": [g.OYM_ALT2[17][1]], "G19": [g.OYM_ALT2[19][1]]}, prohibidos)  # alternativa 2
pon("OYM", {"F43": g.PRECIO_CLORO, "J143": g.N_UBS})
# OYM!O143 (UBS sin proyecto) no se anota: hoy no hay UBS (0 o vacío).

# ================================================================== 4.1 a 4.5 (09)
pon("BENE", {"H12": g.ABASTECIMIENTO, "H40": "CONECTADOS CON MEDICIÓN", "I45": g.TARIFA, "F79": "CONECTADOS CON MEDICIÓN"})
pon("BENE", {"H12": ["POR ACARREO DESDE LA FUENTE", "POR CAMIÓN CISTERNA/PAGO POR VOLUMEN DE AGUA + ACARREO "], "I45": [g.PAGO_AGUA_ENCUESTA, g.GESTION[0][6]]}, prohibidos)
vacio("BENE", "J", [29, 30, 31, 32])
vacio("BENE", "I", [49, 52])  # son de los conectados sin medición
vacio("BENE", "M", range(89, 109))
# BENE!S28:S30 (valor social del tiempo) no se anotan: sin acarreo no se usan y los documentos no los traen.
for s, f in (("agua", 12), ("alc", 20), ("ubs", 36), ("int", 44)):
    for k, (m, (_r, fc)) in enumerate(zip(g.DESAGREGADO[s], g.FACTORES)):
        if m:
            pon("PSOC", {f"G{f + k}": m, f"J{f + k}": fc})
vacio("PSOC", "G", range(28, 34))  # tratamiento de aguas residuales
pon("PSOC", {f"J{f}": g.FC_INDIRECTOS for f in range(52, 56)})
for f in (75, 84, 91, 162, 170, 177, 189, 196):
    for k in (1, 2, 3, 4):
        pon("PSOC", {f"G{f + k}": g.FACTORES[k][1]})
        if f < 189:  # las UBS no tienen costos sin proyecto
            pon("PSOC", {f"N{f + k}": g.FACTORES[k][1]})
    # E y M de bienes transables y combustible no se anotan: el 09 dice que no hay, 0 o vacío son correctos.
pon("PSOC", {"H104": g.FACTORES[1][1]})
e2, e1 = g.EVAL[2], g.EVAL[1]
pon("EVAL", {"Q13": g.TSD, "K46": g.TSD, "J77": g.r2(e2["inversion"]), "J79": g.r2(e2["social"]), "J81": g.r2(e2["van"]), "J83": round(e2["tir"], 4), "J85": g.r2(e2["ice"])})
pon("EVAL", {"J77": [g.r2(e1["inversion"])], "J79": [g.r2(e1["social"])], "J81": [g.r2(e1["van"])], "J85": [g.r2(e1["ice"])]}, prohibidos)
vacio("EVAL", "L", [77, 79, 81, 83, 85])

# ================================================================== 4.6 a 4.9 (06, 09)
pon("SOST", {"I13": g.TSD, **{f"E{14 + a}": v for a, v in g.REPOSICION.items()}, "C46": cont("Aguas del Valle de Ica"), "H52": "X", "O52": "X"})
# Los demás años: el 09 dice que no hay reposición (0 o vacío); lo que no puede ir es un monto de otro año.
pon("SOST", {f"E{14 + a}": sorted(set(g.REPOSICION.values())) for a in range(1, 21) if a not in g.REPOSICION}, prohibidos)
vacio("SOST", "H", [53, 54, 55, 56])
vacio("SOST", "O", [53, 54, 55, 56])
for k, (tipo, desc, prob, imp, mit) in enumerate(g.RIESGOS):
    fila("SOST", 60 + k, "C F I K L", (cont(tipo), inicio(desc), prob, imp, inicio(mit)))
for k, t in enumerate(g.IMPACTOS_EJEC):
    pon("SOST", {f"E{68 + k}": inicio(t)})
pon("SOST", {"I68": inicio(g.MITIGACION_EJEC)})
for k, (imp, mit, costo) in enumerate(g.IMPACTOS_FUNC):
    fila("SOST", 72 + k, "E I N", (inicio(imp), inicio(mit), costo))

# ================================================================== 4.10 y 4.11 (09)
pon("MML", {f"J{f}": inicio(t, 4) for f, t in g.INDICADORES.items()})
vacias.append("MML!J13")  # tratamiento de aguas residuales
for k, (acc, ind) in enumerate(g.ACCIONES):
    fila("MML", 16 + k, "D J", (inicio(acc, 4), inicio(ind, 3)))
vacio("MML", "D J", [16 + len(g.ACCIONES)])
pon("MML", {"C39": "*"})

# ================================================================== celdas calculadas (--final)
pon("INVE", {"Q11": g.INV[1]["agua"][2], "Q34": g.INV[1]["alc"][2], "Q56": g.INV[1]["ubs"][2], "Q60": g.INV[1]["int"][2],
             "Q79": g.TOTAL_SIN_CC[1], "Q81": g.TOTAL[1]}, final)
pon("OYM", {"J37": g.OYM_AGUA, "O37": g.OYM_AGUA_SIN, "J122": g.OYM_SAN, "O122": g.OYM_SAN_SIN, "J146": g.OYM_UBS}, final)
pon("POBL", {"K14": g.POB_TOTAL, "K15": g.VIV_TOTAL, "N146": g.BRECHA["agua"], "N147": g.BRECHA["san"]}, final)
pon("DEMA", {"H23": 0.8}, final)
pon("EVAL", {c: e1[k] for c, k in (("R37", "van"), ("R38", "tir"), ("L72", "ice"), ("H77", "inversion"), ("H79", "social"))}, final)
pon("SOST", {"L37": e1["tarifa_total"], "L40": e1["tarifa_om"]}, final)

CONTROLES = {"inversion-total": g.r2(g.TOTAL[1]), "inversion-agua": g.r2(g.INV[1]["agua"][2]), "inversion-alcantarillado": g.r2(g.INV[1]["alc"][2]),
             "oym-agua": g.OYM_AGUA, "oym-saneamiento": g.OYM_SAN, "oym-agua-sin": g.OYM_AGUA_SIN, "oym-saneamiento-sin": g.OYM_SAN_SIN,
             "poblacion": g.POB_TOTAL, "van": g.r2(e1["van"]), "ice": g.r2(e1["ice"])}
# «inversion-ptar» no va: el proyecto no interviene el tratamiento de aguas residuales.

# ================================================================== salida
vacias = [v for v in dict.fromkeys(vacias) if v not in celdas and v not in conflictos]
prohibidos = {k: v for k, v in prohibidos.items() if k not in conflictos}
for k, v in prohibidos.items():
    assert not (k in celdas and isinstance(v, list) and celdas[k] in v), ("prohibido igual a lo esperado", k, v)
salida = {"plantilla": "fte-saneamiento-urbano", "caso": "Agua potable por bombeo, alcantarillado y UBS en Santiago, Ica (Gobierno Regional de Ica)",
          "celdas": celdas, "conflictos": conflictos, "vacias": vacias, "prohibidos": prohibidos, "controles": CONTROLES, "final": final, "hojas": HOJAS}
destino = AQUI / "caso-santiago" / "esperado.json"
destino.parent.mkdir(exist_ok=True)
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    por_hoja = {}
    for cid in celdas:
        cod = cid.split("!")[0] if "!" in cid else "(principal)"
        por_hoja[cod] = por_hoja.get(cod, 0) + 1
    print(f"{destino}: {len(celdas)} celdas, {len(conflictos)} conflictos, {len(vacias)} vacías, {len(prohibidos)} prohibidos, {len(final)} finales, {len(CONTROLES)} controles")
    print("celdas por hoja: " + "; ".join(f"{k} {v}" for k, v in por_hoja.items()))
