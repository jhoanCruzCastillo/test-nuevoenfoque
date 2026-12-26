"""Comprueba las reglas de revisión y las fórmulas del Formato N° 06-B con errores puestos a propósito (sin IA, con Collabora).

El formato oficial no trae un ejemplo con números. Aquí se llena la ficha con el caso de Huaraz, se dañan datos y se mira que
salten las reglas que deben (y ninguna otra). Los daños que no se estorban van juntos en un mismo libro, para calcular menos veces.
También se mira que las marcas del plan de 12.01 caigan en su periodo y qué celdas exige la sección 3 en un proyecto de creación.

Uso:  python pruebas/ftg-6b/probar_formulas.py
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import verificar_casos as v
from calculo import calcular
from calculo import pb as B

serie = lambda a, m, d: (date(a, m, d) - date(1899, 12, 30)).days  # noqa: E731
r1, r4, r5 = B.C901[0][1], B.C904[0][1], B.C905[0][1]
EV, CO, t1 = B.EVAL, B.COST, B.C1003[0]
personal = B.OYM_L[0]
# grupos de daños: {nombre: ({(hoja, celda): valor}, reglas que deben saltar)}
GRUPOS = [{
    "costo de la acción mal multiplicado": ({(CO, f"N{r1[0]}"): 1200000}, {f"costo-{r1[0]}", f"crono-{r4[0]}", "concurrente-piso"}),
    "un periodo del cronograma mal copiado": ({(CO, f"L{r4[1]}"): 1}, {f"crono-{r4[1]}"}),
    "una meta física de más": ({(CO, f"J{r5[2]}"): 50}, {f"metas-{r5[2]}"}),
    "otro costo mal programado": ({(CO, f"D{B.OTROS4 + 1}"): 5}, {"crono-otros-1"}),
    "14 periodos": ({(CO, f"F{B.NUM_P}"): 14}, {"periodos"}),
    "SÍ y NO del aporte": ({(CO, f"C{B.AP_NO}"): "X"}, {"aporte-dos"}),
    "control concurrente de 3 %": ({(CO, f"P{B.CONCURR}"): 400000}, {"concurrente-tope"}),
    "mitigación sin presupuesto": ({(B.AMBI, f"I{B.AMB_E}"): 900000}, {"mitigacion"}),
    "brecha que no cuadra dos años": ({(B.BREC, f"F{B.A706}"): 7, (B.BREC, f"H{B.A706}"): 7}, {"brecha-0"}),
    "dos grados de exposición": ({(B.UP, f"G{B.A308 + 6}"): "X"}, {"exposicion-6"}),
    "peligro con antecedentes sin exposición": ({(B.AREA, f"G{B.PELI + 3}"): "Sí"}, {"exposicion-3"}),
    "dos grados de vulnerabilidad": ({(B.UP, f"J{B.A309}"): "X"}, {"vulnerabilidad-0"}),
    "SÍ y NO del plan operativo": ({(B.UP, f"J{B.PLAN_O + 1}"): "X"}, {"plan-operativo"}),
    "composición que suma 110 %": ({(EV, f"C{B.C1002[0] + 1}"): .5}, {"composicion-0"}),
    "composición del personal incompleta": ({(EV, f"C{personal[2][0][0]}"): .1}, {f"composicion-om-{personal[0]}"}),
    "factor en porcentaje": ({(EV, f"E{B.C1002[0] + 3}"): 79}, {"factores"}),
    "VAN mal copiado": ({(EV, f"F{B.A1004}"): 9}, {"van-0", "sensibilidad"}),
    "11.01 y 11.02 con Sí": ({(B.SOST, f"K{B.S(12)}"): "Sí"}, {"tarifa-dos"}),
    "fin antes del inicio": ({(B.GEST, f"G{B.PASO_ACCION[0]}"): serie(2027, 9, 5)}, {f"fechas-{B.PASO_ACCION[0]}"}),
    "duración que no es la de las fechas": ({(B.GEST, "F4"): 4}, {"duracion"}),
    "meses en vez de años": ({(B.HORI, f"H{B.F(B.HORI, 17)}"): 24}, {"horizonte-H"}),
    "año del indicador": ({(B.P, f"U{B.A104}"): 24}, {"anio-0"}),
}, {
    "costo mayor que 407 000 UIT": ({(CO, f"E{B.OTROS}"): 2300000000}, {"tope-uit", "crono-otros-0"}),
    "problema con el indicador de brecha y otro valor": ({(B.PROB, f"F{B.A501}"): "COPIA", (B.PROB, f"N{B.A501}"): 80}, {"indicador-valor"}),
}, {
    "menos de 750 UIT": ({(CO, f"{c}{r}"): None for r in B.ACC901 for c in "JLMN"} | {(CO, f"{c}{r}"): None for r in B.ACC904 for c in B.PER_4} | {(CO, f"{c}{r}"): None for r in B.ACC905 for c in B.PER_5}
                         | {(B.AMBI, f"I{B.AMB_E + k}"): None for k in range(5)}, {"piso-uit", "concurrente-tope", "concurrente-piso"}),
}]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    datos, creacion = {}, {}
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.submit(v.uno, "huaraz", datos), ex.submit(v.uno, "tarapoto", creacion)
        (_, malos, L, _), (_, _, LC, _) = a.result(), b.result()
        fallas = len(malos) + len(v.revisar(L))
        print("caso sin dañar:", v.revisar(L) or "ninguna regla salta")

        def probar(grupo):
            d = {h: dict(c) for h, c in datos.items()}
            for cambios, _ in grupo.values():
                for (h, c), valor in cambios.items():
                    d[h][c] = d[B.P][f"B{B.A104}"] if valor == "COPIA" else valor
            return grupo, {r.split(" (")[0] for r in v.revisar(calcular(d))}
        for grupo, saltan in ex.map(probar, GRUPOS):
            for nombre, (_, deben) in grupo.items():
                fallas += not deben <= saltan
                print(f"{'bien ' if deben <= saltan else 'FALLA'} {nombre}: {sorted(deben & saltan)}{'' if deben <= saltan else f'; faltó {sorted(deben - saltan)}'}")
            sobran = saltan - set().union(*(x for _, x in grupo.values()))
            fallas += len(sobran)
            print("   reglas de más:", sorted(sobran) or "ninguna")
    g = L[B.GEST]
    # plan de 25 meses desde agosto de 2027, periodos de 3 meses: la 1.ª acción va de abril a agosto de 2028
    marcas = [k + 1 for k, c in enumerate(B.PER_5) if g.get(f"{c}{B.PASO_ACCION[0]}") == "X"]
    fallas += marcas != [3, 4, 5]
    print("marcas de la primera acción:", marcas, "(debe ser 3 a 5)")
    up = (L[B.P].get("XFD2"), LC[B.P].get("XFD2"))
    fallas += up != (1, 0)
    print("existe la unidad productora (Huaraz, Tarapoto):", up, "(debe ser 1 y 0)")
    return fallas


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
