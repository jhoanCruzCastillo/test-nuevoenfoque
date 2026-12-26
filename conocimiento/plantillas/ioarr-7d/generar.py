"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la única hoja del formato
  secciones.json  numerales del formato (0 y A a G) y sus filas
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
B = _modulo('preparar_7d', SALIDA / 'preparar_base.py')
F, fila, uno, marcas = B.F, G.fila, G.uno, G.marcas
ACTIVO, APARTE, FUENTES, LUGAR = G.ACTIVO, G.APARTE, G.FUENTES, G.LUGAR
MODOS = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – obras por impuestos']


def generales():
    out = [uno('0', 'C7', 'Nombre de la inversión'), uno('0', 'E9', 'Código único de la inversión'), uno('0', 'E11', 'Número del Decreto Supremo que declara el estado de emergencia'),
           uno('0', f'F{B.FUERA}', 'Sustento del registro dentro de los 30 días posteriores al plazo de la emergencia')]
    out += [uno('A', f'E{F(r)}', n) for r, n in ((17, 'Función'), (19, 'División funcional'), (21, 'Grupo funcional'), (23, 'Sector responsable'), (25, 'Servicio'), (27, 'Tipología de inversión'))]
    for sec, ini, sigla in (('B.1', 32, 'la OPMI'), ('B.2', 38, 'la Unidad Formuladora (UF)'), ('B.3', 44, 'la Unidad Ejecutora de Inversiones (UEI)')):
        out += [uno(sec, f'H{F(ini + k)}', f'{n} {sigla}') for k, n in enumerate(('Nivel de gobierno de', 'Entidad a la que pertenece', 'Nombre de la unidad orgánica de', 'Responsable (persona) de'))]
    out += [uno('B.4', f'H{F(50)}', 'Nombre de la Unidad Ejecutora (UE) presupuestal'), uno('C.1', f'F{F(56)}', 'Código de identificación de la Unidad Productora'), uno('C.1', f'F{B.UPN}', 'Nombre de la Unidad Productora')]
    for k in range(B.LUGARES):
        out += fila(B.UBI + k, 'C.1', f'Unidad Productora: localización {k + 1}', LUGAR)
    return out


def estado():
    return [uno('D.1', f'H{F(84)}', 'Unidad Ejecutora que financiará la operación y mantenimiento'), uno('D.1', f'D{F(87)}', 'Entidad privada a cargo de la operación y mantenimiento'),
            uno('D.1', f'H{F(90)}', 'Organización privada que financiará el mantenimiento')]


def especifica():
    objetivos = ['aumentar el nivel de calidad del servicio para un cambio menor de la demanda', 'reducir los tiempos de producción', 'reducir los tiempos del usuario (colas y desplazamientos)', 'reducir los costos de producción']
    o, s, r, i, m, x = 'Optimización', 'Ampliación marginal del servicio', 'Reposición', 'Rehabilitación de infraestructura', 'Rehabilitación de equipo mayor', 'Rehabilitación'
    out = [uno('E.1', f'C{F(99)}', f'{o}: estado situacional de la oferta existente'), uno('E.1', f'C{F(104)}', f'{o}: restricciones a la provisión del servicio'), uno('E.1', f'C{F(107)}', f'{o}: problema operativo identificado')]
    out += [uno('E.1', f'K{F(111) + k}', f'{o}, objetivo {"abcd"[k]}: {n}', 't', 'Marcar (X)') for k, n in enumerate(objetivos)]
    out += [uno('E.1', f'C{F(119)}', f'{o}: la intervención'), uno('E.1', f'H{F(123)}', f'{o}: unidad de medida de la capacidad de producción'), uno('E.1', f'H{F(125)}', f'{o}: capacidad de producción actual', 'n'),
            uno('E.1', f'H{F(127)}', f'{o}: capacidad de producción con optimización', 'n')]
    out += [uno('E.2.1', f'C{F(137)}', f'{s}: estado situacional de la oferta existente'), uno('E.2.1', f'H{F(145)}', f'{s}: usuarios atendidos actualmente (servicio con conexión domiciliaria)', 'n'),
            uno('E.2.1', f'H{F(146)}', f'{s}: potenciales usuarios que no están siendo atendidos (servicio con conexión domiciliaria)', 'n'), uno('E.2.1', f'H{F(147)}', f'{s}: consumo estimado por familia o conexión domiciliaria'),
            uno('E.2.1', f'H{F(150)}', f'{s}: población para la cual se diseñó la UP (servicio a la población de un área)', 'n'), uno('E.2.1', f'H{F(151)}', f'{s}: población actual en el área de atención', 'n'),
            uno('E.2.1', f'H{F(155)}', f'{s}: unidad de medida de la capacidad de producción'), uno('E.2.1', f'H{F(157)}', f'{s}: capacidad de producción actual', 'n'), uno('E.2.1', f'H{F(159)}', f'{s}: capacidad de producción con IOARR', 'n')]
    out += [uno('E.2.2', f'C{F(168)}', 'Ampliación marginal de la edificación u obra civil: sustento de la necesidad'), uno('E.2.2', f'C{F(175)}', 'Ampliación marginal de la edificación u obra civil: la intervención'),
            uno('E.3', f'C{F(183)}', f'{r}: sustento de la necesidad')]
    for k in range(B.REPUESTOS):
        out += fila(B.REP + k, 'E.3', f'{r}: activo a adquirir {k + 1}', {'C': ('Activo', 't'), 'E': ('Descripción técnica', 't')})
    out += [uno('E.3', f'C{F(197)}', f'{r}: otras inversiones (infraestructura y capacitaciones)'), uno('E.3', f'G{F(205)}', f'{r}: antigüedad del activo a reponer (años)', 'n'), uno('E.3', f'G{F(207)}', f'{r}: estado actual del activo a reponer'),
            uno('E.3', f'G{F(209)}', f'{r}: costo anual de mantenimiento del activo a reponer (S/)', 'n'), uno('E.3', f'G{F(211)}', f'{r}: vida útil del activo nuevo (años)', 'n'), uno('E.3', f'G{F(213)}', f'{r}: costo anual de mantenimiento del activo nuevo (S/)', 'n')]
    out += [uno('E.4.1', f'C{F(220)}', f'{i}: sustento de la necesidad'), uno('E.4.1', f'C{F(228)}', f'{i}: la intervención'), uno('E.4.2', f'H{F(236)}', f'{m}: valor de mercado del equipo (S/)', 'n'),
            uno('E.4.2', f'C{F(240)}', f'{m}: sustento de la necesidad (reporte del área técnica)'), uno('E.4.2', f'C{F(252)}', f'{m}: la intervención'), uno('E.4.3', f'H{F(259)}', f'{x}: antigüedad de la infraestructura o equipo mayor (años)', 'n'),
            uno('E.4.3', f'H{F(261)}', f'{x}: estado actual de la infraestructura o equipo mayor'), uno('E.4.3', f'H{F(263)}', f'{x}: costo anual de mantenimiento antes de rehabilitar (S/)', 'n'),
            uno('E.4.3', f'H{F(265)}', f'{x}: vida útil después de rehabilitar (años)', 'n'), uno('E.4.3', f'H{F(267)}', f'{x}: costo anual de mantenimiento después de rehabilitar (S/)', 'n'), uno('E.5', f'C{F(272)}', 'Inversión masiva: sustento de la necesidad')]
    for k in range(B.ACTIVOS_MASIVA):
        out += fila(B.MAS + k, 'E.5', f'Inversión masiva: activo a intervenir {k + 1}', {'C': ('Activo', 't'), 'E': ('Descripción técnica', 't')})
    for k in range(B.UPS):
        out += fila(B.UP + k, 'E.5', f'Inversión masiva: UP {k + 1}', {'C': ('Código de la UP', 't'), 'D': ('Coordenadas UTM de la UP', 't'), 'F': ('Nombre de la UP', 't'), 'I': ('Localización (centro poblado, distrito, provincia, departamento)', 't')})
    return out


def costos():
    mes = lambda cs: {c: (f'Mes {j + 1}', 'n') for j, c in enumerate(cs)}
    out = []
    for k, r in enumerate(B.FF1):
        out += fila(r, 'F.1', f'Activo {k + 1}', {**ACTIVO, 'J': ('Ejecución física: fecha de inicio', 'f'), 'K': ('Ejecución física: fecha de término', 'f')})
    out += [uno('F.1', f'I{B.ET + k}', n, 'n', 'Costo (S/)') for k, n in enumerate(APARTE)] + [uno('F.1', f'I{B.CONTROL}', 'Control concurrente (hasta 2 % del costo total)', 'n', 'Costo (S/)')]
    out += [uno('F.2', f'E{F(332)}', 'Fecha prevista de inicio de ejecución (mes y año)'), uno('F.2', f'E{F(336)}', 'Número de meses del cronograma de inversión', 'n')]
    for k, r in enumerate(B.FF2):
        out += fila(r, 'F.2', f'Activo {k + 1}: inversión (S/)', mes(B.MES))
    for k, n in enumerate(APARTE):
        out += fila(B.F2O + k, 'F.2', f'{n}: inversión (S/)', mes(B.MES))
    for k, r in enumerate(B.FF3):
        out += fila(r, 'F.3', f'Activo {k + 1}: meta física', mes(B.MES3))
    out += marcas('F.4', 'Modalidad de ejecución', B.MOD, MODOS) + marcas('F.5', 'Fuente de financiamiento', B.FTE, FUENTES)
    s = 'Registro simplificado'
    for k, r in enumerate(B.FG2):
        out += fila(r, 'G.1', f'{s}: activo {k + 1}', {**ACTIVO, **mes(B.MESG)})
    out += [uno('G.1', f'I{B.ETG + k}', f'{s}: {n[0].lower()}{n[1:]}', 'n', 'Costo (S/)') for k, n in enumerate(APARTE)]
    return out + marcas('G.2', f'{s}: modalidad de ejecución', B.MODG, MODOS) + marcas('G.3', f'{s}: fuente de financiamiento', B.FTEG, FUENTES)


# Primera fila de cada numeral en el formato oficial.
INICIO = {'0': 2, 'A': 15, 'B': 29, 'B.1': 31, 'B.2': 37, 'B.3': 43, 'B.4': 49, 'C': 52, 'C.1': 54, 'C.2': 72, 'D': 80, 'D.1': 82, 'E': 92, 'E.1': 96, 'E.2': 132, 'E.2.1': 134, 'E.2.2': 165, 'E.3': 180, 'E.4': 215,
          'E.4.1': 217, 'E.4.2': 234, 'E.4.3': 257, 'E.5': 269, 'F': 308, 'F.1': 310, 'F.2': 330, 'F.3': 353, 'F.4': 361, 'F.5': 368, 'G': 377, 'G.1': 379, 'G.2': 396, 'G.3': 404}
FIN = F(412)

if __name__ == '__main__':
    XLSX = SALIDA / 'base.xlsx'
    for n in ('SALIDA', 'XLSX', 'B', 'F', 'INICIO', 'FIN', 'generales', 'estado', 'especifica', 'costos'):
        assert hasattr(G, n), n
        setattr(G, n, globals()[n])
    G.main()
