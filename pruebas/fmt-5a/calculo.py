"""Llena la ficha en blanco del Formato N° 05-A, la calcula en Collabora y devuelve los valores (funciones de pruebas/ftg-6a)."""
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PLANTILLA = RAIZ / "conocimiento" / "plantillas" / "fmt-5a"


def _modulo(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


pb = _modulo("preparar_5a", PLANTILLA / "preparar_base.py")
_c = _modulo("calculo_6a", RAIZ / "pruebas" / "ftg-6a" / "calculo.py")


def calcular(celdas):
    """{"J10" | "TEST!E4": valor} → {hoja: {celda: valor}}"""
    datos = {}
    for k, v in celdas.items():
        hoja, _, celda = k.rpartition("!")
        datos.setdefault(hoja or pb.P, {})[celda] = v
    return _c.calcular(datos, base=PLANTILLA / "base.xlsx")
