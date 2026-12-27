"""Comprueba las fórmulas de la ficha de limpieza pública (sin IA, con Collabora).

Llena TODAS las casillas de números con valores al azar en cuatro situaciones (tamaño de población, tipo de barrido y tipo de
plantas y relleno) y comprueba, con sumas hechas aquí, que:
 - cada partida de obra, equipo, consultoría, profesional, gasto de operación y costo sin proyecto cuente una vez, y solo una;
 - los cuadros por año de la FICHA muestren el año que dicen;
 - la proyección de población, el costo social actualizado y el costo/eficacia salgan de los mismos datos.

Uso:  python pruebas/fte-limpieza-publica/probar_formulas.py
"""
import json
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import openpyxl

from calculo import PLANTILLA, calcular, pb as B

ANEXOS = json.loads((PLANTILLA / "anexos.json").read_text(encoding="utf-8"))
CAMPOS = [{**c, "hoja": h["hoja"]} for h in ANEXOS["hojas"] for c in h["campos"]] + [{**c, "hoja": B.FI} for c in json.loads((PLANTILLA / "campos.json").read_text(encoding="utf-8"))]
WB = openpyxl.load_workbook(PLANTILLA / "base.xlsx")
VAR = {"hasta 10 mil, manual": ("C141", "C54", "MANUAL"), "hasta 10 mil, mixto, semimecanizado": ("C141", "C55", "SEMIMECANIZADO"),
       "más de 10 mil, manual, semimecanizado": ("C142", "C54", "SEMIMECANIZADO"), "más de 10 mil, mixto, mecanizado": ("C142", "C55", "MECANIZADO")}
ANIOS = "Q T W Z AC AF AI AL AO AR".split()


def llenar(var, azar):
    pob, barr, tipo = VAR[var]
    d = {}
    for c in CAMPOS:
        v, ref, h = c.get("validacion") or {}, c["celda"], c["hoja"]
        if h == B.FI:
            continue
        if v.get("tipo") == "numero" or (v.get("tipo") == "lista" and all(re.fullmatch(r"[\d.]+", str(x)) for x in v["valores"])):
            x = float(v["valores"][0]) if v.get("valores") else round(azar.uniform(.01, .3), 3) if v.get("porcentaje") else azar.randint(2, 97)
            d.setdefault(h, {})[ref] = x
    d[B.DA].update({"N7": 2017, "N8": 2026, "N9": 2027, "Q23": 2025, "Q14": 30000, "Q15": 9000 if pob == "C141" else 21000, "Q18": .013, "Q24": .6, "Q26": 190})
    d[B.PT].update({pob: "X", barr: "X", "C353": tipo, "J353": tipo, "C424": tipo})
    for r in ("B157:B159", "J162:J164"):
        d[B.PV].update({c: .1 for c in B.celdas([r])})
    return d


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    fallas = 0

    def igual(que, ficha, mio, tol=1e-7):
        nonlocal fallas
        ok = isinstance(ficha, (int, float)) and abs(ficha - mio) <= max(.02, tol * abs(mio))
        fallas += not ok
        if not ok:
            print(f"   MAL {que}: ficha {ficha!r}, cuenta {mio:.2f}")

    DATOS = {v: llenar(v, random.Random(7 + k)) for k, v in enumerate(VAR)}
    with ThreadPoolExecutor(2) as ex:
        LS = dict(zip(VAR, ex.map(calcular, DATOS.values())))
    for var, L in LS.items():
        D, antes = DATOS[var], fallas
        n = lambda h, c: L[h].get(c) if isinstance(L[h].get(c), (int, float)) else 0  # noqa: E731
        print("==", var)
        err = [f"{h}!{c}={v}" for h, d in L.items() for c, v in d.items() if isinstance(v, str) and re.match(r"#|Err:", v)]
        fallas += len(err)
        if err:
            print("   errores:", err[:10])
        filas = lambda h, col: sorted(int(r[len(col):]) for r in B.celdas(B.INGRESOS[h]) if re.fullmatch(col + r"\d+", r))  # noqa: E731
        # obras: metrado por precio, con los porcentajes de gastos generales, utilidad e IGV
        obra = {}
        for h, m, p, par, tot in ((B.PV, "D", "E", "B157", "D165"), (B.PV, "L", "M", "J162", "L170"), (B.PI, "D", "E", "C164", "E172"), (B.PI, "L", "M", "K476", "M484"), (B.PR, "D", "E", "C260", "E268")):
            cd = sum(D[h][f"{m}{f}"] * D[h][f"{p}{f}"] for f in filas(h, m))
            c, f = re.match(r"([A-Z]+)(\d+)", par).groups()
            gg, ut, igv = (D[h][f"{c}{int(f) + k}"] for k in range(3))
            obra[h, m] = cd * (1 + gg + ut) * (1 + igv)
            igual(f"obra {h} {tot}", n(h, tot), obra[h, m])
        # equipos y consultorías: cantidad de la ficha por el precio puesto
        cd = sum(n(B.CE, f"G{f}") * D[B.CE][f"H{f}"] for f in filas(B.CE, "H"))
        igual("equipos + consultorías + obras", n(B.CA, "E11"), cd + sum(obra.values()))
        ex1 = sum(D[B.EX].get(f"C{f}", 1) * D[B.EX].get(f"D{f}", 1) * D[B.EX].get(f"E{f}", 1) * D[B.EX][f"F{f}"] for f in filas(B.EX, "F"))
        igual("expediente, gestión, supervisión y liquidación", sum(n(B.CA, f"E{f}") for f in range(19, 24)), ex1)
        igual("inversión total de la FICHA", n(B.FI, "AS534"), cd + sum(obra.values()) + ex1)
        # operación y mantenimiento, por año
        F = filas(B.OM, "H")
        om = {c: sum(n(B.OM, f"{c}{f}") * D[B.OM][f"H{f}"] for f in F) for c in "DEFG"}
        sin = sum(D[B.DA][f"W{f}"] for f in filas(B.DA, "W"))
        for k, col in enumerate(ANIOS):
            v = om["DEFG"[min(k // 3, 3)]]
            igual(f"O&M con proyecto, año {k + 1}", n(B.FI, f"{col}655"), v)
            igual(f"O&M sin proyecto, año {k + 1}", n(B.FI, f"{col}643"), sin)
            igual(f"operación por rubros, año {k + 1}", sum(n(B.FI, f"{col}{f}") for f in (646, 647, 648, 649, 650, 653, 654)), v)
            rep = n(B.FI, f"{col}629") + n(B.FI, f"{col}635")
            igual(f"costo post inversión, año {k + 1}", n(B.FI, f"{col}664"), v + rep)
            igual(f"incremental, año {k + 1}", n(B.FI, f"{col}666"), v + rep - sin)
            igual(f"población atendida, año {k + 1}", n(B.FI, "W Z AC AF AI AL AO AR AU AX".split()[k] + "364"), D[B.DA]["Q15"] * 1.013 ** (11 + k))
        obras_re = sum(D[B.RE][f"{c}130"] for c in "DEFGHIJKLM")
        igual("reinversión en obras de los 10 años", sum(n(B.FI, f"{c}634") for c in ANIOS), obras_re)
        # costo social actualizado y costo/eficacia
        soc = n(B.CA, "E65") + sum((n(B.FI, f"{c}671") - n(B.FI, f"{c}672")) / 1.08 ** (k + 1) for k, c in enumerate(ANIOS))
        print(f"   VAC de la ficha {n(B.FI, 'S678'):.0f}; social {n(B.CF, 'E58'):.0f}, cuenta aparte {soc:.0f}; eficacia {n(B.FI, 'S679'):.0f} t; inversión {n(B.FI, 'AS534'):.0f}")
        igual("costo social actualizado", n(B.CF, "E58"), soc, 1e-4)
        igual("costo/eficacia", n(B.FI, "S680"), n(B.FI, "S678") / n(B.FI, "S679") if n(B.FI, "S679") else -1)
        print("   bien" if fallas == antes else f"   {fallas - antes} fallas")
    V = calcular({})
    err = [f"{h}!{c}={v}" for h, d in V.items() for c, v in d.items() if isinstance(v, str) and re.match(r"#|Err:", v)]
    print("== vacía: errores", err[:8])
    raise SystemExit(1 if fallas + len(err) else 0)


if __name__ == "__main__":
    main()
