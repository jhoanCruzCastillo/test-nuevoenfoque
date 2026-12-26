"""Comprueba que las acciones de 5.03 pasan en orden a las metas de 8.06, tenga o no excluyentes la alternativa (con Collabora, sin IA).

Uso:  python pruebas/fte-riego/probar_acciones.py
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import caso_vicus
from calculo import calcular

PO, AT = "PROBLEMA-OBJETIVO", "ANALISIS TÉCNICO"
PARES = [("F", "J"), ("N", "FN"), ("JN", "FJN")]  # columnas que usa cada alternativa: F excluyentes, J independientes, N complementarias


def caso(par):
    acc = caso_vicus.ACCIONES
    d = {PO: {}}
    for k, (n, a) in acc.items():
        r = 56 + 3 * (int(k[0]) - 1) + int(k[2]) - 1
        d[PO][f"G{r}"], d[PO][f"I{r}"] = n, a
    pedidas = []
    for alt, cols in enumerate(par):
        cod = list(acc)[alt:alt + 5]
        d[PO][f"B{104 + 10 * alt}"] = f"Alternativa {alt + 1}"
        d[PO].update({f"{c}{104 + 10 * alt + i}": f"a {k}" for j, c in enumerate(cols) for i, k in enumerate(cod[j::len(cols)])})
        pedidas.append([acc[k] for j in range(len(cols)) for k in cod[j::len(cols)]])
    L = calcular(d)[AT]
    malos = []
    for alt, (cols, p) in enumerate(zip(par, pedidas)):
        filas = [89 + 37 * alt + i for i in range(8)]
        got = [(L.get(f"B{r}") or "", L.get(f"D{r}") or "") for r in filas]
        if got != [tuple(x) for x in p] + [("", "")] * (8 - len(p)):
            malos.append(f"alternativa {alt + 1} ({cols}): {got} en vez de {p}")
    return par, malos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    total = 0
    with ThreadPoolExecutor(2) as ex:
        for par, malos in ex.map(caso, PARES):
            total += len(malos)
            print(par, *(malos or ["bien"]), sep="\n   " if malos else " ")
    raise SystemExit(1 if total else 0)
