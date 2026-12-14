"""Arma caso-celendin/esperado.json: lo que el llenado debe proponer con los documentos del caso «Celendín» (FTE
Saneamiento Urbano, plantilla conocimiento/plantillas/fte-saneamiento-urbano).

Sale de los mismos datos con que generar_caso_celendin.py escribe los documentos (no de lo que propuso la IA).
Formato: pruebas/llenado/evaluar.mjs.

  celdas      lo que debe proponer (la 1.ª opción). Las fe de erratas (pérdidas con proyecto, caudal mínimo del río
              Grande) van con el valor corregido.
  conflictos  los 3 conflictos puestos a propósito: población de Pallac, ingreso familiar de la ciudad y capacidad
              actual de la planta de agua potable.
  vacias      lo que los documentos no dan (responsable de la UEI, código de la UP, UBS, horas de
              bombeo, alternativa 3, filas que sobran…).
  prohibidos  las trampas: el dato que corrigió la fe de erratas, datos de la otra alternativa, avance en porcentaje…
  controles   ids de plantilla.json (llenado.controles) con el total que traen los documentos.
  final       celdas con fórmula: se miran con --final (comprobadas llenando la ficha en blanco con lo esperado y
              recalculándola con Collabora).

Los ids son «<código de hoja>!<celda>» (celda sola en la hoja principal «Aspectos Generales»).

Uso:  python pruebas/fte-saneamiento-urbano/esperado_caso_celendin.py
"""
import datetime
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_celendin as g  # noqa: E402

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


# ================================================================== 1. aspectos generales (01)
pon("", {"I9": "GOBIERNO LOCAL", "I10": cont("Provincial de Celend"), "I11": cont("Unidad Formuladora"), "I12": cont("Aliaga Rabanal"), "I13": cont("Chávarri Pereyra"),
         "I16": "GOBIERNO LOCAL", "I17": cont("Provincial de Celend"), "I18": cont("Desarrollo Urbano"), "C28": cont("AMPLIACIÓN Y MEJORAMIENTO DE LOS SISTEMAS DE AGUA POTABLE")})
for k, s in enumerate(g.SISTEMAS):
    fila("", 32 + k, "C I N", s)
for k, n in enumerate(("Ciudad de Celend", "Pallac")):
    fila("", 39 + k, "D G K N R", ("CAJAMARCA", "CELENDÍN", "CELENDÍN", [cont(n), cont("Celend")] if k == 0 else cont(n), g.UBIGEO))
vacias.append("I19")
pon("", {"I19": [cont("Aliaga"), cont("Chávarri")]}, prohibidos)
vacio("", "C I N", [35])
vacio("", "D G K N R", [41, 42])
vacias.append("C45")

# ================================================================== 2.1 (03, 06)
pon("AREA", {"AF13": g.REGION, "AF22": g.REGION, "O48": "SI"})
for k, (suelo, alt, temp, prec, hum) in enumerate(g.FISICO.values()):
    fila("AREA", 34 + k, "N Q U W Z AD", (inicio(suelo, 2), alt, [temp, temp.replace("-", " - "), temp.replace("-", " a ")], prec, hum, cont("SENAMHI")))
for k, (nom, fe, q, qmin, cota, e, n, uso, sn, doc, cal) in enumerate(g.FUENTES):
    fila("AREA", 42 + k, "C I K L M O Q T W X AB", (cont(nom), fe, q, qmin, cota, e, n, uso, sn, cont(doc.split("N° ")[1][:8]), cont("coliformes")))
pon("AREA", {"L42": [g.Q_MIN_RIO_DICE]}, prohibidos)  # FE DE ERRATAS
for k, (p, ant, fr, inte, gr, cam, car, expo, up) in enumerate(g.PELIGROS):
    fila("AREA", 54 + k, "C G H L O S T", (p, ant, fr, inte, gr, cam, inicio(car) if car else None))
    marca = {"Bajo": "G", "Medio": "I", "Alto": "K"}[expo]
    pon("PELI", {f"{marca}{10 + k}": "X", f"M{10 + k}": up})
    vacio("PELI", " ".join(c for c in "GIK" if c != marca), [10 + k])
vacio("AREA", "N Q U W Z AD", [36, 37])
vacio("AREA", "C I K L M O Q T W X AB", [44, 45])
vacio("AREA", "C G H L O S T", [58])
vacio("AREA", "C", [28])
vacio("PELI", "G I K M", [14])

# ================================================================== 2.2.1 a 2.2.7 (02, 05)
for k, (serv, nom, e, n, anp, arq, inun) in enumerate(g.UPS):
    fila("UPAP", 11 + k, "E L W X Z AF AJ AM", (serv, nom, e, n, cont("Celend"), anp, arq, inun))
    fila("PELI", 23 + k, "I K M O Q S", g.VULNERABILIDAD[k])
vacio("UPAP", "T", range(11, 15))
vacio("UPAP", "E L W X Z AF AJ AM", [14, 15])
nf, tipo, nombres, sist = g.UP_AGUA_FUENTES
fila("UPAP", 29, "E L N Q AC", (cont("Agua Potable"), nf, tipo, cont("Quintilla"), sist))
vacio("UPAP", "E L N Q AC", [30])
for k, a in enumerate(g.ACTIVOS_AGUA):
    act, um, c, umd, cd, suelo, fre, fal, ant, est, op, lug, doc, e, n, desc = a
    fila("UPAP", 42 + k, "C H I K L M N O P Q R T W Y AA AC", (act, um, c, umd, cd, inicio(suelo, 2), fre, fal, ant, est, op, inicio(lug, 2), doc, e, n, inicio(desc)))
vacio("UPAP", "C H I K L M P Q T Y AA AC", [50, 65, 88])
fila("UPAS", 11, "C E F G H I J K L M", (cont("Alcantarillado Sanitario"), cont("Celend"), *g.UP_ALC[2:9], inicio(g.UP_ALC[9])))
for k, a in enumerate(g.ACTIVOS_ALC):
    fila("UPAS", 22 + k, "C E F G H I J K L M N O P Q R", (*a[:5], inicio(a[5], 2), *a[6:14], inicio(a[14])))
vacio("UPAS", "C E F G H L P Q R", [25, 32])
t = g.UP_PTAR
fila("UPAS", 46, "C D E F G H I J K L M N O P", (t[0], t[1], cont("Celend"), t[3], t[4], inicio(t[5], 2), *t[6:13], inicio(t[13])))
r = g.RECEPTOR
fila("UPAS", 55, "C E F G H I J K L", (cont("Río Chico"), cont("Celend"), *r[2:8], inicio(r[8])))
for k, a in enumerate(g.ACTIVOS_PTAR):
    fila("UPAS", 65 + k, "C F G H I J K L M N O P", (*a[:11], inicio(a[11])))
# El 05 describe la misma planta con otras palabras: las dos descripciones son ciertas.
celdas["UPAS!P65"] = [inicio(g.ACTIVOS_PTAR[0][11]), cont("Tanque Imhoff colapsado")]
vacio("UPAS", "C D F K", [47])
vacio("UPAS", "C F G H I J N O P", [67, 72])
vacio("UPAS", "C F G H I", [83])
vacio("UPAS", "C F G H I J K", [92])

# ================================================================== 2.2.8 gestión (02)
for k, s in enumerate(g.GESTION):
    fila("GEST", 12 + k, "C E F G H I J K L M N O R", (*s[:12], inicio(s[12])))
# GEST!P12:P13 y DEMA!R24:R25, T24, Z29:Z30 (usuarios industriales) no se anotan: «No hay usuarios industriales» (02) admite 0 o vacío.
vacio("GEST", "C E F G H I J K L R", [14])
pon("GEST", {"E22": g.POB_24H, "G22": g.VIV_CLORO})
for clave_m, ini in (("agua", 35), ("alc", 56), ("ptar", 71)):
    for k, m in enumerate(g.MANTENIMIENTO[clave_m]):
        fila("GEST", ini + k, "C F G I J K", (m[0], inicio(m[1]), inicio(m[2]), m[3], m[4], inicio(m[5])))
    vacio("GEST", "C F G I J K", [ini + len(g.MANTENIMIENTO[clave_m])])
vacio("GEST", "C F G I J K", [83])

# ================================================================== 2.3 a 2.6 (02, 05; conflictos con 01)
pon("POBL", {"M11": g.ANIO_BASE, "K18": g.TASA, "K21": g.VIV_CLORO, "K22": g.HORAS_HOY, **{f"M{f}": v for f, v in g.FUENTES_DATO.items()}})
for k, cp in enumerate((g.CIUDAD, g.PALLAC)):
    pon("POBL", {f"I{27 + k}": g.VIV[cp], f"M{27 + k}": "Padrón de Usuarios", f"L{58 + k}": g.AGUA_POB[cp], f"R{58 + k}": g.AGUA_VIV[cp],
                 f"L{68 + k}": g.SAN_POB[cp], f"R{68 + k}": g.SAN_VIV[cp]})
pon("POBL", {"G27": g.POB[g.CIUDAD], "K28": g.INGRESO[g.PALLAC]})
conflictos["POBL!G28"] = [g.POB[g.PALLAC], g.POB_PALLAC_INEI]  # CONFLICTO 1
conflictos["POBL!K27"] = [g.INGRESO[g.CIUDAD], g.INGRESO_CIUDAD_INEI]  # CONFLICTO 2
vacio("POBL", "G I K M", [29, 30])
vacio("POBL", "L R", [60, 61, 70, 71])
pon("POBL", dict(zip(("K38", "K39", "K40"), g.CISTERNA)))
for f, quien in ((46, "Madre"), (48, "Hijos mayores")):
    fila("POBL", f, "H J L N", g.ACARREO[quien])
vacio("POBL", "H J L N", [47, 49])
for k, (inv, pos, inte, estr, comp) in enumerate(g.INVOLUCRADOS):
    fila("POBL", 76 + k, "C G J P T", (inicio(inv), pos, inicio(inte), inicio(estr), inicio(comp)))
vacio("POBL", "C G J P T", [81, 82])
pon("POBL", {"F87": cont("inadecuado e insuficiente acceso"), "F101": cont("diarreicas"), "F107": cont("adecuado y suficiente acceso"), "F119": cont("enfermedades diarreicas"),
             "C139": [cont("lagunas de estabilización"), cont("lodos activados")]})
for s, c in (("agua", "F"), ("alc", "J"), ("ptar", "N"), ("gestion", "V")):
    for arbol, f1, f2 in ((g.CAUSAS, 92, 95), (g.MEDIOS, 111, 113)):
        pon("POBL", {f"{c}{f1}": inicio(arbol[s][0], 3), **{f"{c}{f2 + i}": inicio(x, 3) for i, x in enumerate(arbol[s][1])}})
        vacias.extend(f"POBL!{c}{f2 + i}" for i in range(len(arbol[s][1]), 5))
vacio("POBL", "R", [92, 95, 96, 111, 113, 114])
SERV_ALT = (("agua potable", "Agua Potable", {1: "conducción", 2: "conducción"}), ("alcantarillado", "Alcantarillado", {1: "colectores", 2: "colectores"}),
            ("aguas residuales", "Aguas Residuales", {1: "RAFA", 2: "lodos activados"}))
for alt, f in ((1, 125), (2, 130)):
    for k, (serv, up, desc) in enumerate(SERV_ALT):
        fila("POBL", f + k, "D G L", (cont(serv), cont(up), cont(desc[alt])))
    # Las filas f+3 y f+4 no se anotan: capacitación y monitoreo (intangibles del 09) pueden ir ahí o quedar vacías.
pon("POBL", {"L127": cont("lodos activados"), "L132": cont("RAFA")}, prohibidos)
pon("POBL", {"P146": g.BRECHA["agua"], "P147": g.BRECHA["san"], "L149": 0, "P149": g.AGUAS_RESIDUALES_SIN_TRATAR, "P153": g.BRECHA["cloro"], "P155": g.BRECHA["horas"]})

# ================================================================== 3.1 a 3.3 (04; conflicto con 05)
pon("DEMA", {"F8": g.MESES_EJECUCION, "J8": g.FUNCIONAMIENTO})
for f, _rot, _pct, sin, con in g.DEMANDA:
    if f != 23:  # la cobertura actual de agua potable la calcula la ficha
        pon("DEMA", {f"H{f}": sin})
    pon("DEMA", {f"J{f}": con})
pon("DEMA", {"J26": [g.PERDIDAS_CON_DICE]}, prohibidos)  # FE DE ERRATAS
pon("DEMA", {"F8": [1.25, 12, 1]}, prohibidos)  # son 15 meses con el expediente técnico (12 son solo los de obra)
for k, (cm, sm, alc, ccm, csm) in enumerate(g.CONEXIONES.values()):
    pon("DEMA", {f"R{16 + 2 * k}": cm, f"R{17 + 2 * k}": sm, f"T{16 + 2 * k}": alc, f"Z{17 + 3 * k}": ccm, f"Z{18 + 3 * k}": csm})
vacias.extend(["DEMA!H30", "DEMA!J30"])
for f, _rot, act, opt in g.OFERTA:
    if f == 14:
        conflictos["OFER!H14"] = [act, g.PTAP_PPT]  # CONFLICTO 3
    else:
        pon("OFER", {f"H{f}": act})
    pon("OFER", {f"J{f}": opt})
vacio("OFER", "H J", [36])
# OFER!H13:J13 y H31:J31 (líneas de impulsión) no se anotan: «no tiene líneas de impulsión» (04) admite 0 o vacío.

# ================================================================== 3.5 (04) y 3.6 (08)
for s, f in (("agua", 10), ("alc", 13), ("ptar", 16)):
    loc, tam, tec, plan = g.ANALISIS_TECNICO[s]
    pon("ALTE", {f"G{f}": inicio(loc, 4), f"G{f + 1}": inicio(tam, 3), f"G{f + 2}": inicio(tec, 3), f"N{f}": inicio(plan, 3)})
vacio("ALTE", "G", [19, 20, 21])
vacio("ALTE", "N", [19])
pon("INVE", {"M9": g.GG, "N9": g.UTI, "P9": g.IGV, "Q80": g.CONTROL_CONCURRENTE, "I93": g.PERIODO})
PER = "IJKLMNOP"
for s, alte, inve, fis, fin, tot in (("agua", 27, 12, 95, 160, 11), ("alc", 50, 35, 115, 181, 34), ("ptar", 64, 46, 125, 192, 45), ("int", 99, 61, 139, 207, None)):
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
        if cant != cu:  # el parcial de la fila no es el costo unitario
            pon("INVE", {f"H{inve + k}": [round(cant * cu, 2)] if cant > 1 else [g.PTAR_ALT2]}, prohibidos)
    n = len(g.COMP[s])
    if s != "ptar":
        vacio("INVE", "D E F G H", [inve + n])
    vacio("ALTE", "C E G I J", [alte + n])
    # El cronograma no sigue con los componentes de otro sistema.
    vacio("INVE", " ".join(PER), list(range(fis + n, {"agua": 115, "alc": 125, "ptar": 135, "int": 144}[s])))
pon("INVE", {"G207": g.COMP["int"][0][13]})
vacio("INVE", "D E F G H", [57])
vacio("INVE", "J K", [56])
vacio("ALTE", "C E G I J K L M O", [80])
for k, ((f1, f2, f3), (_rot, um, cant, cu, av, ini, ter)) in enumerate(zip(((69, 146, 214), (70, 147, 215), (72, 149, 217), (73, 150, 218), (75, 152, 220), (77, 154, 222)), g.INDIRECTOS)):
    pon("INVE", {f"F{f1}": [um, cont(um)], f"G{f1}": cant, f"H{f1}": cu, f"G{f2}": ini, f"H{f2}": ter, f"G{f3}": ini, f"H{f3}": ter})
    pon("INVE", {f"{c}{f2}": a for c, a in zip(PER, av) if a})

# ================================================================== 3.7 (09)
for (s, nom, f0), filas in g.OYM.items():
    for k, par in enumerate(filas):
        if not par:
            vacio("OYM", "F G I L M N", [f0 + k])
            continue
        for cols, trio in (("F G I", par[0]), ("L M N", par[1])):
            if trio:
                fila("OYM", f0 + k, cols, trio)
            else:
                vacio("OYM", cols, [f0 + k])
pon("OYM", {"G105": [g.OYM_ALT2[105][1]], "G106": [g.OYM_ALT2[106][1]]}, prohibidos)
pon("OYM", {"F43": g.PRECIO_CLORO})
# OYM!J143 y O143 (cantidad de UBS) no se anotan: «no interviene UBS» (01) admite 0 o vacío.
vacio("OYM", "F H I L M N", [130, 132])

# ================================================================== 4.1 a 4.5 (09)
pon("BENE", {"H12": g.ABASTECIMIENTO, "J29": "No laboral", "J31": "No laboral", "S28": g.VST, "S29": g.FC_ADULTOS, "S30": g.FC_MENORES,
             "H40": "CONECTADOS SIN MEDICIÓN", "I45": g.TARIFA, "I49": g.SATURACION, "I52": g.RACIONAMIENTO, "F79": "CONECTADOS CON MEDICIÓN"})
vacio("BENE", "J", [30, 32])
vacio("BENE", "M", range(89, 109))
for s, f in (("agua", 12), ("alc", 20), ("ptar", 28), ("int", 44)):
    for k, (m, (_r, fc)) in enumerate(zip(g.DESAGREGADO[s], g.FACTORES)):
        if m:
            pon("PSOC", {f"G{f + k}": m, f"J{f + k}": fc})
vacio("PSOC", "G", range(36, 42))
pon("PSOC", {f"J{f}": g.FC_INDIRECTOS for f in range(52, 56)})
for f in (75, 84, 91, 162, 170, 177):
    for k in (1, 2, 3, 4):
        pon("PSOC", {f"G{f + k}": g.FACTORES[k][1], f"N{f + k}": g.FACTORES[k][1]})
    # E y M de bienes transables y combustible no se anotan: el 09 dice que no hay, 0 o vacío son correctos.
pon("PSOC", {"H104": g.FACTORES[1][1]})
vacio("PSOC", "G N", range(189, 195))
e2, e1 = g.EVAL[2], g.EVAL[1]
pon("EVAL", {"Q13": g.TSD, "K46": g.TSD, "J77": g.r2(e2["inversion"]), "J79": g.r2(e2["social"]), "J81": g.r2(e2["van"]), "J83": round(e2["tir"], 4), "J85": g.r2(e2["ice"])})
pon("EVAL", {"J77": [g.r2(e1["inversion"])], "J79": [g.r2(e1["social"])], "J81": [g.r2(e1["van"])], "J85": [g.r2(e1["ice"])]}, prohibidos)
vacio("EVAL", "L", [77, 79, 81, 83, 85])

# ================================================================== 4.6 a 4.9 (07, 09)
pon("SOST", {"I13": g.TSD, **{f"E{14 + a}": v for a, v in g.REPOSICION.items()}, "C46": cont("Gestión Municipal"), "H53": "X", "O56": "X"})
# Los demás años: el 09 dice que no hay reposición (0 o vacío); lo que no puede ir es un monto de otro año.
pon("SOST", {f"E{14 + a}": sorted(set(g.REPOSICION.values())) for a in range(1, 21) if a not in g.REPOSICION}, prohibidos)
vacio("SOST", "H", [52, 54, 55, 56])
vacio("SOST", "O", [52, 53, 54, 55])
for k, (tipo, desc, prob, imp, mit) in enumerate(g.RIESGOS):
    fila("SOST", 60 + k, "C F I K L", (cont(tipo), inicio(desc), prob, imp, inicio(mit)))
for k, t in enumerate(g.IMPACTOS_EJEC):
    pon("SOST", {f"E{68 + k}": inicio(t)})
pon("SOST", {"I68": inicio(g.MITIGACION_EJEC)})
for k, (imp, mit, costo) in enumerate(g.IMPACTOS_FUNC):
    fila("SOST", 72 + k, "E I N", (inicio(imp), inicio(mit), costo))

# ================================================================== 4.10 y 4.11 (09)
pon("MML", {f"J{f}": inicio(t, 4) for f, t in g.INDICADORES.items()})
vacias.append("MML!J14")
for k, (acc, ind) in enumerate(g.ACCIONES):
    fila("MML", 16 + k, "D J", (inicio(acc, 4), inicio(ind, 3)))
vacio("MML", "D J", [16 + len(g.ACCIONES)])
pon("MML", {"C39": "*"})

# ================================================================== celdas calculadas (--final)
pon("INVE", {"Q11": g.INV[1]["agua"][2], "Q34": g.INV[1]["alc"][2], "Q45": g.INV[1]["ptar"][2], "Q60": g.INV[1]["int"][2],
             "Q79": g.TOTAL_SIN_CC[1], "Q81": g.TOTAL[1]}, final)
pon("OYM", {"J37": g.OYM_AGUA, "O37": g.OYM_AGUA_SIN, "J122": g.OYM_SAN, "O122": g.OYM_SAN_SIN}, final)
pon("POBL", {"K14": g.POB_TOTAL, "K15": g.VIV_TOTAL, "N146": g.BRECHA["agua"], "N147": g.BRECHA["san"]}, final)
pon("DEMA", {"H23": 0.8}, final)
pon("EVAL", {c: e1[k] for c, k in (("R37", "van"), ("R38", "tir"), ("L72", "ice"), ("H77", "inversion"), ("H79", "social"))}, final)
pon("SOST", {"L37": e1["tarifa_total"], "L40": e1["tarifa_om"]}, final)

CONTROLES = {"inversion-total": g.r2(g.TOTAL[1]), "inversion-agua": g.r2(g.INV[1]["agua"][2]), "inversion-alcantarillado": g.r2(g.INV[1]["alc"][2]),
             "inversion-ptar": g.r2(g.INV[1]["ptar"][2]), "oym-agua": g.OYM_AGUA, "oym-saneamiento": g.OYM_SAN,
             "oym-agua-sin": g.OYM_AGUA_SIN, "oym-saneamiento-sin": g.OYM_SAN_SIN, "poblacion": g.POB_TOTAL,
             "van": g.r2(e1["van"]), "ice": g.r2(e1["ice"])}

# ================================================================== salida
vacias = [v for v in dict.fromkeys(vacias) if v not in celdas and v not in conflictos]
prohibidos = {k: v for k, v in prohibidos.items() if k not in conflictos}
for k, v in prohibidos.items():
    assert not (k in celdas and isinstance(v, list) and celdas[k] in v), ("prohibido igual a lo esperado", k, v)
salida = {"plantilla": "fte-saneamiento-urbano", "caso": "Agua potable, alcantarillado y tratamiento en Celendín (Municipalidad Provincial de Celendín)",
          "celdas": celdas, "conflictos": conflictos, "vacias": vacias, "prohibidos": prohibidos, "controles": CONTROLES, "final": final, "hojas": HOJAS}
destino = AQUI / "caso-celendin" / "esperado.json"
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
