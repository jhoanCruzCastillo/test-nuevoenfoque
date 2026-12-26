"""Comprueba las fórmulas de la ficha de riego tecnificado (sin IA, con Collabora).

1. Con los datos del ejemplo oficial da lo mismo que el Excel oficial, salvo donde se corrigió un error suyo (CAMBIAN).
2. Variantes: reposición en otro año, dos cultivos permanentes sin proyecto, métodos cambiados, bombeo, aporte público del 100 %…
   comparadas con cuentas hechas aquí, aparte de la ficha.

Uso:  python pruebas/fts-riego-tecnificado/probar_formulas.py
"""
import copy
import datetime
import re
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor

import openpyxl

from calculo import calcular, pb as B

warnings.filterwarnings("ignore")
# En Kc el ejemplo ponía los cultivos en otro orden que en la hoja 2 (y con las áreas de la quinua y el haba cruzadas):
# fila oficial → fila de la ficha preparada, por sus áreas.
KC_FILAS = {19: 20, 20: 21, 21: 19, 48: 49, 49: 50, 50: 48}
AREAS = (B.KC, B.DEM, B.BHI)


def oficial():
    v = openpyxl.load_workbook(B.FUENTE, data_only=True)
    datos = {}
    for h, rs in B.INGRESOS.items():
        d = datos[h] = {}
        for c in B.celdas(rs):
            x = v[h][c].value
            if isinstance(x, datetime.datetime):
                x = (x - datetime.datetime(1899, 12, 30)).days
            if h == B.KC or x is None or (isinstance(x, str) and not x.strip()):
                continue
            d[c] = x
    for a, b in {**KC_FILAS, 74: 51}.items():
        for c in B.MESES:
            if (x := v[B.KC][f"{c}{a}"].value) is not None:
                datos[B.KC][f"{c}{b}"] = x
    # La hoja 2 y Kc no coincidían en setiembre y octubre: se pone lo de Kc, que es lo que usaba el cálculo oficial.
    datos[B.BAL].update({"D100": 5, "E101": None})
    return v, datos


def poner(datos, cambios):
    d = copy.deepcopy(datos)
    for (h, c), x in cambios.items():
        d[h][c] = x
    return d


def van(tasa, flujos):
    return sum(f / (1 + tasa) ** k for k, f in enumerate(flujos))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    v, datos = oficial()
    fallas = 0
    bal, cos, ben = B.BAL, B.COS, B.BEN
    casos = {
        "ejemplo oficial": {},
        "reposición en el año 3": {(cos, "G109"): 3},
        "segundo permanente sin proyecto": {**{(ben, c): None for c in B.celdas(["C36:L38", "C41:L41"])}, (ben, "B35"): "PALTO", (ben, "C36"): 2, (ben, "C37"): 1000, (ben, "F37"): 3000, (ben, "C38"): 2, (ben, "C41"): 500},
        "tercer estacional con proyecto": {(ben, "E49"): "OCA", (ben, "E50"): 2, (ben, "E51"): 5000, (ben, "E52"): 1, (ben, "E55"): 1000},
        "todo por goteo": {**{(bal, f"{c}90"): "GOTEO" for c in "CDEF"}, (bal, "E85"): 20, (bal, "E81"): None},
        "bombeo eléctrico": {(cos, "C45"): 10, (cos, "I127"): 6, (cos, "I128"): 200, (cos, "I131"): .5},
        "bombeo a combustión": {(cos, "C45"): 10, (cos, "I127"): 6, (cos, "I128"): 200, (cos, "I134"): .05, (cos, "I135"): 16},
        "aporte público del 100 %": {(cos, "J64"): 1},
        "dos módulos de capacitación": {(cos, "F39"): 2},
        "vacía": None,
    }
    with ThreadPoolExecutor(2) as ex:
        L = dict(zip(casos, ex.map(lambda c: calcular(poner(datos, c) if c is not None else {}), casos.values())))
    o = L["ejemplo oficial"]
    dif = []
    for h in B.ORDEN[:9]:
        for fila in v[h].iter_rows():
            for c in fila:
                if isinstance(c.value, (int, float)) and not isinstance(c.value, bool):
                    if h == B.KC and c.row not in (12, 23, 41, 53, 67, 79):
                        continue
                    if h == B.BAL and c.coordinate in ("G100", "E101", "G101"):  # las cambia oficial(): el ejemplo se contradecía entre hojas
                        continue
                    x = o[h].get(c.coordinate)
                    if not (isinstance(x, float) and abs(x - c.value) <= 1e-6 * max(1, abs(c.value))) and not (c.value == 0 and x in (None, "")):
                        dif.append(f"{h}!{c.coordinate}: {c.value} → {x}")
    print("ejemplo oficial, distintas del Excel oficial:", len(dif), dif[:40])

    def ver(nombre, que, sale, debe):
        nonlocal fallas
        mal = not (isinstance(sale, float) and abs(sale - debe) < .01)
        fallas += mal
        print(f"{'FALLA' if mal else 'bien '} {nombre}: {que} = {sale} (debe ser {round(debe, 4)})")
    for h, d in L["vacía"].items():
        for c, x in d.items():
            if isinstance(x, str) and re.match(r"#|Err:", x):
                fallas += 1
                print("FALLA vacía:", h, c, x)
    fl = lambda n: [L[n][ben][f"E{r}"] for r in range(88, 99)]  # noqa: E731
    a, b = fl("ejemplo oficial"), fl("reposición en el año 3")
    ver("reposición en el año 3", "flujo del año 3", b[3], a[3] - 45000)
    ver("reposición en el año 3", "flujo del año 5", b[5], a[5] + 45000)
    ver("reposición en el año 3", "VAN", L["reposición en el año 3"][ben]["C103"], van(.08, b))
    n = "segundo permanente sin proyecto"
    for k in (1, 3, 4, 10):
        ver(n, f"flujo del año {k}", fl(n)[k], a[k] - (2 * (3000 if k > 3 else 1000) * 2 - 2 * 500))
    n = "tercer estacional con proyecto"
    ver(n, "flujo del año 7", fl(n)[7], a[7] + 2 * 5000 - 2 * 1000)
    n = "todo por goteo"
    ofi = v[B.DEM]
    for m, c in enumerate(B.MES_D):
        ar = [datos[bal].get(f"{k}{92 + m}") or 0 for k in "CDEF"]
        kc = [datos[B.KC].get(f"{B.MESES[m]}{48 + j}") or 0 for j in range(4)]
        neta = max(0, ofi[f"{c}10"].value * (sum(x * y for x, y in zip(ar, kc)) / sum(ar) if sum(ar) else 0) - ofi[f"{c}13"].value)
        ver(n, f"demanda del mes {m + 1}", L[n][bal][f"H{92 + m}"], neta / .9 * 10 * ofi[f"{c}18"].value * sum(ar))
    ver("bombeo eléctrico", "gasto de impulsión", L["bombeo eléctrico"][cos]["H120"], 10 * .7457 * 6 * 200 * .5)
    ver("bombeo a combustión", "gasto de impulsión", L["bombeo a combustión"][cos]["H120"], 10 * 6 * 200 * .05 * 16)
    ver("aporte público del 100 %", "aporte de los beneficiarios", L["aporte público del 100 %"][cos]["G65"], 0)
    ver("aporte público del 100 %", "aporte del Estado", L["aporte público del 100 %"][cos]["G64"], 427000)
    n = "dos módulos de capacitación"
    ver(n, "costo total", L[n][cos]["G63"], L[n][cos]["H41"])
    return fallas + len(dif)


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
