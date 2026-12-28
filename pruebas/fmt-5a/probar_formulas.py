"""Comprueba el test de riesgo y las reglas de revisión del Formato N° 05-A con errores puestos a propósito (sin IA, con Collabora).

  1. El test: respuestas distintas contra los puntajes y los rangos del Anexo N° 10, escritos aquí aparte de la ficha.
  2. Las reglas: se llena la ficha con un caso, se daña un dato cada vez y se mira que salte la regla que debe (y ninguna otra).

Uso:  python pruebas/fmt-5a/probar_formulas.py [1/2 | 2/2]
"""
import random
import sys
import tempfile
from datetime import date

import verificar_casos as v
from calculo import pb as B

c = B.c
UIT = 5500
# Anexo N° 10, tabla 03, en el orden de las listas de la ficha
PUNTOS = [(0, 1), (1, 0), (1, .5, .5, 0), (1, 0), (1, 0), (1, .5, 0), (1, 0), (1, 0), (1, .5, 0), (1, 0), (1, 0), (1, 0), (1, 0)]
OPC = [v.CAMPOS[f"TEST!E{4 + k}"]["validacion"]["valores"] for k in range(13)]


def anexo10(resp, monto):
    p = sum(PUNTOS[k][r] for k, r in enumerate(resp))
    riesgo = 0 if p <= 4.5 else 1 if p <= 8.5 else 2
    valor = 0 if monto <= 15000 * UIT else 1 if monto < 407000 * UIT else 2
    # gráfico 01: baja si los dos son bajos; mediana si uno es bajo y el otro medio; alta en lo demás
    comp = "Baja Complejidad" if riesgo + valor == 0 else "Mediana Complejidad" if riesgo + valor == 1 else "Alta complejidad"
    return p, ("Riesgo bajo", "Riesgo medio", "Riesgo alto")[riesgo], comp


def con_test(resp, monto):
    return {c("K8"): "X", c("J214"): monto, **{f"TEST!E{4 + k}": OPC[k][r] for k, r in enumerate(resp)}}


def pruebas_test():
    az = random.Random(5)
    menor, mayor = [min(range(len(p)), key=p.__getitem__) for p in PUNTOS], [max(range(len(p)), key=p.__getitem__) for p in PUNTOS]
    hasta = lambda n: [mayor[k] if k < n else menor[k] for k in range(13)]  # noqa: E731
    medio = lambda n: [1 if k in (2, 5, 8) and k >= n else x for k, x in enumerate(hasta(n))]  # noqa: E731
    B1, B2 = 15000 * UIT, 407000 * UIT
    out = [(menor, 10e6), (mayor, 10e6), (hasta(4), B1), (hasta(5), B1), (medio(3), B1 + 1), (hasta(8), B2 - 1), (hasta(9), B1), (menor, B2), (menor, B2 - 1), (hasta(5), B1 + 1)]
    return out + [([az.randrange(len(p)) for p in PUNTOS], az.choice([8e6, 60e6, 120e6, 2.3e9])) for _ in range(14)]


serie = v.serie
RIE, BEN, UP, D, M, FT = B.RIE, B.BEN, B.UP, B.DOC, B.MOD, B.FTE
# nombre: (caso, {celda: valor}, reglas que deben saltar)
DANIOS = {
    "proyecto y programa a la vez": ("lircay", {c("S8"): "X"}, {"tipo", "enfoque-programa", "doc-perfil"}),
    "pregunta 1 con SÍ y NO": ("lircay", {c("O21"): "X"}, {"pregunta-1", "sin-competencia"}),
    "sin competencia ni convenio": ("lircay", {c("M21"): None, c("O21"): "X"}, {"sin-competencia"}),
    "convenio sin su número": ("moyobamba", {c("H44"): None}, {"convenio-2"}),
    "fase BIM sin marcar BIM": ("lircay", {c("D32"): "X"}, {"bim-sin"}),
    "BIM sin fase": ("lircay", {c("D29"): "X"}, {"bim-fase"}),
    "dos enfoques": ("lircay", {c("J37"): "X"}, {"enfoque", "doc-perfil", "pred-up"}),
    "tipología PMP en un PI": ("lircay", {c("D39"): B.PMP[0]}, {"pmp-sin"}),
    "PMP sin tipología": ("pisco", {c("D39"): None}, {"pmp"}),
    "dispositivo sin fecha": ("pisco", {c("K50"): None}, {"dispositivo-3"}),
    "UF secundaria en un PI": ("lircay", {f"N{B.UFS[0]}": "Otra UF"}, {"uf-secundaria"}),
    "función secundaria en un PI": ("lircay", {f"B{B.FUN2[0]}": "20 Salud"}, {"funcional-secundaria"}),
    "dos naturalezas": ("lircay", {c("V118"): "X"}, {"naturaleza"}),
    "naturaleza distinta de la del test": ("moyobamba", {"TEST!E6": OPC[2][0]}, {"naturaleza-test"}),
    "UP lineal y test que dice no lineal": ("moyobamba", {"TEST!E7": OPC[3][1]}, {"tipo-up-test"}),
    "UP lineal sin coordenada": ("moyobamba", {f"AO{UP[0]}": None}, {"up-lineal-1"}),
    "UP sin nombre": ("tumbes", {f"F{UP[2]}": None}, {"up-nombre-3"}),
    "UP sin código": ("tumbes", {f"B{UP[1]}": None}, {"up-codigo-2"}),
    "ANP sin riesgo ambiental": ("moyobamba", {f"B{RIE[2]}": None, f"G{RIE[2]}": None}, {"anp-riesgo"}),
    "ANP y test que dice que no": ("moyobamba", {"TEST!E10": OPC[6][1]}, {"anp-test"}),
    "población de hace más de cinco años": ("lircay", {f"J{B.DIR[0]}": 2018}, {"poblacion-antigua-1"}),
    "población sin año": ("lircay", {f"J{B.DIR[0]}": None}, {"poblacion-anio-1"}),
    "solo población indirecta": ("lircay", {f"{x}{B.DIR[0]}": None for x in "B G H J K P V AA".split()}, {"poblacion-directa"}),
    "indicador sin tipo ni contribución": ("lircay", {f"O{B.BRE[0]}": None, f"AA{B.BRE[0]}": None}, {"brecha-tipo-1", "brecha-contribucion-1"}),
    "costos de proyecto y de programa": ("lircay", {f"J{B.PROG[0]}": 500000}, {"costos-dos", "costo-programa"}),
    "programa con costos de proyecto": ("ica", {f"J{B.FACTOR[0]}": 500000}, {"costos-dos", "costo-proyecto"}),
    "nadie opera": ("lircay", {c("E253"): None, c("H253"): None, c("R253"): None}, {"oym-no"}),
    "la UE opera y falta cuál": ("pisco", {c("E261"): None, c("J261"): None}, {"oym-si"}),
    "riesgo marcado sin describir": ("lircay", {f"G{RIE[1]}": None}, {"riesgo-2"}),
    "beneficio descrito sin marcar": ("lircay", {f"B{BEN[1]}": None}, {"beneficio-2"}),
    "simplificada con más de 750 UIT": ("lircay", {f"J{B.FACTOR[0]}": 3684500}, {"doc-fts"}),
    "baja y mediana con menos de 750 UIT": ("lircay", {f"D{D[0]}": None, f"D{D[2]}": "X"}, {"doc-menor"}),
    "PRED sin perfil": ("tumbes", {f"D{D[3]}": None, f"D{D[2]}": "X"}, {"doc-perfil"}),
    "endeudamiento externo sin perfil": ("moyobamba", {f"D{FT[2]}": "X", f"D{FT[0]}": None}, {"doc-perfil", "nota-conceptual"}),
    "complejidad alta con ficha": ("moyobamba", {**{f"TEST!E{4 + k}": OPC[k][max(range(len(p)), key=p.__getitem__)] for k, p in enumerate(PUNTOS) if k not in (2, 3)}}, {"doc-compleja"}),
    "perfil con complejidad mediana": ("moyobamba", {f"D{D[2]}": None, f"D{D[3]}": "X"}, {"doc-simple"}),
    "test incompleto": ("moyobamba", {"TEST!E12": None}, {"test-9"}),
    "financia el sector sin riesgo financiero": ("tumbes", {f"B{RIE[8]}": None, f"G{RIE[8]}": None}, {"riesgo-financiero"}),
    "sin modalidad de ejecución": ("lircay", {f"D{M[1]}": None}, {"modalidad"}),
    "fin antes del inicio": ("ica", {c("K379"): serie(date(2027, 1, 5))}, {"fechas-b"}),
}


def main():
    parte = next((a for a in sys.argv[1:] if "/" in a), None)
    k, n = map(int, parte.split("/")) if parte else (1, 1)
    pt, pd = pruebas_test()[k - 1::n], list(DANIOS.items())[k - 1::n]
    esp = {x: v.esperado(x) for x in v.AVISOS}
    casos = {f"t{i}": con_test(*x) for i, x in enumerate(pt)} | {f"d{i}": {**esp[x[1][0]][0], **x[1][1]} for i, x in enumerate(pd)}
    fallas = 0
    with tempfile.TemporaryDirectory() as tmp:
        R = v.fichas(casos, tmp)
    for i, (resp, monto) in enumerate(pt):
        L = R[f"t{i}"][0]
        sale = (L["TEST"].get("F17"), L[B.P].get(c("F304")), L[B.P].get(c("L304")))
        bien = sale == anexo10(resp, monto)
        fallas += not bien
        print(f"{'bien ' if bien else 'FALLA'} test {resp} con {monto / UIT:,.0f} UIT: {sale}{'' if bien else f'; debía {anexo10(resp, monto)}'}")
    for i, (nombre, (caso, _, deben)) in enumerate(pd):
        rev = R[f"d{i}"][1]
        faltan, avisos = v.AVISOS[caso]
        saltan = {x["id"] for x in rev["errores"]} - (avisos - deben)
        bien = saltan == deben
        fallas += not bien
        print(f"{'bien ' if bien else 'FALLA'} {nombre}: {sorted(saltan)}{'' if bien else f'; debía {sorted(deben)}'}{' · falta ' + ' '.join(rev['faltan']) if rev['faltan'] else ''}")
    print(f"{len(pt)} del test y {len(pd)} daños; {fallas} fallas")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
