"""Comprueba las reglas de revisión del Formato N° 05-B con errores puestos a propósito (sin IA, con Collabora): llena la ficha con
un caso, daña un dato cada vez y mira que salte la regla que debe y ninguna otra.

Uso:  python pruebas/fmt-5b/probar_formulas.py [1/2 | 2/2]
"""
import sys
import tempfile

import verificar_casos as v
from calculo import pb as B

T, L, U, BL, M, FT = B.TIP, B.LUG, B.UFS, B.BLOQUE, B.MOD, B.FTE
OPT, AMS, AME, AMT, AMI, REP, REH = B.TIPOS
NOM = "Inversiones de reposición de equipo en los puestos de salud en el distrito de Belén, provincia de Maynas, departamento de "
# nombre: (caso, {celda: valor}, reglas que deben saltar, numerales que deben faltar)
DANIOS = {
    "nombre sin el tipo de IOARR": ("belen", {B.NOMBRE: "Mejora de los puestos de salud de Belén, Loreto"}, {"nombre-tipo-1"}),
    "nombre sin el departamento": ("belen", {B.NOMBRE: NOM.replace(", departamento de ", "")}, {"nombre-ambito"}),
    "nombre en mayúsculas": ("belen", {B.NOMBRE: (NOM + "Loreto").upper()}, set()),
    "departamento sin tilde en el nombre": ("belen", {f"B{L[0]}": "Áncash", B.NOMBRE: NOM + "ANCASH"}, set()),
    "sin nombre": ("belen", {B.NOMBRE: None}, set(), {"1"}),
    "tercer tipo que el nombre no dice": ("espinar", {f"B{T[2]}": REP, f"E{T[2]}": 1000}, {"nombre-tipo-3"}),
    "ampliación marginal dicha por su apellido": ("belen", {B.NOMBRE: NOM.replace("reposición", "reposición y liberación de interferencias") + "Loreto", f"B{T[1]}": AMI, f"E{T[1]}": 1000}, set()),
    "sin nombre genérico de las UP": ("belen", {B.UPS: None}, {"up-nombre"}),
    "servicio sin indicador": ("puno", {f"H{BL[1] + 2}": None}, {"brecha-indicador-2"}),
    "indicador sin servicio": ("belen", {f"G{BL[0]}": None}, {"brecha-servicio-1"}),
    "indicador 2 sin repetir el servicio": ("puno", {f"G{BL[1]}": None}, set()),
    "indicador sin sus datos": ("belen", {f"{x}{BL[0] + 4}": None for x in "FHJL"} | {f"H{BL[0] + 6}": None}, {f"brecha-{x}-1" for x in ("unidad", "espacio", "anio", "valor", "contribucion")}),
    "año imposible": ("belen", {f"J{BL[0] + 4}": 206}, {"brecha-anio-raro-1"}),
    "distrito sin provincia": ("puno", {f"C{L[1]}": None}, {"lugar-2"}),
    "provincia sin departamento": ("espinar", {f"B{L[1]}": None}, {"lugar-2"}),
    "tipo sin costo": ("puno", {f"E{T[1]}": None}, {"costo-2"}),
    "costo en cero": ("puno", {f"E{T[2]}": 0}, {"costo-3"}),
    "costo sin tipo": ("puno", {f"B{T[2]}": None}, {"tipo-3"}),
    "tipo repetido": ("puno", {f"B{T[1]}": REH}, {"repetido-1", "repetido-2"}),
    "tipo que no está en la lista": ("belen", {f"B{T[0]}": "Mantenimiento"}, {"valor", "nombre-tipo-1"}),
    "sin modalidad": ("belen", {f"E{M[1]}": None}, {"modalidad"}, {"9"}),
    "sin fuente": ("belen", {f"E{FT[4]}": None}, {"fuente"}, {"10"}),
    "10.1 con SÍ y NO": ("tayacaja", {B.NO_CREDITO: "X"}, {"credito"}),
    "10.1 sin responder": ("belen", {B.NO_CREDITO: None}, {"credito"}, {"10.1"}),
    "endeudamiento con NO": ("tayacaja", {B.SI_CREDITO: None, B.NO_CREDITO: "X"}, {"credito-si"}),
    "SÍ sin la fuente": ("belen", {B.SI_CREDITO: "X", B.NO_CREDITO: None}, {"credito-fuente"}),
    "UF sin entidad": ("puno", {f"B{U[1]}": None}, {"uf-2"}),
    "entidad sin UF": ("puno", {f"E{U[2]}": None}, {"uf-3"}),
    "transfiere una municipalidad": ("belen", {f"B{U[0]}": "Municipalidad Provincial de Maynas", f"E{U[0]}": "Unidad Formuladora"}, {"transferencia"}),
}


def main():
    parte = next((a for a in sys.argv[1:] if "/" in a), None)
    k, n = map(int, parte.split("/")) if parte else (1, 1)
    pd = list(DANIOS.items())[k - 1::n]
    esp = {x: v.esperado(x) for x in {d[1][0] for d in pd}}
    fallas = 0
    with tempfile.TemporaryDirectory() as tmp:
        R = v.fichas({f"d{i}": {**esp[x[1][0]][0], **x[1][1]} for i, x in enumerate(pd)}, tmp)
    for i, (nombre, (_, _, deben, *f)) in enumerate(pd):
        rev = R[f"d{i}"][1]
        saltan, faltan = {x["id"] for x in rev["errores"]}, set(rev["faltan"])
        bien = saltan == deben and faltan == (f[0] if f else set())
        fallas += not bien
        print(f"{'bien ' if bien else 'FALLA'} {nombre}: {sorted(saltan)}{'' if bien else f'; debía {sorted(deben)}'}{' · falta ' + ' '.join(sorted(faltan)) if faltan else ''}")
    print(f"{len(pd)} daños; {fallas} fallas")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
