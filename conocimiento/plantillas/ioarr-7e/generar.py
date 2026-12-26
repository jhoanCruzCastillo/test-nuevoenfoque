"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la única hoja del formato
  secciones.json  numerales del formato (0 y A a D) y sus filas
  anexos.json     vacío: el formato no tiene otras hojas
  instructivo/    las indicaciones de cada numeral, un archivo por numeral

Reutiliza el generador del Formato N° 07-C (../ioarr-7c/generar.py): aquí van los campos y las filas de este formato.

Uso:  python -I generar.py
"""
import importlib.util
from pathlib import Path

SALIDA = Path(__file__).resolve().parent


def _modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


G = _modulo('generar_7c', SALIDA.parent / 'ioarr-7c' / 'generar.py')
B = _modulo('preparar_7e', SALIDA / 'preparar_base.py')
F, fila, uno = B.F, G.fila, G.uno
MODOS = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – núcleo ejecutor', 'Obras por impuestos']


def generales():
    out = [uno('0', 'C8', 'Nombre de la inversión'), uno('0', 'E10', 'Código único de la inversión'), uno('0', 'E12', 'Número del Decreto Supremo que declara el estado de emergencia'),
           uno('0', f'F{B.FUERA}', 'Sustento del registro dentro de los 30 días posteriores al plazo de la emergencia')]
    out += [uno('A', f'E{F(r)}', n) for r, n in ((17, 'Función'), (19, 'División funcional'), (21, 'Grupo funcional'), (23, 'Sector responsable'))]
    for sec, ini, sigla in (('B.1', 28, 'la OPMI'), ('B.2', 34, 'la Unidad Formuladora (UF)'), ('B.3', 40, 'la Unidad Ejecutora de Inversiones (UEI)')):
        out += [uno(sec, f'H{F(ini + k)}', f'{n} {sigla}') for k, n in enumerate(('Nivel de gobierno de', 'Entidad a la que pertenece', 'Nombre de la unidad orgánica de', 'Responsable (persona) de'))]
    out += [uno('B.4', f'H{F(46)}', 'Nombre de la Unidad Ejecutora Presupuestal (UEP)'), uno('B.5', f'H{F(49)}', 'Entidad o unidad orgánica responsable de la operación y mantenimiento'),
            uno('C.1', f'F{F(55)}', 'Código de identificación de la Unidad Productora'), uno('C.1', f'F{B.UPN}', 'Nombre de la Unidad Productora')]
    for k in range(B.LUGARES):
        out += fila(B.UBI + k, 'C.1', f'Unidad Productora: localización {k + 1}', G.LUGAR)
    return out


def estado():
    return [uno('D.1', f'C{B.SITUACION}', 'Situación del servicio público antes y después del desastre (o ante el peligro inminente)'),
            uno('D.1', f'C{B.SOLUCION}', 'Características de la solución planteada para restablecer el servicio')]


def especifica():
    return []


def costos():
    mes = lambda cs: {c: (f'Mes {j + 1}', 'n') for j, c in enumerate(cs)}
    out = []
    for k, r in enumerate(B.FF2):
        out += fila(r, 'D.2', f'Activo {k + 1}', G.ACTIVO)
    out += [uno('D.2', f'I{B.ET + k}', n, 'n', 'Costo (S/)') for k, n in enumerate(G.APARTE)] + [uno('D.2', f'I{B.CONTROL}', 'Control concurrente (hasta 2 % del costo total)', 'n', 'Costo (S/)')]
    for k, r in enumerate(B.FF3):
        out += fila(r, 'D.3', f'Activo {k + 1}: inversión (S/)', mes(B.MES))
    for k, n in enumerate(G.APARTE):
        out += fila(B.D3O + k, 'D.3', f'{n}: inversión (S/)', mes(B.MES))
    for k, r in enumerate(B.FF4):
        out += fila(r, 'D.4', f'Activo {k + 1}: meta física', mes(B.MES4))
    return out + G.marcas('D.5', 'Modalidad de ejecución', B.MOD, MODOS)


# Primera fila de cada numeral en el formato oficial.
INICIO = {'0': 3, 'A': 15, 'B': 25, 'B.1': 27, 'B.2': 33, 'B.3': 39, 'B.4': 45, 'B.5': 48, 'C': 51, 'C.1': 53, 'D': 72, 'D.1': 74, 'D.2': 91, 'D.3': 110, 'D.4': 130, 'D.5': 138}
FIN = F(145)

if __name__ == '__main__':
    XLSX = SALIDA / 'base.xlsx'
    for n in ('SALIDA', 'XLSX', 'B', 'F', 'INICIO', 'FIN', 'generales', 'estado', 'especifica', 'costos'):
        assert hasattr(G, n), n
        setattr(G, n, globals()[n])
    G.main()
