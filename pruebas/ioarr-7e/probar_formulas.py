"""Comprueba las reglas de revisión y las fórmulas del Formato N° 07-E con errores puestos a propósito (sin IA, con Collabora).

El formato oficial no trae un ejemplo con números. Aquí se llena la ficha con un caso, se daña un dato cada vez y se mira que
salte la regla que debe (y ninguna otra). También que D.3 y D.4 sigan a D.2 aunque quede una fila vacía en el medio.

Uso:  python pruebas/ioarr-7e/probar_formulas.py [1/2 | 2/2]
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import verificar_casos as v
from calculo import calcular
from calculo import pb as B

REHAB, REPO, AMO = B.TIPOS
# nombre: (caso, {celda: valor}, reglas que deben saltar)
DANIOS = {
    "reposición y ampliación marginal juntas": ("chosica", {f"C{B.D2 + 2}": REPO, f"F{B.D2 + 2}": "Equipamiento"}, {"tipos-mezclados"}),
    "rehabilitación de un equipo": ("piura", {f"C{B.D2 + 4}": REHAB}, {"rehab-factor"}),
    "reposición de infraestructura": ("piura", {f"C{B.D2}": REPO}, {"repos-factor"}),
    "ampliación marginal que no es infraestructura": ("chosica", {f"F{B.D2}": "Mobiliario"}, {"ampl-factor"}),
    "control concurrente de más de 2 %": ("oyon", {f"I{B.CONTROL}": 300000}, {"control-D.2"}),
    "control concurrente sin pasar de 10 millones": ("piura", {f"I{B.CONTROL}": 5000}, {"control-D.2"}),
    "ejecución física de más de un año": ("acobamba", {f"{B.MES4[2]}{B.D4 + 1}": None, f"{B.MES4[13]}{B.D4 + 1}": 310}, {"plazo"}),
    "un mes mal copiado": ("piura", {f"{B.MES[3]}{B.D3 + 1}": 1}, {"crono-2", "crono-total"}),
    "un mes de la supervisión mal copiado": ("piura", {f"{B.MES[0]}{B.D3O + 1}": 1000}, {"crono-o2", "crono-total"}),
    "una meta física de más": ("moquegua", {f"{B.MES4[5]}{B.D4 + 12}": 30}, {"metas-13"}),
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
        datos = {k: d for k, d in {**v.esperado(caso)[0], **cambios}.items() if d is not None}
        return nombre, deben, {r.split(" (")[0] for r in v.revisar(calcular(datos))}
    fallas = 0
    with ThreadPoolExecutor(2) as ex:
        for nombre, deben, saltan in ex.map(probar, pruebas):
            fallas += saltan != deben
            print(f"{'bien ' if saltan == deben else 'FALLA'} {nombre}: {sorted(saltan)}{'' if saltan == deben else f'; debía {sorted(deben)}'}")
    if not parte or parte.startswith("1/"):
        baja = {str(ini + 1): str(ini + 3) for ini in (B.D2, B.D3, B.D4)}  # el segundo activo de Chosica, en la cuarta fila
        datos = {k: d for k, d in v.esperado("chosica")[0].items()}
        letra = lambda c: (c.rstrip("0123456789"), c.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))  # noqa: E731
        L = calcular({(letra(c)[0] + baja[letra(c)[1]]) if letra(c)[1] in baja else c: d for c, d in datos.items()})
        nombres = [[L.get(f"{q}{ini + k}") or None for k in range(5)] for q, ini in (("D", B.D3), ("D", B.D4))]
        salta = v.revisar(L)
        bien = not salta and all(x[1] is None and x[3] == datos[f"E{B.D2 + 1}"] for x in nombres)
        fallas += not bien
        print("bien " if bien else "FALLA", "D.3 y D.4 con una fila vacía en D.2:", nombres, salta)
    return fallas


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
