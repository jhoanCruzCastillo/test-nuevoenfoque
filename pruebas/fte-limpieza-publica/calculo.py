"""Llena la ficha en blanco de limpieza pública con datos, la calcula en Collabora y devuelve los valores de las celdas
(las funciones son las del Formato N° 06-A)."""
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PLANTILLA = RAIZ / "conocimiento" / "plantillas" / "fte-limpieza-publica"


def modulo(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


pb = modulo("preparar_lp", PLANTILLA / "preparar_base.py")
_c = modulo("calculo_6a", RAIZ / "pruebas" / "ftg-6a" / "calculo.py")
leer = _c.leer


def calcular(datos, base=PLANTILLA / "base.xlsx", **k):
    return leer(_c.convertir(_c.llenar(datos, base=base, **k)))
