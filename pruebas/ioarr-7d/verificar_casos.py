"""Escribe en la ficha lo esperado de cada caso y compara sus totales con los de los documentos (sin IA, con Collabora).

Los totales de los documentos salen de motor_casos.py, que los calcula aparte de la ficha. Las celdas que cambia la fe de
erratas se escriben aquí ya corregidas; de las que están en conflicto, el primer valor.

Uso:  python pruebas/ioarr-7d/verificar_casos.py [caso …]
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from calculo import PLANTILLA, calcular
from calculo import pb as B

AQUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
lee = lambda n: json.loads((PLANTILLA / n).read_text(encoding="utf-8"))  # noqa: E731
PL = lee("plantilla.json")
CAMPOS = {c["id"]: c for c in lee("campos.json")}


def esperado(n):
    """(celdas que se escriben, valores que no caben en su celda, esperado.json)"""
    e = json.loads((AQUI / f"caso-{n}" / "esperado.json").read_text(encoding="utf-8"))
    datos, malos = {}, []
    for cid, v in {**e["celdas"], **e["conflictos"]}.items():
        if cid not in CAMPOS:
            malos.append(f"{cid}: no existe")
            continue
        r = CAMPOS[cid].get("validacion") or {}
        x = v[0] if isinstance(v, list) else v
        x = x["~"] if isinstance(x, dict) else x
        if r.get("tipo") == "fecha":
            d, m, a = map(int, x.split("/"))
            x = (date(a, m, d) - date(1899, 12, 30)).days
        elif r.get("tipo") == "numero" and not isinstance(x, (int, float)):
            malos.append(f"{cid}={x!r} en una celda de número")
        elif r.get("tipo") == "lista" and x not in r["valores"]:
            malos.append(f"{cid}={x!r} no está en su lista")
        datos[cid] = x
    return datos, malos, e


def revisar(L):
    """Las reglas de tipo «rango» que saltan con estos datos (las mismas celdas que mira la revisión)."""
    out = []
    for r in PL["revision"]["reglas"]:
        if r["tipo"] == "rango":
            for c in r["celdas"]:
                v = L.get(c)
                if isinstance(v, float) and (v < r.get("min", v) or v > r.get("max", v)):
                    out.append(f"{r['id']} ({c} = {round(v, 4)})")
    return out


def uno(n):
    datos, malos, e = esperado(n)
    return n, malos, calcular(datos), e


if __name__ == "__main__":
    casos = sys.argv[1:] or sorted(p.name[5:] for p in AQUI.glob("caso-*") if p.is_dir())
    fallas = 0
    with ThreadPoolExecutor(2) as ex:
        for n, malos, L, e in ex.map(uno, casos):
            err = [f"{r}={v}" for r, v in L.items() if isinstance(v, str) and re.match(r"#|Err:", v)]
            print(f"== {n}: {len(e['celdas'])} celdas; problemas: {malos[:12]}; errores de fórmula: {err[:6]}")
            fallas += len(malos) + len(err)
            for cid, q in e["final"].items():
                v = L.get(cid)
                bien = v == q if isinstance(q, str) else isinstance(v, float) and abs(v - q) < 1e-4
                fallas += not bien
                if not bien:
                    print(f"   {cid}: ficha {v!r}, documento {q}   <-- DISTINTO")
            partes = [k for k, c in PL["revision"]["condicionales"].items() if L.get(c["celda"]) == c["es"]]
            print("   totales:", L.get(f"I{B.TOTAL}"), "·", L.get(f"I{B.TOTALG}"), "· partes que se exigen:", " ".join(partes))
            print("   reglas que saltan:", "; ".join(revisar(L)) or "ninguna")
    raise SystemExit(1 if fallas else 0)
