"""Recorre las listas de departamento, provincia y distrito de la base de defensa ribereña y comprueba que cada distrito da su ubigeo.

Uso:  python pruebas/fte-defensa-riberena/probar_lugares.py
"""
import html
import re
import sys
import zipfile

import calculo

sys.stdout.reconfigure(encoding="utf-8")
base = (calculo.PLANTILLA / "base.xlsx").read_bytes()
BD = calculo.leer(base)["Base de datos"]
with zipfile.ZipFile(calculo.PLANTILLA / "base.xlsx") as z:
    wb = html.unescape(z.read("xl/workbook.xml").decode("utf-8"))
NOMBRES = {n.lower(): r for n, r in re.findall(r'<definedName [^>]*?name="([^"]+)"[^>]*>([^<]*)', wb)}


def columna(c, a, b):
    return [BD.get(f"{c}{r}") for r in range(a, b + 1)]


def lista(nombre):
    m = re.search(r"\$([A-Z]+)\$(\d+)(?::\$[A-Z]+\$(\d+))?$", NOMBRES.get(str(nombre).lower(), ""))
    return [x for x in columna(m[1], int(m[2]), int(m[3] or m[2])) if x] if m else None


provincias = {k: v for k, v in zip(columna("D", 2, 222), columna("E", 2, 222)) if k}
nombres, codigos = columna("G", 2, 2095), columna("H", 2, 2095)
malos, bien = [], 0
for dep, clave in zip(columna("A", 2, 26), columna("B", 2, 26)):
    for prov in lista(clave) or malos.append(f"{dep}: sin lista de provincias") or []:
        if not provincias.get(prov):
            malos.append(f"{dep} / {prov!r}: no está en la tabla de provincias")
            continue
        cod = provincias[prov][1:5]
        distritos = lista(provincias[prov])
        if not distritos or cod not in codigos:
            malos.append(f"{dep} / {prov}: sin distritos o sin código {cod}")
            continue
        i = codigos.index(cod)
        for d in distritos:
            v = nombres[i:i + 45]
            u = codigos[i + v.index(d)] if d in v else None
            if not u or u[:4] != cod or not u.startswith(clave[1:]):
                malos.append(f"{dep} / {prov} / {d!r}: ubigeo {u}")
            else:
                bien += 1
print(f"distritos con su ubigeo: {bien}; con problema: {len(malos)}")
print("\n".join(malos[:40]))
sys.exit(bool(malos))
