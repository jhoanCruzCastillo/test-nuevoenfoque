"""Escribe en la ficha lo esperado de cada caso y compara sus totales con los de los documentos (sin IA, con Collabora).

Los totales de los documentos salen de motor_casos.py, que los calcula aparte de la ficha. Las celdas que cambia la fe de
erratas se escriben aquí ya corregidas; de las que están en conflicto, el primer valor.

Uso:  python pruebas/ftg-6b/verificar_casos.py [caso …]
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from calculo import PLANTILLA, calcular, pb as B

AQUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
lee = lambda n: json.loads((PLANTILLA / n).read_text(encoding="utf-8"))  # noqa: E731
PL, ANEXOS = lee("plantilla.json"), lee("anexos.json")
CAMPOS = {c["id"]: c for h in ANEXOS["hojas"] for c in h["campos"]} | {c["id"]: {**c, "hoja": PL["hojaPrincipal"]} for c in lee("campos.json")}
HOJA = {h["codigo"]: h["hoja"] for h in ANEXOS["hojas"]}
UBIGEO = {f.split(" | ")[0] for f in ANEXOS["catalogos"]["ubigeo"]}


def uno(n, datos=None):
    e = json.loads((AQUI / f"caso-{n}" / "esperado.json").read_text(encoding="utf-8"))
    datos, malos = {} if datos is None else datos, []
    for cid, v in {**e["celdas"], **e["conflictos"]}.items():
        if cid not in CAMPOS:
            malos.append(f"{cid}: no existe")
            continue
        r = CAMPOS[cid].get("validacion") or {}
        x = v[0] if isinstance(v, list) else v
        parte = isinstance(x, dict)
        x = x["~"] if parte else x
        if r.get("tipo") == "fecha":
            d, m, a = map(int, x.split("/"))
            x = (date(a, m, d) - date(1899, 12, 30)).days
        elif r.get("tipo") == "numero":
            if isinstance(x, str) and re.fullmatch(r"-?[\d.]+ %", x) and r.get("porcentaje"):
                x = float(x[:-2]) / 100
            if not isinstance(x, (int, float)):
                malos.append(f"{cid}={x!r} en una celda de número")
        elif r.get("tipo") == "catalogo" and x not in UBIGEO:
            malos.append(f"{cid}={x!r} no es un ubigeo")
        elif r.get("tipo") == "lista":
            ops = [o for o in r["valores"] if (str(x).lower() in str(o).lower() if parte else str(o).split() == str(x).split())]
            if len(ops) != 1:
                malos.append(f"{cid}={x!r}: {len(ops)} opciones de la lista")
            else:
                x = float(ops[0]) if re.fullmatch(r"0\.\d+", str(ops[0])) else ops[0]
        datos.setdefault(CAMPOS[cid]["hoja"], {})[cid.split("!")[-1]] = x
    return n, malos, calcular(datos), e


def sueltas(x):
    """[(columna, fila)] de «E5» o de «E5:E9» (una sola columna)."""
    a, b = [re.fullmatch(r"([A-Z]+)(\d+)", y).groups() for y in (x.split(":") * 2)[:2]]
    return [(a[0], f) for f in range(int(a[1]), int(b[1]) + 1)]


def revisar(L):
    """Las reglas de tipo «rango» que saltan con estos datos (las mismas celdas que mira la revisión)."""
    out = []
    for r in PL["revision"]["reglas"]:
        if r["tipo"] == "rango":
            for c in (f"{q}{f}" for x in r["celdas"] for q, f in sueltas(x)):
                v = L[r.get("hoja", PL["hojaPrincipal"])].get(c)
                if isinstance(v, float) and (v < r.get("min", v) or v > r.get("max", v)):
                    out.append(f"{r['id']} ({c} = {round(v, 4)})")
    return out


if __name__ == "__main__":
    casos = sys.argv[1:] or sorted(p.name[5:] for p in AQUI.glob("caso-*") if p.is_dir())
    fallas = 0
    with ThreadPoolExecutor(2) as ex:
        for n, malos, L, e in ex.map(uno, casos):
            err = [f"{h}!{r}={v}" for h, d in L.items() for r, v in d.items() if isinstance(v, str) and re.match(r"#|Err:", v)]
            print(f"== {n}: {len(e['celdas'])} celdas; problemas: {malos[:12]}; errores de fórmula: {err[:6]}")
            fallas += len(malos) + len(err)
            sube = round(e["final"][f"COST!E{B.TOTAL}"] - e["controles"]["costo-total"], 2)
            for c in PL["llenado"]["controles"]:
                v, q = L[c["hoja"]].get(c["celda"]), e["controles"].get(c["id"])
                q = q and q + (sube if c["id"] != "costo-directo" else 0)  # lo que agrega la fe de erratas
                mal = q is not None and not (isinstance(v, float) and abs(v - q) < .02)
                fallas += mal
                if q is not None or v:
                    print(f"   {c['id']:26} ficha {round(v, 2) if isinstance(v, float) else v!r:>14}   documento {q}{'   <-- DISTINTO' if mal else ''}")
            for cid, q in e["final"].items():  # fórmulas del formato: totales, incrementales, monto con fondos públicos
                v = L[CAMPOS[cid]["hoja"] if cid in CAMPOS else HOJA[cid.split("!")[0]]].get(cid.split("!")[-1])
                if not (isinstance(v, float) and abs(v - q) < .02):
                    fallas += 1
                    print(f"   {cid}: ficha {v!r}, documento {q}   <-- DISTINTO")
            g = L[B.GEST]
            print("   plan:", g.get("XFD2"), "meses, periodos de", g.get("XFD3"), "·", g.get("J6"), "· marcas:", sum(1 for k, v in g.items() if v == "X" and re.match(r"[J-U]\d", k)), "· objetivo:", (L[B.PROB].get(f"F{B.OBJ}") or "")[:50])
            print("   reglas que saltan:", "; ".join(revisar(L)) or "ninguna")
    raise SystemExit(1 if fallas else 0)
