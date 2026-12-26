"""Comprueba las fórmulas que la base cambia o que reemplazan a las macros (con Collabora, sin IA).

Uso:  python pruebas/fte-defensa-riberena/probar_formulas.py
"""
import itertools
import random
import sys
from concurrent.futures import ThreadPoolExecutor

from calculo import calcular

sys.stdout.reconfigure(encoding="utf-8")
PO, AT, CT, BR, CE, ES, HE = "PROBLEMA-OBJETIVO", "ANALISIS TÉCNICO", "COSTO TOTAL", "BRECHA DE SERVICIO", "Costos Evitados", "EVALUACION SOCIAL", "HORIZONTE DE EVALUACIÓN"
CI = ["Insuficiente estabilidad de taludes de las riberas de los cauces por procesos de erosión y socavación.", "Inadecuadas capacidades para la gestión del servicio", "Conocimiento inoportuno del peligro."]
ACC = {"1.1": ("Construcción", "Muro de protección"), "1.2": ("Construcción", "Espigón"), "1.3": ("Reparación", "Dique de protección"), "2.1": ("Implementación", "Plan de matenimiento preventivo y correctivo"), "3.1": ("Implementación", "Plataforma de Gestión de Desastres")}


def caso(semilla, llenos):
    """llenos: qué columnas (excluyentes, independientes, complementarias) usa cada alternativa."""
    rnd = random.Random(semilla)
    d = {PO: {"B22": "Desbordes del agua del río.", "B25": "Ineficiente gestión del servicio", "B28": "Baja resiliencia en las Unidades Productoras", "J22": CI[0], "J25": CI[1], "J28": CI[2]}, AT: {}, CT: {}, BR: {}, CE: {}, HE: {"H17": 1, "H24": 30, "H26": 40}}
    for k, (n, a) in ACC.items():
        r = 56 + 3 * (int(k[0]) - 1) + int(k[2]) - 1
        d[PO][f"G{r}"], d[PO][f"I{r}"] = n, a
    pedidas = []
    for alt, cols in enumerate(llenos):
        d[PO][f"B{104 + 10 * alt}"] = f"Alternativa {alt + 1}"
        cod = rnd.sample(list(ACC), 4)
        orden = []
        for j, c in enumerate(cols):
            for i, k in enumerate(cod[j::len(cols)]):
                d[PO][f"{c}{104 + 10 * alt + i}"] = f"a {k}"
                orden.append(k)
        pedidas.append(orden)
    ha, fac, div = [rnd.randint(5, 90) for _ in range(5)], .7, 1.08
    esp = {"cultivo": 0, "terreno": 0}
    d[CE].update({"E45": fac, "I45": div})
    for i, h in enumerate(ha):
        re_, pr, cs, pct, vs = rnd.randint(4000, 20000), round(rnd.uniform(.8, 3), 2), rnd.randint(2000, 9000), rnd.choice([.2, .5, 1]), rnd.randint(4000, 9000)
        d[CE].update({f"H{13 + i}": f"Cultivo {i}", f"K{13 + i}": h, f"E{28 + i}": re_, f"F{28 + i}": pr, f"H{28 + i}": cs, f"H{37 + i}": cs, f"B{13 + i}": f"Sector {i}", f"E{13 + i}": h, f"F{68 + i}": pct, f"H{68 + i}": vs, f"H{83 + i}": vs})
        esp["cultivo"] += h * (re_ * pr - cs) * fac * div
        esp["terreno"] += h * pct * vs / .08 * div
    opt = semilla % 2
    d[BR].update({"F37": 9, "G43": 2, **({"L43": 4} if opt else {})})
    L = calcular(d)
    malos = []
    for alt, orden in enumerate(pedidas):
        got = [L[AT].get(f"D{89 + 37 * alt + i}") or "" for i in range(6)]
        if got[:4] != [ACC[k][1] for k in orden] or any(got[4:]):
            malos.append(f"acciones alternativa {alt + 1}: {got} en vez de {[ACC[k][1] for k in orden]}")
    b, q = L[ES].get("H32"), esp["cultivo"] + esp["terreno"]
    if not isinstance(b, float) or abs(b - q) > 1:
        malos.append(f"beneficios directos {b} en vez de {q:.2f}")
    if L[BR].get("L48") != (4 if opt else 2):
        malos.append(f"oferta {L[BR].get('L48')}")
    return semilla, llenos, malos


if __name__ == "__main__":
    combos = ["F", "J", "N", "FJ", "FN", "JN", "FJN"]
    lotes = [(i, (a, combos[-1 - i])) for i, a in enumerate(combos)] + [(9, ("J",))]
    with ThreadPoolExecutor(2) as ex:
        r = list(ex.map(lambda x: caso(*x), lotes))
    for s, c, m in r:
        print(s, c, "bien" if not m else m)
    sys.exit(any(m for *_, m in r))
