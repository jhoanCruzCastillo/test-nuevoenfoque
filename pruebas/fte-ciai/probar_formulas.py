"""Comprueba las fórmulas de la ficha en blanco con el ejemplo oficial resuelto (CIAI San Antonio, MIDIS 2024).

Copia los datos de ingreso del ejemplo a la ficha en blanco, la calcula en Collabora (:9980) y compara cada celda con
fórmula con el valor que trae el ejemplo. Las diferencias admitidas son las correcciones de preparar_base.py.

Uso:  python pruebas/fte-ciai/probar_formulas.py [--todo]
"""
import datetime
import html
import re
import sys
import warnings

import calculo as c
import openpyxl

warnings.filterwarnings("ignore")
EJEMPLO = c.RAIZ / "conocimiento/fuentes/midis/4_EJEMPLO_FTE_CIAI_MIDIS.xlsx"


# Diferencias que vienen de una corrección (preparar_base.py dice el motivo de cada una). El resto es un error.
ADMITIDAS = [
    (r"Horizonte!L(9|11|13)", "fecha de hoy"),
    (r"(Horizonte!(H29|[FG]35)|Brecha!.(13|27|47|54)|CostosAlt.!.84|Evaluación Social Alt.!.53)", "años de calendario, no de 365 días"),
    (r"(CostosAlt.!.165|Marco Lógico!H13)", "8.06: los mililitros del muro no se suman a los m²"),
    (r"Evaluación Social Alt1!(.4[5-8]|.5[78]|F6[45]|.7[3-9])", "los costos sin proyecto se restan, no se suman"),
    (r"Evaluación Social Alt[23]!(.4[4-8]|.5[78]|F64)", "una alternativa sin costos no ahorra los de hoy"),
    (r"Problema-Objetivo!F65", "sin comas sueltas entre las acciones que faltan"),
    (r"Evaluación Social Alt3!B\d+", "la alternativa 3 leía una fila más arriba"),
]


def serie(v):
    if isinstance(v, datetime.datetime):
        return (v - datetime.datetime(1899, 12, 30)).total_seconds() / 86400
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    base = openpyxl.load_workbook(c.PLANTILLA / "base.xlsx")
    ej = openpyxl.load_workbook(EJEMPLO, data_only=True)
    datos, fuera = {}, []
    for ws in base:
        tapadas = {(r, k) for m in ws.merged_cells.ranges for r in range(m.min_row, m.max_row + 1) for k in range(m.min_col, m.max_col + 1) if (r, k) != (m.min_row, m.min_col)}
        for x in list(ws._cells.values()):
            if x.protection.locked is False and (x.row, x.column) not in tapadas and ws.title in ej.sheetnames:
                v = serie(ej[ws.title][x.coordinate].value)
                if v not in (None, ""):
                    datos.setdefault(ws.title, {})[x.coordinate] = v
    v = c.calcular(datos)
    n, malas = 0, []
    for ws in base:
        if ws.title not in ej.sheetnames or ws.title in ("Listas", "UBIGEO"):
            continue
        for x in list(ws._cells.values()):
            if x.data_type != "f" or x.column > 16000:
                continue
            a, b = serie(ej[ws.title][x.coordinate].value), v[ws.title].get(x.coordinate)
            n += 1
            a, b = (None if q in ("", 0.0) else q for q in (a, b))
            if a == b or (isinstance(a, float) and isinstance(b, float) and abs(a - b) <= max(1e-6, abs(a) * 1e-9)) or (isinstance(a, str) and isinstance(b, str) and html.unescape(a).split() == html.unescape(b).split()):
                continue
            malas.append((ws.title, x.coordinate, a, b))
    print(f"{sum(map(len, datos.values()))} datos del ejemplo; {n} fórmulas, {len(malas)} distintas")
    return malas, v


if __name__ == "__main__":
    malas, _ = main()
    cuenta = {}
    for m in list(malas):
        motivo = next((t for p, t in ADMITIDAS if re.fullmatch(p, f"{m[0]}!{m[1]}")), None)
        if motivo:
            cuenta[motivo] = cuenta.get(motivo, 0) + 1
            if "--todo" not in sys.argv:
                malas.remove(m)
    for t, k in cuenta.items():
        print(f"   {k:3} por corrección: {t}")
    print(f"{len(malas)} sin explicar" if "--todo" not in sys.argv else "todas:")
    for h, r, a, b in malas:
        print(f"{h}!{r}: ejemplo {str(a)[:160]!r}  ficha {str(b)[:160]!r}")
    raise SystemExit(1 if malas and "--todo" not in sys.argv else 0)
