"""Comprueba las reglas de revisión y las fórmulas del Formato N° 06-A con errores puestos a propósito (sin IA, con Collabora).

El formato oficial no trae un ejemplo con números. Aquí se llena la ficha con el caso de Quillabamba, se daña un dato cada
vez y se mira que salte la regla que debe (y ninguna otra), y que las marcas del plan de 11.01 caigan en su periodo.

Uso:  python pruebas/ftg-6a/probar_formulas.py
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import verificar_casos as v
from calculo import calcular
from calculo import pb as B

serie = lambda a, m, d: (date(a, m, d) - date(1899, 12, 30)).days  # noqa: E731
r1, r4, r5 = B.C801[0][1][0], B.C804[0][1][0], B.C805[0][1][0]
# nombre: ({(hoja, celda): valor}, reglas que deben saltar)
DANIOS = {
    "costo mayor que 750 UIT": ({(B.COST, f"E{B.OTROS}"): 3000000}, {"tope-uit", "crono-otros-0"}),
    "costo de la acción mal multiplicado": ({(B.COST, f"N{r1}"): 1200000}, {f"costo-{r1}", f"crono-{r4}"}),
    "un periodo del cronograma mal copiado": ({(B.COST, f"L{r4}"): 1}, {f"crono-{r4}"}),
    "una meta física de más": ({(B.COST, f"J{r5}"): 50}, {f"metas-{r5}"}),
    "14 periodos": ({(B.COST, f"F{B.NUM_P}"): 14}, {"periodos"}),
    "SÍ y NO del aporte": ({(B.COST, f"C{B.AP_NO}"): "X"}, {"aporte-dos"}),
    "mitigación sin presupuesto": ({(B.AMBI, f"I{B.AMB_E}"): 90000}, {"mitigacion"}),
    "brecha con el signo al revés": ({(B.BREC, f"F{B.A604}"): -64}, {"brecha-negativa-0"}),
    "fin antes del inicio": ({(B.GEST, f"G{B.PASO_ACCION[0]}"): serie(2027, 1, 5)}, {f"fechas-{B.PASO_ACCION[0]}"}),
    "duración que no es la de las fechas": ({(B.GEST, "F4"): 3}, {"duracion"}),
    "meses en vez de años": ({(B.HORI, "H7"): 15}, {"horizonte-H"}),
    "año del indicador": ({(B.P, "U47"): 24}, {"anio-0"}),
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    datos = {}
    n, malos, L, e = v.uno("quillabamba", datos)
    fallas = len(malos) + len(v.revisar(L))
    print("caso sin dañar:", v.revisar(L) or "ninguna regla salta")

    def probar(x):
        nombre, (cambios, deben) = x
        d = {h: dict(c) for h, c in datos.items()}
        for (h, c), valor in cambios.items():
            d[h][c] = valor
        return nombre, deben, {r.split(" (")[0] for r in v.revisar(calcular(d))}
    with ThreadPoolExecutor(2) as ex:
        for nombre, deben, saltan in ex.map(probar, DANIOS.items()):
            fallas += saltan != deben
            print(f"{'bien ' if saltan == deben else 'FALLA'} {nombre}: {sorted(saltan)}{'' if saltan == deben else f'; debía {sorted(deben)}'}")
    g = L[B.GEST]
    # plan de 16 meses desde mayo de 2027, periodos de 2 meses: la 1.ª acción va de setiembre de 2027 a abril de 2028
    marcas = [k + 1 for k, c in enumerate(B.PER_5) if g.get(f"{c}{B.PASO_ACCION[0]}") == "X"]
    fallas += marcas != [3, 4, 5, 6]
    print("marcas de la primera acción:", marcas, "(debe ser 3 a 6)")
    return fallas


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
