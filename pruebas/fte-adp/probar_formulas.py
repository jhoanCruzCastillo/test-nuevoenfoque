"""Comprueba las fórmulas que la base cambia en 5.03 y 11.03 (con Collabora, sin IA).

  - la lista ordenada de acciones de cada alternativa (columnas auxiliares X y AG), tenga o no excluyentes;
  - el aporte de los beneficiarios (F584 y F658) se resta del costo total en «Financiado con fondos públicos»;
  - el código de la unidad productora (3.01, F16) sale con el nombre de la agencia o la municipalidad tal como lo dan
    los documentos: en el formato oficial, 179 agencias llevan un espacio al final y daban #N/A.
Usa las ayudas de pruebas/fte-riego/calculo.py.

Uso:  python pruebas/fte-adp/probar_formulas.py
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "pruebas" / "fte-riego"))
from calculo import calcular  # noqa: E402

PL = RAIZ / "conocimiento" / "plantillas" / "fte-adp"
PO, CT, UP = "PROBLEMA-OBJETIVO", "COSTO TOTAL", "UNIDAD PRODUCTORA"
# Unidades productoras: (F14, I14, O14, T14), una por cada caso de PARES
UNIDADES = [
    ("Dirección Regional de Agricultura", "Pasco", "AGENCIA AGRARIA OXAPAMPA", ""),
    ("Dirección Regional de Agricultura", "Ayacucho", "AGENCIA AGRARIA HUANTA", ""),
    ("Gerencia de Desarrollo Economico", "Ucayali", "", "MUNICIPALIDAD DISTRITAL DE CAMPOVERDE"),
]
PARES = [("F", "J"), ("N", "FN"), ("JN", "FJN")]  # columnas que usa cada alternativa: F excluyentes, J independientes, N complementarias
OPCIONES = next(c["validacion"]["valores"] for h in json.loads((PL / "anexos.json").read_text(encoding="utf-8"))["hojas"] for c in h["campos"] if c["id"] == "S5!F99")


def caso(par):
    unidad = dict(zip(("F14", "I14", "O14", "T14"), UNIDADES[PARES.index(par)]))
    d, pedidas = {UP: {k: v for k, v in unidad.items() if v}, PO: {}, CT: {"F584": 1500, "F658": 2500, "D573": 10000, "D647": 20000, "I524": 7000, "I598": 9000}}, []
    for alt, cols in enumerate(par):
        ops = OPCIONES[3 * alt:3 * alt + 5]
        d[PO].update({f"{c}{99 + 10 * alt + i}": x for j, c in enumerate(cols) for i, x in enumerate(ops[j::len(cols)])})
        pedidas.append([x[7:].strip() for j in range(len(cols)) for x in ops[j::len(cols)]])
    L = calcular(d, base=PL / "base.xlsx")
    malos = []
    for alt, (cols, p) in enumerate(zip(par, pedidas)):
        got = [(L[PO].get(f"{'X' if not alt else 'AG'}{99 + i}") or "").strip() for i in range(8)]
        if got != p + [""] * (8 - len(p)):
            malos.append(f"alternativa {alt + 1} ({cols}): {got} en vez de {p}")
    for aporte, total, publico in (("F584", "L578", "F586"), ("F658", "L652", "F660")):
        t, f = L[CT].get(total), L[CT].get(publico)
        if not isinstance(t, float) or f != t - d[CT][aporte]:
            malos.append(f"{publico} = {f}: el costo total es {t} y el aporte {d[CT][aporte]}")
    codigo = L[UP].get("F16")
    if not codigo or str(codigo).startswith("#"):
        malos.append(f"F16 = {codigo}: no sale el código de {unidad['O14'] or unidad['T14']}")
    else:
        print(unidad["O14"] or unidad["T14"], "→", codigo)
    return par, malos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    total = 0
    with ThreadPoolExecutor(2) as ex:
        for par, malos in ex.map(caso, PARES):
            total += len(malos)
            print(par, *(malos or ["bien"]), sep="\n   " if malos else " ")
    raise SystemExit(1 if total else 0)
