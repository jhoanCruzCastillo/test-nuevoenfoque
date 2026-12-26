"""Comprueba las reglas de revisión y las fórmulas del Formato N° 07-D con errores puestos a propósito (sin IA, con Collabora).

El formato oficial no trae un ejemplo con números. Aquí se llena la ficha con un caso, se daña un dato cada vez y se mira que
salte la regla que debe (y ninguna otra). También que C.2 siga a F.1 y G.1 aunque quede una fila vacía en el medio.

Uso:  python pruebas/ioarr-7d/probar_formulas.py [1/2 | 2/2]
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import verificar_casos as v
from calculo import calcular
from calculo import pb as B

serie = lambda a, m, d: (date(a, m, d) - date(1899, 12, 30)).days  # noqa: E731
F = B.F
# nombre: (caso, {celda: valor}, reglas que deben saltar)
DANIOS = {
    "optimización de más de 20 %": ("trujillo", {f"H{F(127)}": 1500}, {"incremento-opt"}),
    "ampliación del servicio de más de 20 %": ("ilave", {f"H{F(159)}": 2.4}, {"incremento-ams"}),
    "equipo de menos de 750 UIT": ("estrecho", {f"H{F(236)}": 3900000}, {"valor-equipo"}),
    "término antes del inicio": ("callao", {f"K{B.F1}": serie(2027, 3, 1)}, {"fechas-1"}),
    "ejecución de más de un año": ("callao", {f"K{B.F1 + 1}": serie(2028, 6, 30)}, {"plazo"}),
    "activo de más de 75 UIT en el simplificado": ("kimbiri", {f"I{B.G2}": 428700, f"{B.MESG[1]}{B.G2}": 428700}, {"tope-g-1"}),
    "activos de 75 UIT o menos en el completo": ("callao", {f"I{B.F1}": 100000, f"I{B.F1 + 1}": 90000}, {"tope-f", "crono-1", "crono-2", "crono-total"}),
    "un mes mal copiado": ("callao", {f"{B.MES[4]}{B.F2 + 1}": 1}, {"crono-2", "crono-total"}),
    "un mes de la supervisión mal copiado": ("callao", {f"{B.MES[4]}{B.F2O + 1}": 1}, {"crono-o2", "crono-total"}),
    "un mes mal copiado en el simplificado": ("kimbiri", {f"{B.MESG[2]}{B.G2 + 3}": 1}, {"crono-g-4"}),
    "una meta física de más": ("callao", {f"{B.MES3[2]}{B.F3}": 300}, {"metas-1"}),
    "control concurrente de más de 2 %": ("trujillo", {f"I{B.CONTROL}": 300000}, {"control-F.1"}),
    "control concurrente sin pasar de 10 millones": ("callao", {f"I{B.CONTROL}": 5000}, {"control-F.1"}),
    "número de meses distinto del cronograma": ("callao", {f"E{F(336)}": 6}, {"meses"}),
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parte = next((a for a in sys.argv[1:] if "/" in a), None)
    pruebas = list(DANIOS.items())
    if parte:
        k, n = map(int, parte.split("/"))
        pruebas = pruebas[k - 1::n]

    def probar(x):
        nombre, (caso, cambios, deben) = x
        return nombre, deben, {r.split(" (")[0] for r in v.revisar(calcular({**v.esperado(caso)[0], **cambios}))}
    fallas = 0
    with ThreadPoolExecutor(2) as ex:
        for nombre, deben, saltan in ex.map(probar, pruebas):
            fallas += saltan != deben
            print(f"{'bien ' if saltan == deben else 'FALLA'} {nombre}: {sorted(saltan)}{'' if saltan == deben else f'; debía {sorted(deben)}'}")
    if not parte or parte.startswith("1/"):
        d = v.esperado("callao")[0]
        salto = {c.replace(str(B.F1 + 1), str(B.F1 + 3)) if c[1:] == str(B.F1 + 1) else c: x for c, x in d.items()}  # el segundo activo, en la cuarta fila
        L = calcular(salto)
        c2 = [[L.get(f"{q}{B.C2 + k}") for q in "CDF"] for k in range(5)]
        bien = [x[0] or None for x in c2] == ["Sí", "Sí", "No", "No", None]
        fallas += not bien
        print("bien " if bien else "FALLA", "C.2 con una fila vacía en F.1:", c2)
    return fallas


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
