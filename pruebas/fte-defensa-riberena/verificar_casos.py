"""Escribe en la ficha lo esperado de cada caso y compara sus totales con los de los documentos (sin IA, con Collabora).

Uso:  python pruebas/fte-defensa-riberena/verificar_casos.py [caso …]
"""
import importlib
import json
import re
import sys
import unicodedata
from datetime import date
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import motor_casos
from calculo import calcular

AQUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
PL = json.loads((AQUI.parents[1] / "conocimiento/plantillas/fte-defensa-riberena/plantilla.json").read_text(encoding="utf-8"))
CAMPOS = {c["id"]: c for h in json.loads((AQUI.parents[1] / "conocimiento/plantillas/fte-defensa-riberena/anexos.json").read_text(encoding="utf-8"))["hojas"] for c in h["campos"]}
CATALOGOS = json.loads((AQUI.parents[1] / "conocimiento/plantillas/fte-defensa-riberena/anexos.json").read_text(encoding="utf-8"))["catalogos"]
sin_tildes = lambda t: "".join(q for q in unicodedata.normalize("NFD", str(t).lower()) if not unicodedata.combining(q))  # noqa: E731
CATALOGOS = {k: {sin_tildes(x): x for x in v} for k, v in CATALOGOS.items()}
PRINCIPAL = json.loads((AQUI.parents[1] / "conocimiento/plantillas/fte-defensa-riberena/campos.json").read_text(encoding="utf-8"))
CAMPOS.update({c["id"]: {**c, "hoja": "DATOS GENERALES"} for c in PRINCIPAL})  # la hoja principal no lleva prefijo


def valor(v):
    if isinstance(v, list):
        v = v[0]
    v = v["~"] if isinstance(v, dict) else v
    return v


def uno(n):
    e = json.loads((AQUI / f"caso-{n}" / "esperado.json").read_text(encoding="utf-8"))
    datos, malos = {}, []
    for cid, v in {**e["celdas"], **e["conflictos"]}.items():
        if cid not in CAMPOS:
            malos.append(cid)
            continue
        lista = (CAMPOS[cid].get("validacion") or {}).get("valores")
        x = valor(v)
        if (CAMPOS[cid].get("validacion") or {}).get("tipo") == "fecha":  # como la guarda la hoja: días desde 1899-12-30
            m = re.fullmatch(r"(?:(\d\d)/(\d\d)/)?(\d{4})", str(x))
            x = (date(int(m[3]), int(m[2] or 1), int(m[1] or 1)) - date(1899, 12, 30)).days
        if lista and not isinstance(v, dict) and str(x) not in lista and not isinstance(x, bool) and x not in [float(q) for q in lista if q.replace(".", "").isdigit()]:
            malos.append(f"{cid}={x!r} fuera de lista")
        cat = (CAMPOS[cid].get("validacion") or {}).get("catalogo")
        if cat:  # provincia o distrito: el llenado lo escribe como en la lista
            if sin_tildes(x) not in CATALOGOS[cat]:
                malos.append(f"{cid}={x!r} no está en la lista de lugares")
            x = CATALOGOS[cat].get(sin_tildes(x), x)
        if lista and isinstance(v, dict) and not any(str(x).lower() in q.lower() for q in lista):
            malos.append(f"{cid} contiene {x!r}: ninguna opción de la lista")
        if (CAMPOS[cid].get("validacion") or {}).get("tipo") == "numero" and not isinstance(x, (int, float)):
            malos.append(f"{cid}={x!r} en una celda de número")
        datos.setdefault(CAMPOS[cid]["hoja"], {})[cid.split("!")[-1]] = x
    L = calcular(datos)
    return n, malos, L, e


if __name__ == "__main__":
    casos = sys.argv[1:] or sorted(p.name[5:] for p in AQUI.glob("caso-*") if p.is_dir())
    with ThreadPoolExecutor(2) as ex:
        for n, malos, L, e in ex.map(uno, casos):
            print(f"== {n}: {len(e['celdas'])} celdas; problemas: {malos[:12]}")
            for c in PL["llenado"]["controles"]:
                v, q = L[c["hoja"]].get(c["celda"]), e["controles"].get(c["id"])
                print(f"   {c['id']:26} ficha {v if v is None or isinstance(v, str) else round(v, 2)}   documento {q}{'' if q is None or (isinstance(v, float) and abs(v - q) < 1) else '   <-- DISTINTO'}")
            m = importlib.import_module(f"caso_{n}")
            f = lambda *x: " / ".join(f"{q:,.0f}" for q in x)  # noqa: E731
            g = lambda h, *cs: [L[h].get(x) if not isinstance(L[h].get(x), float) else round(L[h][x], 4) for x in cs]  # noqa: E731
            print("   cálculo aparte (antes de la fe de erratas): inversión social", f(*(motor_casos.costo_social(m, a) for a in range(len(m.ALTERNATIVAS)))), "costos evitados", f(*motor_casos.beneficios(m)))
            print("   en la ficha:", f(*(x for x in (L["EVALUACION SOCIAL"].get("F261"), L["EVALUACION SOCIAL"].get("K261")) if x)), "|", f(*(L["Costos Evitados"].get(x) or 0 if L["Costos Evitados"].get(x) != "" else 0 for x in ("I63", "K93", "G118", "G143", "G168", "G178"))),
                  "| beneficios del año 5", g("EVALUACION SOCIAL", "H32", "H33", "H575"))
            print("   ficha: VAN", g("EVALUACION SOCIAL", "F648"), "horizonte", g("HORIZONTE DE EVALUACIÓN", "H29", "J29"), "ubigeo", g("AREA DE ESTUDIO", "S19", "W19"))
            err = [f"{h}!{r}={v}" for h, d in L.items() for r, v in d.items() if isinstance(v, str) and v.startswith("#")]
            print("   celdas con error:", len(err), err[:8])
