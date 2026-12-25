"""Comprueba las fórmulas de la ficha en blanco con el ejemplo resuelto que trae el formato oficial (CSMC El Agustino).

Copia los datos de ingreso del ejemplo a la ficha en blanco, la calcula en Collabora (:9980) y compara cada celda con
fórmula con el valor que guarda el formato oficial. Lo hace dos veces: con las fórmulas de fábrica en las celdas que
corrige preparar_base.py (todo debe dar igual) y con las corregidas (qué celdas cambian: --todo las lista).

Uso:  python pruebas/fte-salud-mental/probar_formulas.py [--todo]
"""
import datetime
import html
import re
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor

import calculo as c
import openpyxl

warnings.filterwarnings("ignore")
EJEMPLO = c.RAIZ / "conocimiento/fuentes/minsa/1_FORMATO_FTE_CSMC.xlsm"
VISIBLES = ["Sección A", "FTE Sección B-F", "Alt 2", "Sección G", "Sección H", "Sección I", "Sección J", "Sección K", "PDE"]


def serie(v):
    if isinstance(v, datetime.datetime):
        return (v - datetime.datetime(1899, 12, 30)).total_seconds() / 86400
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v


def original(files, hojas, ejf):
    """La ficha con las fórmulas de fábrica en las celdas que corrige preparar_base.py."""
    for hoja, fs in c.pb.FORMULAS.items():
        h = c.H.Hoja(files[hojas[hoja]].decode("utf-8"))
        for ref in fs:
            x, v = h.celda(ref), ejf[hoja][ref].value
            a = c.H.sin_tipo(x[0])
            if isinstance(v, str) and v.startswith("="):
                x[0], x[1] = a, f"<f>{c.H.escapar(v[1:])}</f>"
            elif isinstance(v, (int, float)):
                x[0], x[1] = a, f"<v>{v!r}</v>"
            else:
                x[0], x[1] = (a, None) if v is None else (a + ' t="inlineStr"', f"<is><t>{c.H.escapar(str(v))}</t></is>")
        files[hojas[hoja]] = h.xml().encode("utf-8")


def comparar(v, base, ej):
    n, malas = 0, []
    for hoja in VISIBLES:
        for x in list(base[hoja]._cells.values()):
            if x.data_type != "f" or x.column > 16000:
                continue
            a, b = serie(ej[hoja][x.coordinate].value), v[hoja].get(x.coordinate)
            n += 1
            a, b = (None if q in ("", 0.0) else q for q in (a, b))
            if a == b or (isinstance(a, float) and isinstance(b, float) and abs(a - b) <= max(1e-6, abs(a) * 1e-9)) or (isinstance(a, str) and isinstance(b, str) and html.unescape(a).split() == html.unescape(b).split()):
                continue
            malas.append((hoja, x.coordinate, a, b))
    return n, malas


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    base = openpyxl.load_workbook(c.PLANTILLA / "base.xlsx")
    ej, ejf = openpyxl.load_workbook(EJEMPLO, data_only=True), openpyxl.load_workbook(EJEMPLO)
    datos = {}
    for hoja, rs in {**c.pb.INGRESOS}.items():
        for ref in c.pb.celdas(rs):
            v = serie(ej[hoja][ref].value)
            if v not in (None, "") and base[hoja][ref].data_type != "f":
                datos.setdefault(hoja, {})[ref] = v
    with ThreadPoolExecutor(2) as ex:
        a = ex.submit(c.calcular, datos, antes=lambda f, h: original(f, h, ejf))
        b = ex.submit(c.calcular, datos)
        n, malas = comparar(a.result(), base, ej)
        _, cambian = comparar(b.result(), base, ej)
    print(f"{sum(map(len, datos.values()))} datos del ejemplo; {n} fórmulas")
    print(f"con las fórmulas de fábrica: {len(malas)} distintas del ejemplo (se espera 0)")
    for h, r, x, y in malas[:60]:
        print(f"   {h}!{r}: ejemplo {str(x)[:120]!r}  ficha {str(y)[:120]!r}")
    print(f"con las correcciones cambian {len(cambian)} celdas")
    if "--todo" in sys.argv:
        for h, r, x, y in cambian:
            print(f"   {h}!{r}: ejemplo {str(x)[:120]!r}  ficha {str(y)[:120]!r}")
    return malas


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
