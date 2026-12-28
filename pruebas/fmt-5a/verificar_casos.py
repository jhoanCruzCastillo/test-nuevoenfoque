"""Escribe en la ficha lo esperado de cada caso, la calcula en Collabora, compara sus totales con los de los documentos y le pasa
la revisión de la plataforma (revisar.mjs). Sin IA.

Un caso bien armado no deja numerales sin llenar ni reglas que salten, salvo las que anota AVISOS.

Uso:  python pruebas/fmt-5a/verificar_casos.py [caso …]
"""
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from calculo import PLANTILLA, _c, pb as B

AQUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
lee = lambda n: json.loads((PLANTILLA / n).read_text(encoding="utf-8"))  # noqa: E731
CAMPOS = {x["id"]: x for x in [*lee("campos.json"), *lee("anexos.json")["hojas"][0]["campos"]]}
serie = lambda d: (d - date(1899, 12, 30)).days  # noqa: E731
# Lo que la revisión avisa con razón en cada caso: (numerales que faltan, reglas)
AVISOS = {
    "cajabamba": (set(), set()), "huarmey": (set(), set()), "lircay": (set(), set()), "moyobamba": (set(), set()), "tumbes": (set(), {"nota-conceptual"}), "ica": (set(), set()), "pisco": (set(), set()),
}


def esperado(n):
    """(celdas que se escriben, valores que no caben en su celda, esperado.json)"""
    e = json.loads((AQUI / f"caso-{n}" / "esperado.json").read_text(encoding="utf-8"))
    datos, malos = {}, []
    for cid, v in {**e["celdas"], **e["conflictos"]}.items():
        r = CAMPOS[cid].get("validacion") or {}
        x = v[0] if isinstance(v, list) else v
        x = x["~"] if isinstance(x, dict) else x
        if r.get("tipo") == "fecha":
            d, m, a = map(int, x.split("/"))
            x = serie(date(a, m, d))
        elif r.get("tipo") == "numero" and not isinstance(x, (int, float)):
            x = float(x) if re.fullmatch(r"[\d.]+", x) else malos.append(f"{cid}={x!r} en una celda de número") or x
        elif r.get("tipo") == "lista" and x not in r["valores"]:
            malos.append(f"{cid}={x!r} no está en su lista")
        datos[cid] = x
    return datos, malos, e


def fichas(casos, carpeta):
    """{nombre: celdas} → {nombre: (valores de cada hoja, revisión)}"""
    def una(x):
        nombre, celdas = x
        datos = {}
        for k, v in celdas.items():
            hoja, _, celda = k.rpartition("!")
            datos.setdefault(hoja or B.P, {})[celda] = v
        libro = _c.convertir(_c.llenar(datos, base=PLANTILLA / "base.xlsx"))
        (Path(carpeta) / f"{nombre}.xlsx").write_bytes(libro)
        return nombre, _c.leer(libro)
    with ThreadPoolExecutor(3) as ex:
        libros = dict(ex.map(una, casos.items()))
    r = subprocess.run(["node", str(AQUI / "revisar.mjs"), *(str(Path(carpeta) / f"{n}.xlsx") for n in casos)], capture_output=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-1500:]
    rev = json.loads(r.stdout.splitlines()[-1])
    return {n: (libros[n], rev[f"{n}.xlsx"]) for n in casos}


if __name__ == "__main__":
    casos = sys.argv[1:] or sorted(p.name[5:] for p in AQUI.glob("caso-*") if p.is_dir())
    esp = {n: esperado(n) for n in casos}
    fallas = 0
    with tempfile.TemporaryDirectory() as tmp:
        for n, (L, rev) in fichas({n: x[0] for n, x in esp.items()}, tmp).items():
            _, malos, e = esp[n]
            err = [f"{h}!{r}={v}" for h, d in L.items() for r, v in d.items() if isinstance(v, str) and re.match(r"#|Err:", v)]
            print(f"== {n}: {len(e['celdas'])} celdas; problemas: {malos[:9]}; errores de fórmula: {err[:6]}")
            fallas += len(malos) + len(err)
            for cid, q in e["final"].items():
                v = L[B.P].get(cid)
                if not (v == q if isinstance(q, str) else isinstance(v, float) and abs(v - q) < 1e-4):
                    fallas += 1
                    print(f"   {cid}: ficha {v!r}, documento {q}   <-- DISTINTO")
            faltan, reglas = AVISOS.get(n, (set(), set()))
            sobra = [x for x in rev["errores"] if x["id"] not in reglas]
            fallas += len(sobra) + len(set(rev["faltan"]) - faltan)
            print("   total:", L[B.P].get(B.TOTAL), L[B.P].get(B.TOTALP), "· test:", L[B.P].get(B.c("F304")), "/", L[B.P].get(B.c("L304")), "· corresponde el test:", L[B.P].get(B.c("XFD301")))
            print("   faltan:", rev["faltan"] or "nada", "· avisos esperados:", sorted({x["id"] for x in rev["errores"]} & reglas))
            for x in sobra:
                print(f"   REVISAR {x['nivel']} {x['id']} ({x['celda']}): {x['mensaje']}")
    raise SystemExit(1 if fallas else 0)
