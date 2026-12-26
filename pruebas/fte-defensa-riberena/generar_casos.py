"""Genera los documentos y las respuestas esperadas de los casos de la FTE de defensas ribereñas (ver motor_casos.py).

Uso:  python pruebas/fte-defensa-riberena/generar_casos.py [sausal …]
"""
import importlib
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import motor_casos  # noqa: E402

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for n in sys.argv[1:] or sorted(p.stem[5:] for p in AQUI.glob("caso_*.py")):
        E = motor_casos.armar(importlib.import_module(f"caso_{n}"), AQUI / f"caso-{n}")
        print(f"caso-{n}: {len(E.celdas)} celdas, {len(E.conflictos)} conflictos, {len(set(E.vacias))} vacías, {len(E.prohibidos)} prohibidos, {len(E.final)} finales, controles {E.controles}")
