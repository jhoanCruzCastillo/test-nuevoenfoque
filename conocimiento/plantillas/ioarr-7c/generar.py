"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la única hoja del formato
  secciones.json  numerales del formato (0 y A a G) y sus filas
  anexos.json     vacío: el formato no tiene otras hojas
  instructivo/    las indicaciones de cada numeral, un archivo por numeral

El Formato N° 07-C no trae un instructivo aparte: indicaciones.md reúne las notas del propio formato, la Directiva
N° 001-2019-EF/63.01, el Reglamento y los Lineamientos de IOARR del MEF, y cita de dónde sale cada indicación.

Uso:  python -I generar.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

SALIDA = Path(__file__).resolve().parent


def _modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = _modulo('generar_ciai', SALIDA.parent / 'fte-ciai' / 'generar.py')  # agrega site-packages y trae Base, campo…
B = _modulo('preparar_7c', SALIDA / 'preparar_base.py')
from openpyxl.utils import get_column_letter  # noqa: E402

XLSX = SALIDA / 'base.xlsx'
F = B.F
LUGAR = {'C': ('Departamento', 't'), 'D': ('Provincia', 't'), 'E': ('Distrito', 't'), 'F': ('Centro poblado', 't'), 'G': ('Coordenadas UTM', 't')}
ACTIVO = {'C': ('Tipo de IOARR', 't'), 'D': ('Naturaleza de la acción', 't'), 'E': ('Activo', 't'), 'F': ('Tipo de factor productivo', 't'), 'G': ('Unidad de medida', 't'), 'H': ('Cantidad', 'n'),
          'I': ('Costo de inversión (S/)', 'n')}
APARTE = ['Expediente técnico o documento equivalente', 'Supervisión', 'Liquidación']
MODOS = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – núcleo ejecutor', 'Obras por impuestos']
FUENTES = ['Recursos ordinarios', 'Recursos directamente recaudados', 'Recursos por operaciones oficiales de crédito', 'Donaciones y transferencias', 'Recursos determinados']


def fila(f, sec, rotulo, cols):
    """Una fila del formato: `cols` es {columna: (nombre, tipo)}."""
    return [(f'{c}{f}', sec, rotulo, nombre, tipo) for c, (nombre, tipo) in cols.items()]


def uno(sec, celda, nombre, tipo='t', columna=''):
    return (celda, sec, nombre, columna, tipo)


def marcas(sec, que, ini, nombres):
    return [uno(sec, f'F{ini + k}', f'{que}: {n}', 't', 'Marcar (X)') for k, n in enumerate(nombres)]


def generales():
    out = [uno('0', 'C8', 'Nombre de la inversión'), uno('0', 'E10', 'Código único de la inversión'), uno('0', 'E14', 'La inversión NO es en el marco de un Decreto Supremo', 't', 'Marcar (X)'),
           uno('0', 'E15', 'La inversión SÍ es en el marco de un Decreto Supremo', 't', 'Marcar (X)'), uno('0', 'I15', 'Número del Decreto Supremo que enmarca la inversión'),
           uno('A', 'E19', 'Función'), uno('A', 'E21', 'División funcional'), uno('A', 'E23', 'Grupo funcional'), uno('A', 'E25', 'Sector responsable'),
           uno('A', 'G27', 'Servicios públicos con brecha identificada y priorizada'), uno('A', 'F29', 'Tipología de proyecto')]
    for ini, que in ((B.CAL, 'calidad'), (B.COB, 'cobertura')):
        for k in range(B.INDICADORES):
            out += fila(ini + k, 'A', f'Indicador de brecha de {que} {k + 1}', {'G': ('Nombre del indicador', 't'), 'I': ('Unidad de medida', 't'), 'J': ('Contribución de la inversión al cierre de la brecha (valor)', 'n')})
    out.append(uno('A', f'F{F(35)}', 'Espacio geográfico de la brecha (nacional, departamental, provincial, distrital)'))
    for sec, ini, sigla in (('B.1', 43, 'la OPMI'), ('B.2', 49, 'la Unidad Formuladora (UF)'), ('B.3', 55, 'la Unidad Ejecutora de Inversiones (UEI)')):
        out += [uno(sec, f'H{F(ini + k)}', f'{n} {sigla}') for k, n in enumerate(('Nivel de gobierno de', 'Entidad a la que pertenece', 'Nombre de la unidad orgánica de', 'Responsable (persona) de'))]
    out += [uno('B.4', f'H{F(61)}', 'Nombre de la Unidad Ejecutora Presupuestal (UEP)'), uno('C.1', f'F{F(67)}', 'Código de identificación de la Unidad Productora'), uno('C.1', f'F{F(71)}', 'Nombre de la Unidad Productora')]
    for k in range(B.LUGARES):
        out += fila(B.UBI + k, 'C.1', f'Unidad Productora: localización {k + 1}', LUGAR)
    return out


def estado():
    out = []
    for k, b in enumerate(B.D1):
        q = f'Inversión {k + 1}'
        out += [uno('D.1', f'F{b["que"]}', f'{q}: activo o tipo de inversión al que se refiere'), uno('D.1', f'D{b["si"]}', f'{q}: la infraestructura SÍ tiene inscripción registral', 't', 'Marcar (X)'),
                uno('D.1', f'H{b["si"]}', f'{q}: número de partida registral'), uno('D.1', f'L{b["si"]}', f'{q}: nombre de la oficina registral'),
                uno('D.1', f'D{b["no"]}', f'{q}: la infraestructura NO tiene inscripción registral', 't', 'Marcar (X)'),
                uno('D.1', f'H{b["no"]}', f'{q}: documento que sustenta el inicio del saneamiento físico legal'),
                uno('D.1', f'D{b["inv"]}', f'{q}: el activo SÍ está en el inventario de la entidad', 't', 'Marcar (X)'), uno('D.1', f'H{b["inv"]}', f'{q}: código del inventario'),
                uno('D.1', f'D{b["sin"]}', f'{q}: el activo NO está en el inventario de la entidad', 't', 'Marcar (X)')]
    return out + [uno('D.2', f'H{F(113)}', 'Unidad Ejecutora Presupuestal que financiará el mantenimiento'), uno('D.2', f'H{F(115)}', 'Organización privada que financiará el mantenimiento')]


def especifica():
    objetivos = ['aumentar el nivel de calidad del servicio para un cambio menor de la demanda', 'aumentar la cantidad producida (capacidad aguas arriba del sistema)', 'aumentar el número de usuarios atendidos',
                 'reducir los tiempos de producción', 'reducir los tiempos del usuario (colas y desplazamientos)', 'reducir los costos de producción']
    o, s, r, i, m = 'Optimización', 'Ampliación marginal del servicio', 'Reposición', 'Rehabilitación de infraestructura', 'Rehabilitación de equipo mayor'
    out = [uno('E.1', f'C{F(124)}', f'{o}: estado situacional de la oferta existente'), uno('E.1', f'C{F(129)}', f'{o}: restricciones a la provisión del servicio'), uno('E.1', f'C{F(132)}', f'{o}: problema operativo identificado')]
    out += [uno('E.1', f'K{F(138) + k}', f'{o}, objetivo {"abcdef"[k]}: {n}', 't', 'Marcar (X)') for k, n in enumerate(objetivos)]
    out += [uno('E.1', f'C{F(148)}', f'{o}: la intervención'), uno('E.1', f'H{F(150)}', f'{o}: unidad de medida de la capacidad de producción'), uno('E.1', f'H{F(152)}', f'{o}: capacidad de diseño de la UP', 'n'),
            uno('E.1', f'H{F(154)}', f'{o}: capacidad de producción actual', 'n'), uno('E.1', f'H{F(156)}', f'{o}: capacidad de producción final (con optimización)', 'n')]
    out += [uno('E.2.1', f'C{F(167)}', f'{s}: estado situacional de la oferta existente'), uno('E.2.1', f'H{F(173)}', f'{s}: usuarios atendidos actualmente (servicio con conexión domiciliaria)', 'n'),
            uno('E.2.1', f'H{F(174)}', f'{s}: potenciales usuarios que no están siendo atendidos (servicio con conexión domiciliaria)', 'n'),
            uno('E.2.1', f'H{F(175)}', f'{s}: consumo estimado por familia o conexión domiciliaria'), uno('E.2.1', f'H{F(178)}', f'{s}: población para la cual se diseñó la UP (servicio a la población de un área)', 'n'),
            uno('E.2.1', f'H{F(179)}', f'{s}: población actual en el área de atención', 'n'), uno('E.2.1', f'H{F(183)}', f'{s}: unidad de medida de la capacidad de producción'),
            uno('E.2.1', f'H{F(186)}', f'{s}: capacidad de diseño de la UP', 'n'), uno('E.2.1', f'H{F(188)}', f'{s}: capacidad de producción actual', 'n'), uno('E.2.1', f'H{F(190)}', f'{s}: capacidad de producción final (con IOARR)', 'n')]
    out += [uno('E.2.2', f'C{F(200)}', 'Ampliación marginal de la edificación u obra civil: sustento de la necesidad'), uno('E.2.2', f'C{F(207)}', 'Ampliación marginal de la edificación u obra civil: la intervención')]
    t = 'Adquisición anticipada de terrenos'
    out += [uno('E.2.3', f'K{F(218)}', f'{t}: documento de planificación de la ampliación de la oferta en el PMI'), uno('E.2.3', f'K{F(220)}', f'{t}: código de la idea o código único de la inversión principal'),
            uno('E.2.3', f'C{F(223)}', f'{t}: descripción de la inversión principal'), uno('E.2.3', f'E{F(228)}', f'{t}: área del terreno requerida (m2)', 'n')]
    for k in range(B.TERRENOS):
        out += fila(B.TER + k, 'E.2.3', f'{t}: ubicación estimada {k + 1}', LUGAR)
    out += [uno('E.2.3', f'C{F(236)}', f'{t}: sustento del tamaño y de las condiciones del terreno'), uno('E.2.3', f'C{F(244)}', f'{t}: normas técnicas que establecen las condiciones del terreno'),
            uno('E.2.4', f'F{B.PI_INT}', 'Liberación de interferencias: nombre del proyecto de inversión en formulación y evaluación')]
    for k in range(B.INTERFERENCIAS):
        out += fila(B.INT + k, 'E.2.4', f'Interferencia {k + 1}', {'C': ('Tipo de interferencia', 't'), 'D': ('Coordenadas UTM', 't')})
    out.append(uno('E.3', f'C{F(267)}', f'{r}: sustento de la necesidad'))
    for k in range(B.REPUESTOS):
        out += fila(B.REP + k, 'E.3', f'{r}: activo a adquirir {k + 1}', {'C': ('Activo', 't'), 'E': ('Descripción técnica', 't')})
    out += [uno('E.3', f'C{F(282)}', f'{r}: otras inversiones (infraestructura y capacitaciones)'), uno('E.3', f'G{F(290)}', f'{r}: antigüedad del activo a reponer (años)', 'n'), uno('E.3', f'G{F(292)}', f'{r}: estado actual del activo a reponer'),
            uno('E.3', f'G{F(294)}', f'{r}: costo anual de mantenimiento del activo a reponer (S/)', 'n'), uno('E.3', f'G{F(296)}', f'{r}: vida útil del activo nuevo (años)', 'n'),
            uno('E.3', f'G{F(298)}', f'{r}: costo anual de mantenimiento del activo nuevo (S/)', 'n')]
    out += [uno('E.4.1', f'C{F(306)}', f'{i}: sustento de la necesidad'), uno('E.4.1', f'C{F(313)}', f'{i}: la intervención'), uno('E.4.1', f'G{F(321)}', f'{i}: unidad de medida de la dimensión física de la UP'),
            uno('E.4.1', f'G{F(323)}', f'{i}: valor de la dimensión física de la UP', 'n'), uno('E.4.1', f'G{F(325)}', f'{i}: valor de la dimensión física de la rehabilitación', 'n')]
    out += [uno('E.4.2', f'H{F(330)}', f'{m}: valor de mercado actual del equipo (S/)', 'n'), uno('E.4.2', f'C{F(334)}', f'{m}: sustento de la necesidad (reporte del área técnica)'), uno('E.4.2', f'C{F(346)}', f'{m}: la intervención')]
    x = 'Rehabilitación'
    out += [uno('E.4.3', f'H{F(355)}', f'{x}: antigüedad de la infraestructura o equipo mayor (años)', 'n'), uno('E.4.3', f'H{F(357)}', f'{x}: estado actual de la infraestructura o equipo mayor'),
            uno('E.4.3', f'H{F(359)}', f'{x}: costo anual de mantenimiento antes de rehabilitar (S/)', 'n'), uno('E.4.3', f'H{F(361)}', f'{x}: vida útil después de rehabilitar (años)', 'n'),
            uno('E.4.3', f'H{F(363)}', f'{x}: costo anual de mantenimiento después de rehabilitar (S/)', 'n')]
    out.append(uno('E.5', f'C{F(368)}', 'Inversión masiva: sustento de la necesidad'))
    for k in range(B.ACTIVOS_MASIVA):
        out += fila(B.MAS + k, 'E.5', f'Inversión masiva: activo a intervenir {k + 1}', {'C': ('Activo', 't'), 'E': ('Descripción técnica', 't')})
    out += [uno('E.5', f'E{F(381)}', 'Inversión masiva: nombre genérico de las UP'), uno('E.5', f'E{F(383)}', 'Inversión masiva: ámbito geográfico')]
    for k in range(B.UPS):
        out += fila(B.UP + k, 'E.5', f'Inversión masiva: UP {k + 1}', {'C': ('Código de la UP', 't'), 'D': ('Nombre de la UP', 't'), 'F': ('Coordenadas de la UP', 't'),
                                                                     'I': ('Localización (centro poblado, distrito, provincia, departamento)', 't'), 'K': ('Activo', 't')})
    return out


def costos():
    mes = lambda cs: {c: (f'Mes {j + 1}', 'n') for j, c in enumerate(cs)}
    anio = {c: (f'Año {j + 1}', 'n') for j, c in enumerate(B.ANIO)}
    out = []
    for k, r in enumerate(B.FF1):
        out += fila(r, 'F.1', f'Activo {k + 1}', {**ACTIVO, 'J': ('Ejecución física: fecha de inicio', 'f'), 'K': ('Ejecución física: fecha de término', 'f')})
    out += [uno('F.1', f'I{B.ET + k}', n, 'n', 'Costo (S/)') for k, n in enumerate(APARTE)] + [uno('F.1', f'I{B.CONTROL}', 'Control concurrente (hasta 2 % del costo total)', 'n', 'Costo (S/)')]
    out += [uno('F.2', f'E{F(424)}', 'Fecha prevista de inicio de ejecución (mes y año)'), uno('F.2', f'E{F(428)}', 'Número de meses del cronograma de inversión', 'n')]
    for k, r in enumerate(B.FF2):
        out += fila(r, 'F.2', f'Activo {k + 1}: inversión (S/)', mes(B.MES))
    for k, n in enumerate(APARTE):
        out += fila(B.F2O + k, 'F.2', f'{n}: inversión (S/)', mes(B.MES))
    for k, r in enumerate(B.FF3):
        out += fila(r, 'F.3', f'Activo {k + 1}: meta física', mes(B.MES3))
    out += [uno('F.4', f'G{F(455)}', 'Fecha prevista de inicio de operación y mantenimiento (mes y año)'), uno('F.4', f'G{F(459)}', 'Número de años del costo de mantenimiento', 'n')]
    for k, r in enumerate(B.FF4):
        out += fila(r, 'F.4', f'Activo {k + 1}: costo de mantenimiento (S/)', anio)
    out += marcas('F.5', 'Modalidad de ejecución', B.MOD, MODOS) + marcas('F.6', 'Fuente de financiamiento', B.FTE, FUENTES)
    s = 'Registro simplificado'
    for k, r in enumerate(B.FG2):
        out += fila(r, 'G.2', f'{s}: activo {k + 1}', {**ACTIVO, **mes(B.MESG)})
    out += [uno('G.2', f'I{B.ETG + k}', f'{s}: {n[0].lower()}{n[1:]}', 'n', 'Costo (S/)') for k, n in enumerate(APARTE)] + [uno('G.2', f'I{B.CONTROLG}', f'{s}: control concurrente', 'n', 'Costo (S/)')]
    out.append(uno('G.3', f'G{F(512)}', f'{s}: número de años del costo de mantenimiento', 'n'))
    for k, r in enumerate(B.FG3):
        out += fila(r, 'G.3', f'{s}: activo {k + 1}, costo de mantenimiento (S/)', anio)
    return out + marcas('G.4', f'{s}: modalidad de ejecución', B.MODG, MODOS) + marcas('G.5', f'{s}: fuente de financiamiento', B.FTEG, FUENTES)


# Primera fila de cada numeral en el formato oficial.
INICIO = {'0': 2, 'A': 17, 'B': 40, 'B.1': 42, 'B.2': 48, 'B.3': 54, 'B.4': 60, 'C': 63, 'C.1': 65, 'C.2': 84, 'D': 93, 'D.1': 95, 'D.2': 111, 'E': 117, 'E.1': 121, 'E.2': 161, 'E.2.1': 163, 'E.2.2': 196,
          'E.2.3': 216, 'E.2.4': 249, 'E.3': 264, 'E.4': 301, 'E.4.1': 303, 'E.4.2': 328, 'E.4.3': 353, 'E.5': 365, 'F': 400, 'F.1': 403, 'F.2': 422, 'F.3': 445, 'F.4': 453, 'F.5': 468, 'F.6': 476,
          'G': 485, 'G.1': 488, 'G.2': 490, 'G.3': 508, 'G.4': 521, 'G.5': 529}
FIN = F(538)


def secciones():
    """Un archivo por numeral, y la lista de secciones con sus filas en la base."""
    texto = (SALIDA / 'indicaciones.md').read_text(encoding='utf-8')
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    trozos = re.findall(r'^# (0|[A-G](?:\.\d)*) (.+)\n([\s\S]*?)(?=^# |\Z)', texto, re.M)
    ids = [t[0] for t in trozos]
    assert ids == list(INICIO), set(ids) ^ set(INICIO)
    out = []
    for i, (nid, titulo, cuerpo) in enumerate(trozos):
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{cuerpo.strip()}\n', encoding='utf-8', newline='\n')
        sig = next((x for x in ids[i + 1:] if not x.startswith(nid + '.')), None)  # un numeral contiene a sus subnumerales
        out.append({'id': nid, 'titulo': titulo, 'padre': C.padre_de(nid, set(ids)), 'archivo': archivo, 'caracteres': len(cuerpo.strip()),
                    'filaIni': F(INICIO[nid]), 'filaFin': F(INICIO[sig]) - 1 if sig else FIN})
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = C.Base(XLSX)
    ws = base.wb[B.HOJA]
    secs = secciones()
    filas_de = {s['id']: (s['filaIni'], s['filaFin']) for s in secs}
    campos = [C.campo(base, ws, *d) for d in (*generales(), *estado(), *especifica(), *costos())]
    assert len({c['id'] for c in campos}) == len(campos), 'campos repetidos'
    for c in campos:
        a, b = filas_de[c['seccion']]
        assert a <= c['fila'] <= b, ('campo fuera de su numeral', c['id'], c['seccion'], a, b)
    # las celdas desbloqueadas y los campos son las mismas, en los dos sentidos (los adjuntos y el convenio no son campos)
    tapadas = {f'{get_column_letter(k)}{r}' for m in ws.merged_cells.ranges for r in range(m.min_row, m.max_row + 1) for k in range(m.min_col, m.max_col + 1) if (r, k) != (m.min_row, m.min_col)}
    libres = {x.coordinate for x in list(ws._cells.values()) if x.protection.locked is False} - tapadas
    assert libres == {c['celda'] for c in campos} | set(B.EDITABLES), ('celdas de ingreso sin campo', sorted(libres ^ ({c['celda'] for c in campos} | set(B.EDITABLES)))[:20])

    def escribir(nombre, datos):
        (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    escribir('campos.json', campos)
    escribir('secciones.json', secs)
    escribir('anexos.json', {'catalogos': {}, 'hojas': []})
    print(f'campos.json: {len(campos)} campos; secciones {len(secs)}')


if __name__ == '__main__':
    main()
