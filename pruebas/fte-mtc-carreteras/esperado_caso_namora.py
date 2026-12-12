"""Arma caso-namora/esperado.json: lo que el llenado debe proponer con los documentos del caso «Camino vecinal
Namora – Matara» (FTE Carreteras Interurbanas, plantilla conocimiento/plantillas/fte-mtc-carreteras).

Sale de los mismos datos con que generar_caso_namora.py escribe los documentos (no de lo que propuso la IA).
Formato: pruebas/llenado/evaluar.mjs.

  celdas      lo que debe proponer (la 1.ª opción). Las fe de erratas (conteo del jueves de camiones 2E,
              mantenimiento rutinario de la alternativa 1) van con el valor corregido. Las marcas, «X».
  conflictos  los 2 conflictos puestos a propósito: población beneficiaria y ancho de calzada sin proyecto.
  vacias      lo que los documentos no dan (responsable de la UEI, filas que sobran, tramos 2 y 3, puente, hoja E1,
              tráfico desviado, casillas que no van marcadas…).
  prohibidos  las trampas: el dato que corrigió la fe de erratas, costos de una alternativa en la otra, costo de la
              fila por precio unitario, avance en porcentaje entero, línea de corte de la otra solución…
  controles   ids de plantilla.json (llenado.controles) con el total que traen los documentos.
  final       celdas con fórmula: se miran con --final (comprobadas llenando la ficha en blanco con lo esperado y
              recalculándola con Collabora).

Los ids son «<código de hoja>!<celda>» (celda sola en la hoja principal «Ficha Estandar»).

Uso:  python pruebas/fte-mtc-carreteras/esperado_caso_namora.py
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import generar_caso_namora as g  # noqa: E402

CODIGO = {"Ficha Estandar": "", "A2.Demanda": "A2", "P1.Ejes Equivalentes": "P1", "B. Situación de la UP": "B",
          "C. Costos": "C", "D1.Evaluación (C-E)": "D1", "E1.Evaluación (B-C)": "E1"}
CONTROLES = {"inversion-alt1": g.ALT[1]["total"], "inversion-alt2": g.ALT[2]["total"], "imd-actual": g.IMD_TOTAL, "imda-cp0": g.IMDA_CP0}

cont = lambda t: {"~": t}  # noqa: E731
celdas, vacias, prohibidos, conflictos, final = {}, [], {}, {}, {}
X = "X"
P, A2, P1, B, C, D1, E1 = "Ficha Estandar", "A2.Demanda", "P1.Ejes Equivalentes", "B. Situación de la UP", "C. Costos", "D1.Evaluación (C-E)", "E1.Evaluación (B-C)"


def i(hoja, celda):
    cod = CODIGO[hoja]
    return f"{cod}!{celda}" if cod else celda


def pon(hoja, datos, destino=celdas):
    destino.update({i(hoja, c): v for c, v in datos.items()})


def vacio(hoja, *refs):
    vacias.extend(i(hoja, r) for r in refs)


def rango(cols, filas):
    return [f"{c}{f}" for f in filas for c in cols]


def num(v):
    """Número que en la ficha es texto o número (valen las dos formas)."""
    return [v, str(v), cont(str(v))]


def marcas(hoja, filas_col, marcadas):
    for celda, si in zip(filas_col, marcadas):
        if si:
            pon(hoja, {celda: X})
        else:
            vacio(hoja, celda)


# ================================================================== 1-4 aspectos generales (01)
pon(P, {"F17": g.NATURALEZA, "G23": "NO", "E33": g.GRUPO_FUNCIONAL})
vacio(P, "G25", "M25")
pon(P, {"H48": cont("Provincial de Cajamarca"), "H49": [cont("Programación Multianual"), cont("OPMI")], "H50": cont("Chávez Terrones"),
        "H53": cont("Provincial de Cajamarca"), "H54": cont("Estudios de Preinversión"), "H55": cont("Huamán Llanos"),
        "H58": cont("Provincial de Cajamarca"), "H59": cont("Desarrollo Territorial"),
        "H63": cont("Provincial de Cajamarca"), "H64": cont("Cajamarca")})
vacio(P, "H60")  # el responsable de la UEI no está en los documentos
pon(P, {"H60": [g.UF_RESPONSABLE, cont("Huamán Llanos"), cont("Chávez Terrones")]}, prohibidos)
for fila, d in ((69, g.ORIGEN), (70, g.DESTINO)):
    pon(P, {f"C{fila}": "CAJAMARCA.", f"D{fila}": "CAJAMARCA", f"E{fila}": d["distrito"], f"F{fila}": g.REGION,
            f"G{fila}": [cont(d["lat"][:4]), cont(d["lat"][:2] + " " + d["lat"][2:4]), cont(str(d["dec"][0])[:5])],
            f"H{fila}": d["cp"], f"I{fila}": cont(d["ubigeo"])})
pon(P, {"I69": [cont("060110")], "I70": [cont("060111")], "E69": ["MATARA"], "E70": ["NAMORA"]}, prohibidos)

# ================================================================== 5-7 diagnóstico (01, 03, 05)
pon(P, {"B81": [cont(g.CODIGO_RUTA), cont("Matara")], "C86": g.LONGITUD, "C89": g.PROG_INI, "C91": g.PROG_FIN, "C93": cont(g.CODIGO_RUTA)})
conflictos[i(P, "D99")] = [g.POB_RESUMEN, g.POB_OFICIO]  # CONFLICTO 1
for fila, (nombre, ambito, entidad, posicion, intereses, contribucion) in zip(range(107, 112), g.INVOLUCRADOS):
    clave_n = {107: "Desarrollo Territorial", 108: "Instituto Vial", 109: "Namora", 110: "centros poblados", 111: "Transportistas"}[fila]
    pon(P, {f"B{fila}": cont(clave_n), f"D{fila}": ambito, f"E{fila}": cont(entidad.split()[0]), f"G{fila}": posicion,
            f"I{fila}": cont(" ".join(intereses.split()[:3])), f"K{fila}": cont(" ".join(contribucion.split()[:2]))})

# ================================================================== 8-11 problema, objetivos, alternativas, requerimientos (01, 04, 05)
marcas(P, [f"J{f}" for f in g.CAUSAS_MARCADAS], g.CAUSAS_MARCADAS.values())
marcas(P, [f"J{f}" for f in g.EFECTOS_MARCADOS], g.EFECTOS_MARCADOS.values())
pon(P, {"J120": X, "J131": X}, prohibidos)
pon(P, {"F144": g.COV_SIN, "G144": g.COV_CON, "I148": X, "I149": X, "I150": X})
pon(P, {"C155": [cont("TSB"), cont("bicapa")], "C157": cont("slurry")})
pon(P, {"C155": cont("slurry")}, prohibidos)
vacio(P, "B161")  # hay alternativa 2
marcas(P, [f"E{f}" for f in g.DOCS_GESTIONAR], g.DOCS_GESTIONAR.values())
vacio(P, "C170")
pon(P, {"B173": cont("DG-2018")})

# ================================================================== 12-17 formulación y evaluación (01, 04)
pon(P, {"F180": num(g.HORIZONTE)[:2], "L182": num(g.N_TRAMOS)[:2], "B208": [cont("slurry"), cont("bicapa"), cont("TSB")],
        "G226": g.PERIODICIDAD, "G238": g.PERIODICIDAD, "D272": g.METODOLOGIA,
        "H283": [g.LINEA_ALT2, round(g.LINEA_ALT2, 2), round(g.LINEA_ALT2)]})
for col, p in zip("FGHI", g.AVANCE):
    pon(P, {f"{col}243": p})
    pon(P, {f"{col}243": [round(p * 100), round(p * g.ALT[1]["total"], 2)]}, prohibidos)
vacio(P, *rango("JKLMNOPQ", [243]), *rango("FGHIJKLMNOPQ", range(244, 249)))
pon(P, {"H283": [g.LINEA_ALT1, round(g.LINEA_ALT1)], "D272": "Beneficio/Costo"}, prohibidos)

# ================================================================== 18-24 sostenibilidad, gestión, ambiente (04, 05, 06, 07)
pon(P, {"B290": [cont("Instituto Vial Provincial"), cont("IVP")], "B293": g.UEI_RESPONSABLE_OYM, "B304": g.AFECTADA_DESASTRE})
pon(P, {"B293": "SÍ"}, prohibidos)
(d1, e1, c1), (d2, e2, c2) = g.COMPROMISOS
pon(P, {"B297": cont("014-2026"), "D297": cont("Instituto Vial"), "F297": [cont("rutinario"), cont("periódico")],
        "B298": cont("021-2026"), "D298": [cont("Namora"), cont("distritales")], "F298": [cont("maquinaria"), cont("microempresas")]})
vacio(P, *rango("BDF", (299, 300)))
FILAS_PELIGRO = {f for f, *_ in g.PELIGROS.values()}
for nombre, (f, ocurre, nivel, prob, medida) in g.PELIGROS.items():
    pon(P, {f"C{f}": ocurre})
    if ocurre == "SI":
        pon(P, {f"D{f}": nivel, f"E{f}": prob, f"F{f}": cont(" ".join(medida.split()[:2]))})
    else:
        vacio(P, f"D{f}", f"E{f}", f"F{f}")
vacio(P, *rango("CDEF", [f for f in range(309, 323) if f not in FILAS_PELIGRO]))
marcas(P, [f"G{f}" for f in range(327, 332)], [f == 328 for f in range(327, 332)])
marcas(P, [f"G{f}" for f in range(334, 339)], [f == 338 for f in range(334, 339)])
pon(P, {"H340": g.CLASIFICACION_AMBIENTAL})
CLAVE_IMPACTO = {343: ("particulado", "cisterna", "riego"), 344: ("Ruido", "diurno", "ruido"), 345: ("cobertura vegetal", "Revegetación", "cierre"),
                 346: ("velocidad", "Reductores", "IVP"), 347: ("Residuos", "relleno", "disposición")}
for f, _imp, _med, _ver, frec, costo in g.IMPACTOS:
    ki, km, kv = CLAVE_IMPACTO[f]
    pon(P, {f"C{f}": cont(ki), f"D{f}": cont(km), f"E{f}": cont(kv), f"G{f}": cont(frec), f"H{f}": costo})
vacio(P, *rango("CDEGH", [348]))
pon(P, {"J352": X, "D362": X})
vacio(P, "L352", "D364")
# 23 conclusiones: texto libre (no se juzga).

# ================================================================== A2 estudio de tráfico (02, fe de erratas 08)
pon(A2, {"C8": g.PROVINCIA, "C9": g.ORIGEN["distrito"], "F16": [g.MES_CONTEO, "Septiembre", "setiembre"], "H16": g.ANIO_CONTEO,
         "C57": g.FCE_LIGEROS, "C58": g.FCE_PESADOS, "I163": "NO", "C165": num(g.TRAFICO_GENERADO)[:2]})
pon(A2, {"C57": [g.FCE_PESADOS], "C58": [g.FCE_LIGEROS]}, prohibidos)
for fila, tipo in enumerate(g.TIPOS, 18):
    conteo = g.CONTEO.get(tipo)
    if conteo:  # los tipos sin vehículos (0 toda la semana) no se juzgan: vacío o 0
        for col, v in zip("CDEFGHI", conteo):
            pon(A2, {f"{col}{fila}": v})
pon(A2, {"F26": [g.CONTEO_JUEVES_C2E_DICE]}, prohibidos)  # FE DE ERRATAS
# A2.5 tráfico desviado: no hay vía alterna
vacio(A2, *[f"{c}{f}" for f in range(211, 230) for c in ("C", "D", "M", "W")])

# ================================================================== P1, B (04, 05)
pon(P1, {"C3": num(g.P1["calzadas"])[:2], "F3": num(g.P1["sentidos"])[:2], "K3": num(g.P1["carriles"])[:2], "K6": g.P1["pavimento"]})
pon(B, {"C6": cont("Malo"), "C7": cont("30")})
CLAVE_B = {13: ("Ondulado", "Ondulado"), 14: ("20", "30"), 16: ("12", "25"), 17: ("10", "15"), 18: ("9", "7"), 19: ("420", "310"),
           21: ("0.5", "0.5"), 22: ("12", "10"), 23: ("14", "12"), 25: ("1", "2"), 27: (None, "5.50"), 28: ("0", "0.50"),
           30: ("tierra", "revestidas"), 31: ("Sin bombeo", "2.5"), 32: ("No tiene", "1.20"), 33: ("No tiene", "8"),
           34: ("plazoletas", "No requiere"), 35: ("1:1", "1.5:1")}
# Pendientes, bombeo y peralte van en %: «12 %» tecleado queda guardado como 0.12 (formato porcentaje).
PCT_B = {21, 22, 23, 31, 33}


def valores_b(f, v):
    if not v.replace(".", "").isdigit():
        return [v, cont(v)]
    return [v, cont(v), float(v)] + ([round(float(v) / 100, 6)] if f in PCT_B else [])


for f, (sin, con) in CLAVE_B.items():
    if sin is not None:
        pon(B, {f"C{f}": valores_b(f, sin)})
    pon(B, {f"D{f}": valores_b(f, con)})
pon(B, {"C29": "Afirmado", "D29": "Solución básica (estabilizado+TSB)"})
pon(B, {"D29": ["Solución básica (estabilizado+Slurry Seal)"], "D27": [g.CALZADA_SIN_PPT, g.CALZADA_SIN_DOC]}, prohibidos)
conflictos[i(B, "C27")] = [g.CALZADA_SIN_PPT, g.CALZADA_SIN_DOC]  # CONFLICTO 2

# ================================================================== C costos (04, fe de erratas 08)
for alt, (lon, cant, dim, pu, tot, mant) in ((1, ("E", "F", "H", "I", "J", "D")), (2, ("P", "Q", "S", "T", "U", "O"))):
    pon(C, {f"{lon}9": g.LONGITUD})
    usadas = set()
    for f, _act, _um, _dim, F, H, pu1, pu2 in g.METAS:
        precio = pu1 if alt == 1 else pu2
        pon(C, {f"{cant}{f}": F, f"{dim}{f}": H, f"{pu}{f}": precio})
        otro = pu2 if alt == 1 else pu1
        malos = [round(F * H * precio, 2)] + ([otro] if otro != precio else [])
        pon(C, {f"{pu}{f}": malos}, prohibidos)
        usadas.add(f)
    vacio(C, *rango((cant, dim, pu), [f for f in range(10, 20) if f not in usadas]))
    vacio(C, f"{lon}20", f"{lon}31", *rango((cant, dim, pu), range(21, 31)), *rango((cant, dim, pu), range(32, 42)))
    pon(C, {f"{tot}45": g.GG[alt], f"{tot}46": g.UTILIDAD[alt]})
    pon(C, {f"{tot}45": [g.GG[3 - alt]], f"{tot}46": [g.UTILIDAD[3 - alt]]}, prohibidos)
    for fila, (_k, v) in zip((50, 51, 52, 53), g.OTROS[alt].items()):
        pon(C, {f"{tot}{fila}": v})
    m = g.MANT[alt]
    pon(C, {f"{mant}68": m["sin"], f"{mant}69": m["rutinario"], f"{mant}70": m["periodico"]})
    pon(C, {f"{tot}56": g.ALT[alt]["total"], f"{tot}43": g.ALT[alt]["directo"]}, final)
pon(C, {"D69": [g.MANT_RUTINARIO_ALT1_DICE, g.MANT[2]["rutinario"]]}, prohibidos)  # FE DE ERRATAS
pon(C, {"D69": [g.MANT[1]["rutinario"] * g.LONGITUD]}, prohibidos)

# ================================================================== D1 y E1 (04)
pon(D1, {"E7": [g.VALOR_RESIDUAL, str(g.VALOR_RESIDUAL)], "K7": [g.VALOR_RESIDUAL, str(g.VALOR_RESIDUAL)]})
pon(D1, {"E7": [0.25, "0.25"], "K7": [0.25, "0.25"]}, prohibidos)
vacio(E1, "B5", "C5", "D5", "E5", "B14", "C14", "D14", "E14", "N4", "K13", "E100", "R5", "S5", "T5", "U5", "R14", "S14", "T14", "U14", "AA13", "U100")

# ================================================================== celdas calculadas (--final)
pon(P, {"J215": g.ALT[1]["total"], "F283": g.LINEA_ALT1, "H283": [g.LINEA_ALT2, round(g.LINEA_ALT2, 2), round(g.LINEA_ALT2)], "F284": "SI CUMPLE", "H284": "SI CUMPLE",
        "XFD236": 0, "XFD243": 100, "XFD86": 0, "XFD272": 1, "XFD215": g.ALT[1]["total"]}, final)
for col, v in zip("FGHI", g.CRONOGRAMA):
    pon(P, {f"{col}236": v}, final)
pon(A2, {"C119": g.IMD_TOTAL, "C230": g.IMDA_CP0}, final)
for alt, (vacs, cae, km) in ((1, ("F280", "F281", "F282")), (2, ("H280", "H281", "H282"))):
    e = g.EVAL[alt]
    pon(P, {vacs: e["vacs_x"] if "vacs_x" in e else e["vacs"], cae: e.get("cae_x", e["cae"]), km: e.get("vacs_km_x", e["vacs_km"])}, final)

# ================================================================== salida
vacias = sorted(set(vacias) - set(celdas) - set(conflictos))
prohibidos = {k: v for k, v in prohibidos.items() if k not in conflictos}
salida = {"plantilla": "fte-mtc-carreteras", "caso": "Camino vecinal Namora – Matara (Municipalidad Provincial de Cajamarca)",
          "celdas": celdas, "conflictos": conflictos, "vacias": vacias, "prohibidos": prohibidos, "controles": CONTROLES,
          "final": final, "hojas": {v or "(principal)": k for k, v in CODIGO.items()}}
destino = AQUI / "caso-namora" / "esperado.json"
destino.parent.mkdir(exist_ok=True)
destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
por_hoja = {}
for cid in celdas:
    cod = cid.split("!")[0] if "!" in cid else "(principal)"
    por_hoja[cod] = por_hoja.get(cod, 0) + 1
print(f"{destino}: {len(celdas)} celdas, {len(conflictos)} conflictos, {len(vacias)} vacías, {len(prohibidos)} prohibidos, "
      f"{len(final)} finales, {len(CONTROLES)} controles")
print("celdas por hoja: " + "; ".join(f"{k} {v}" for k, v in por_hoja.items()))
