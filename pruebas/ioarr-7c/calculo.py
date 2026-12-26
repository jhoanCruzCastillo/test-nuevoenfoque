"""Llena la ficha en blanco del Formato N° 07-C, la calcula en Collabora y devuelve los valores (funciones de pruebas/ftg-6a)."""
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PLANTILLA = RAIZ / "conocimiento" / "plantillas" / "ioarr-7c"


def _modulo(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


pb = _modulo("preparar_7c", PLANTILLA / "preparar_base.py")
_c = _modulo("calculo_6a", RAIZ / "pruebas" / "ftg-6a" / "calculo.py")


def calcular(celdas):
    """{celda: valor} → los valores de la única hoja."""
    return _c.calcular({pb.HOJA: celdas}, base=PLANTILLA / "base.xlsx")[pb.HOJA]
