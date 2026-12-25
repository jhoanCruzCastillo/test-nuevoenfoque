"""Genera la plantilla FTE Salud mental (Centros de Salud Mental Comunitaria, MINSA) a partir de su ficha en blanco
(base.xlsx, ver preparar_base.py) y del instructivo oficial:

  campos.json     campos de la hoja principal «FTE Sección B-F» (secciones B a F)
  secciones.json  numerales de la hoja principal con sus filas
  anexos.json     las demás hojas visibles como bloques: A, ALT2, G, H, J, K
  instructivo/    texto del instructivo por numeral y por hoja

Un campo es cada celda de INGRESOS (preparar_base.py). Los rótulos se declaran aquí, casi todos leídos del propio formato
(`t(...)`), porque los que se deducen de la tabla no se entienden solos («Área de Influencia», «NTS 113…»).

Uso:  python -X utf8 generar.py   (requiere openpyxl)
"""
import importlib.util
import json
import re
import sys
import warnings
from pathlib import Path

warnings.filterwarnings('ignore')
AQUI = Path(__file__).resolve().parent


def modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S = modulo('generar_salud', AQUI.parent / 'fte-salud' / 'generar.py')
C = modulo('generar_ciai', AQUI.parent / 'fte-ciai' / 'generar.py')
B = modulo('preparar_csmc', AQUI / 'preparar_base.py')
XLSX = AQUI / 'base.xlsx'
INSTRUCTIVO = AQUI.parents[1] / 'texto' / '2_INSTRUCTIVO_FTE_CSMC.txt'
P, ALT, G, SH, SJ, SK = B.P, B.ALT, B.G, B.SH, B.SJ, B.SK
RENIPRESS = 'código RENIPRESS (8 dígitos, con sus ceros)'
UBIGEO = 'ubigeo del distrito'
FACTORES = ('Infraestructura', 'Equipamiento', 'Recursos humanos')
base = C.Base(XLSX)


def t(hoja, ref, n=130):
    v = base.wb[hoja][ref].value
    assert isinstance(v, str), (hoja, ref, v)
    return re.sub(r'\s+', ' ', v).strip(' .:*').replace(' ,', ',')[:n]


def fila(sec, f, etiqueta, cols):
    """Una fila del formato: cols = {'K': ('columna', tipo)}."""
    return [(f'{c}{f}', sec, etiqueta, nombre, tipo) for c, (nombre, tipo) in cols.items()]


def rango(*tramos):
    return [f for a in tramos for f in (range(a[0], a[1] + 1) if isinstance(a, tuple) else (a,))]


def anios(cols, tipo='n', antes=''):
    return {c: (f'{antes}año {k}', tipo) for k, c in enumerate(cols.split(), 1)}


def periodos(cols, que):
    return {c: (f'{que}: periodo {k}', 'n') for k, c in enumerate(cols.split(), 1)}


ATENCIONES = dict(zip('K L M N O'.split(), [(f'atenciones en el año {k}{x}', 'n') for k, x in
                                             ((-5, ' (el más antiguo)'), (-4, ''), (-3, ''), (-2, ''), (-1, ' (el último año)'))]))


# ------------------------------------------------------------------ hoja principal
def principal():
    out = [('I5', 'B', 'Naturaleza de la intervención (empieza el nombre del proyecto)', '', 't'),
           ('Q21', 'C2', 'Espacio geográfico de la unidad productora', '', 't')]
    for sec, col, f, que in (('D1', 'K', 30, 'OPMI'), ('D3', 'AA', 30, 'UEI'), ('D2', 'K', 37, 'UF')):
        nombres = {'OPMI': 'Oficina de Programación Multianual de Inversiones (OPMI)', 'UEI': 'Unidad Ejecutora de Inversiones (UEI)',
                   'UF': 'Unidad Formuladora (UF)'}[que]
        qs = ['sector', 'pliego', f'nombre de la {que}', f'responsable de la {que}'] + (['responsable de la formulación del proyecto'] if que == 'UF' else [])
        out += [(f'{col}{f + k}', sec, nombres, q, 't') for k, q in enumerate(qs)]
    for f in range(50, 56):
        k = 'Centro de Salud Mental Comunitaria (área de estudio)' if f == 50 else f'Establecimiento que refiere n.° {f - 50} (en el orden del documento)'
        out += fila('E1.1.1', f, k, {'Q': ('localidad', 't'), 'U': ('coordenada geográfica: latitud (norte/sur)', 'n'), 'X': ('coordenada geográfica: longitud (este/oeste)', 'n')})
    out += [('AA51', 'E1.1.1', 'Región natural del proyecto', '', 't'), ('AD51', 'E1.1.1', 'Zona del proyecto (rural o urbana)', '', 't'),
            ('AE62', 'E1.1.2', 'Tasa de crecimiento poblacional anual', '', 'p'),
            ('C71', 'E1.1.3.1', 'Centro de Salud Mental Comunitaria del proyecto', RENIPRESS, 't'),
            ('W71', 'E1.1.3.1', 'Centro de Salud Mental Comunitaria del proyecto', 'localidad', 't')]
    for f in rango((75, 79), 89, 90):
        out += fila('E1.1.3.2', f, 'Producción del CSMC: ' + t(P, f'C{f}').replace('muestas', 'muestras'), ATENCIONES)
    for f in range(95, 116):
        k = (f - 95) % 3
        norma = t(P, f'M{f}')
        out += fila('E1.1.3.3', f, f'{t(P, f"C{f - k}")}: {FACTORES[k].lower()} (norma: {norma})', {
            'N': ('cantidad existente (N°)', 'n'), 'O': ('cuántos en buen estado (B)', 'n'), 'P': ('cuántos en estado regular (R)', 'n'),
            'Q': ('cuántos en mal estado (M)', 'n'), 'R': ('estado situacional (descripción)', 't')})
    out.append(('D119', 'E1.1.3.4', 'Factor productivo que se está optimizando', '', 't'))
    for f in range(122, 143):
        out += fila('E1.1.3.4', f, t(P, f'C{f}'), {
            'M': ('oferta sin proyecto (atenciones al año)', 'n'), 'N': ('H1: cantidad de personal que brinda el servicio', 'n'),
            'R': ('H5: atenciones por hora del personal', 'n'), 'T': ('I1: cantidad de ambientes en regular y buen estado', 'n'),
            'W': ('I4: atenciones por hora en el ambiente', 'n'), 'Z': ('E1: cantidad de ambientes equipados según la NTS', 'n'),
            'AC': ('E4: atenciones por hora con el equipo', 'n')})
    for f in range(161, 166):
        out += fila('E1.1.4.2', f, '', {'C': ('agente involucrado', 't'), 'F': ('posición (cooperante, beneficiario, oponente o perjudicado)', 't'),
                                       'I': ('problemas percibidos', 't'), 'L': ('intereses o expectativas', 't'), 'O': ('contribución', 't')})
    out += [('D173', 'E1.2.1', 'Problema central', '', 't'), ('J182', 'E1.3.1', 'Objetivo central del proyecto', '', 't'),
            ('C186', 'E1.3.1', 'Indicador del objetivo central', 'nombre del indicador', 't'),
            ('K186', 'E1.3.1', 'Indicador del objetivo central', 'línea base (el número, o el año base)', 't'),
            ('M186', 'E1.3.1', 'Indicador del objetivo central', 'valor al final del proyecto (el número, o el año final)', 't'),
            ('O186', 'E1.3.1', 'Indicador del objetivo central', 'fuente de verificación', 't')]
    for f in range(192, 205):
        k, q = ('A', f - 191) if f < 197 else ('B', f - 196)
        medio = 'infraestructura' if k == 'A' else 'equipamiento'
        for n, a, cl in ((1, 'J', 'Q'), (2, 'U', 'AA')):
            out += [(f'{a}{f}', 'E1.3.2', f'Alternativa {n}, acción {k}{q} ({medio})', 'acción', 't'),
                    (f'{cl}{f}', 'E1.3.2', f'Alternativa {n}, acción {k}{q} ({medio})', 'clasificación de la acción', 't')]
    out += [('K210', 'E1.3.3', 'Alternativa de solución 1', 'descripción', 't'), ('T210', 'E1.3.3', 'Alternativa de solución 2', 'descripción', 't')]
    nombres = {222: 'Expediente técnico: otro', 227: 'Ejecución: otros', 228: 'Fase de funcionamiento'}
    for f in rango((219, 222), (224, 227), 228):
        cols = {'N': ('alternativa 1: N° de meses', 'n'), 'S': ('alternativa 2: N° de meses', 'n')} if f < 228 else \
            {'N': ('alternativa 1: años (ej. «10 años»)', 't'), 'S': ('alternativa 2: años (ej. «10 años»)', 't')}
        out += fila('E2.1', f, nombres.get(f) or t(P, f'D{f}'), cols)
    for f in rango(346, 348, 352, 354, 358, 377, 378, 380, 381, 382, 384, 385, 390, 394, 395, 397, 404, 408):
        nombre = t(P, f'O{f}').capitalize()
        nombre = {380: 'Sala de acogida y de valoración inicial', 404: 'Zona roja (residuos y limpieza)'}.get(f, nombre)
        nombre += {348: ' (y pacientes con adicciones)', 354: ' (y adicciones)', 378: ' (y adicciones)', 385: ' (y rehabilitación laboral)'}.get(f, '')
        out.append((f'V{f}', 'E2.4.1', f'Programa Médico Funcional con proyecto: {nombre}', 'cantidad de ambientes', 'n'))
    out += tecnico(P, 1, 'E2.4.1', 'E2.4.2', 'E2.4.3', {'terreno': 'I418', 'descripcion': 'D421', 'sistema': 'I430', 'tecnologia': 'D432'}, 440, 451, 461)
    out += costos(P, 1, '', 489, 'Y Z AB AD', 523, 530, 545, B.PER1)
    for k, n in enumerate(('Remuneraciones', 'Servicios (luz, agua, etc.)', 'Insumos', 'Otros')):
        out.append((f'I{572 + k}', 'E2.4.4.5', f'Operación sin proyecto: {n}', 'costo del año 1 a precios de mercado (los demás años lo repiten)', 'n'))
    for f, n in ((580, 'infraestructura'), (581, 'equipamiento')):
        out += fila('E2.4.4.5', f, f'Mantenimiento sin proyecto: {n}', anios(' '.join(B.AN1), antes='costo a precios de mercado, '))
    out += [(f'D{f}', 'E3.1', f'Beneficio social n.° {f - 620}', '', 't') for f in range(621, 627)]
    out += [('P631', 'E3.1.1', 'Unidad ejecutora presupuestal responsable de la operación y mantenimiento', '', 't'),
            ('T633', 'E3.1.2', 'Documento de compromiso de operación y mantenimiento (nombre, número y fecha)', '', 't'),
            ('S635', 'E3.1.3', 'Índice de cobertura de los costos de operación y mantenimiento incrementales', '', 'p')]
    out += mitigacion('E3.2b', 639, 'C I U X AA')
    out += [(f'J{f}', 'E3.4', 'Modalidad de ejecución: ' + n, '', 't') for f, n in ((659, 'infraestructura'), (660, 'plan de contingencia'), (661, 'equipamiento'))]
    out += [('J663', 'E3.4.1', 'Fuente de financiamiento', '', 't'), ('H671', 'F1', 'Resultado: VIABLE', 'marcar X', 't'),
            ('H673', 'F1', 'Resultado: NO VIABLE', 'marcar X', 't'), ('C676', 'F2', 'Principales argumentos que sustentan el resultado de la evaluación', '', 't')]
    for f in rango((687, 692), (694, 704)):
        out.append((f'W{f}', 'F3.1' if f < 693 else 'F3.2', 'Documento que se adjunta: ' + re.sub(r'^Anexo ?N° ?', 'Anexo N° ', t(P, f'C{f}', 200)), 'marcar X si se adjunta', 't'))
    out.append(('O707', 'F3.2', 'Fecha de culminación de la formulación del proyecto', '', 'f'))
    return out


def tecnico(h, n, s_loc, s_riesgo, s_metas, c, amb, riesgo, metas):
    """Localización, tecnología, impacto ambiental, riesgos y metas físicas: igual en las dos alternativas."""
    a = f'Alternativa {n}: '
    s = {'b': s_loc, 'c': s_loc, 'd': s_loc} if n == 1 else {'b': 'Alt2 b', 'c': 'Alt2 c', 'd': 'Alt2 d'}
    out = [(c['terreno'], s['b'], a + 'terreno (terreno actual o terreno nuevo)', '', 't'),
           (c['descripcion'], s['b'], a + 'descripción y características del terreno', '', 't'),
           (c['sistema'], s['c'], a + 'sistema constructivo', '', 't'), (c['tecnologia'], s['c'], a + 'descripción de la tecnología (sistema constructivo, instalaciones y equipamiento)', '', 't')]
    for f in range(amb, amb + 8):
        fase = 'ejecución' if f < amb + 6 else 'operación y mantenimiento'
        out += fila(s['d'], f, f'{a}impacto ambiental en la fase de {fase}: {t(h, f"J{f}")}', {
            'N': ('marcar X si ocurre', 't'), 'O': ('tipo de impacto', 't'), 'P': ('¿tiene medidas de mitigación?', 't'), 'Q': ('precisiones', 't')})
    for f in range(riesgo, riesgo + 6):
        out += fila(s_riesgo, f, f'{a}riesgo n.° {f - riesgo + 1}', {
            'C': ('tipo de riesgo', 't'), 'G': ('descripción del riesgo', 't'), 'M': ('posibilidad de ocurrencia (baja, media, alta)', 't'),
            'P': ('impacto (bajo, medio, alto)', 't'), 'S': ('medidas de mitigación', 't')})
    d = metas - 461
    for f in range(461, 469):
        nombre = t(h, f'H{f + d}')
        u = 'consultorios' if f == 461 else 'ambientes'
        out += fila(s_metas, f + d, a + nombre, {'T': (f'cantidad de {u}', 'n'), 'X': ('área en m2', 'n')})
    out += [(f'X{f + d}', s_metas, a + t(h, f'H{f + d}'), 'área en m2', 'n') for f in (470, 471)]
    for f in rango((472, 479), 481, 482):
        u = {475: 'muebles', 476: 'muebles', 481: 'documentos', 482: 'informes'}.get(f, 'equipos')
        out.append((f'T{f + d}', s_metas, a + t(h, f'H{f + d}').replace('Adqisición', 'Adquisición'), f'cantidad de {u}', 'n'))
    return out


def costos(h, n, pref, ini, fechas, crono, fisico, fin, per):
    a = f'Alternativa {n}: '
    d = ini - 489
    s = pref + 'E2.4.4.2'
    out, (e1, e2, o1, o2) = [], fechas.split()
    de = {489: 'infraestructura (todas las construcciones)', 500: 'equipamiento y mobiliario (todo)'}
    # En la alternativa 1 las obras complementarias comparten las fechas de la infraestructura; en la 2, igual.
    for f in rango((489, 496), 498, 499, (500, 507), 509, 510, (512, 516)):
        nombre = t(h, f'J{f + d}')
        out += fila(s, f + d, a + nombre, {'U': ('costo a precio de mercado', 'n'), 'W': ('costo a precio social', 'n')})
        if f in (489, 499, 500, 509, 510):
            q = a + (de.get(f) or nombre)
            out += fila(s, f + d, q, {e1: ('expediente técnico o documento equivalente: fecha de inicio', 'f'), e2: ('expediente técnico o documento equivalente: fecha de término', 'f')})
        if f in (489, 499, 500, 509, 510) or f >= 512:
            q = a + (de.get(f) or nombre)
            out += fila(s, f + d, q, {o1: ('ejecución: fecha de inicio', 'f'), o2: ('ejecución: fecha de término', 'f')})
    s = pref + 'E2.4.4.3'
    out += [(f'I{crono}', s, a + 'fecha prevista de inicio de ejecución', '', 'f'), (f'I{crono + 1}', s, a + 'tipo de periodo (meses o trimestres)', '', 't'),
            (f'I{crono + 2}', s, a + 'número de periodos', '', 'n')]
    for f in range(11):
        nombre = t(h, f'C{fisico + f}')
        out += fila(s, fisico + f, f'{a}cronograma físico, {nombre} ({t(h, f"J{fisico + f}")})', periodos(B.FISICO, 'avance físico'))
    for f in range(11):
        out += fila(s, fin + f, f'{a}cronograma financiero, {t(h, f"C{fin + f}")}', periodos(per, 'costo a precios de mercado'))
    return out


def mitigacion(sec, ini, cols, a=''):
    n = ('tipo de riesgo', 'descripción del riesgo', 'impacto (bajo, medio, alto)', 'medida para mitigar el riesgo', 'costo de la medida (S/)')
    return [x for f in range(ini, ini + 5) for x in fila(sec, f, f'{a}Riesgo para la sostenibilidad n.° {f - ini + 1}', dict(zip(cols.split(), zip(n, 'ttttn'))))]


# ------------------------------------------------------------------ las demás hojas
def seccion_a():
    return [('C6', 'A1', 'Alcance de la idea de intervención', '', 't'), ('C10', 'A2', 'Situación de la idea de proyecto con otras inversiones (duplicidad)', '', 't'),
            ('C14', 'A3', 'Tenencia legal del terreno donde se ejecutaría el proyecto', '', 't'),
            ('C18', 'A4', 'Cumplimiento de criterios de localización', '', 't'), ('I18', 'A4', 'Zonificación compatible', '', 't')]


def alternativa2():
    out = tecnico(ALT, 2, None, 'Alt2 E2.4.2', 'Alt2 E2.4.3', {'terreno': 'D5', 'descripcion': 'D8', 'sistema': 'M17', 'tecnologia': 'D19'}, 27, 38, 48)
    out += costos(ALT, 2, 'Alt2 ', 76, 'Y AA AC AE', 110, 117, 132, B.PER2)
    a = 'Alternativa 2: '
    out += [('P206', 'Alt2 E3.1.1', a + 'unidad ejecutora presupuestal responsable de la operación y mantenimiento', '', 't'),
            ('T208', 'Alt2 E3.1.2', a + 'documento de compromiso de operación y mantenimiento (nombre, número y fecha)', '', 't'),
            ('S210', 'Alt2 E3.1.3', a + 'índice de cobertura de los costos de operación y mantenimiento incrementales', '', 'p')]
    return out + mitigacion('Alt2 E3.2', 214, 'C I U X AB', a)


EDAD = [*[f'{k} año{"s" if k != 1 else ""}' for k in range(20)], *[f'{a}-{a + 4} años' for a in range(20, 80, 5)], '80 y más años']
ESPECIAL = {'AP': 'menores de 28 días', 'AQ': '0 a 5 meses', 'AR': '6 a 11 meses', 'AS': 'nacimientos', 'AT': 'población femenina total',
            'AV': 'población femenina de 10 a 14 años', 'AW': 'población femenina de 15 a 19 años', 'AX': 'población femenina de 20 a 49 años', 'AY': 'gestantes esperadas'}
UPSS = ['consulta de medicina general', 'consulta de psiquiatría', 'psicología', 'laboratorio', 'hospitalización psiquiátrica', 'emergencia']
RUBRICAS = {**dict(zip('J K L M N O'.split(), UPSS)), **dict(zip('S T U V W X'.split(), UPSS)),
            'AB': 'consulta de psiquiatría', 'AD': 'psicología', 'AE': 'laboratorio', 'AF': 'hospitalización psiquiátrica', 'AG': 'emergencia', 'AH': 'otros'}


def seccion_g():
    out = [('D7', 'G1.1', 'Red Integrada de Salud (RIS)', 'situación (conformada, estructurada o simulada)', 't'), ('E7', 'G1.1', 'Red Integrada de Salud (RIS)', 'nombre', 't'),
           ('D8', 'G1.1', 'Documento de conformación de la RIS', 'situación', 't'), ('E8', 'G1.1', 'Documento de conformación de la RIS', 'nombre, número y fecha', 't'),
           ('D9', 'G1.1', 'Zona sanitaria', 'nombre (establecimiento de la zona sanitaria)', 't'), ('F9', 'G1.1', 'Zona sanitaria', UBIGEO, 'u'),
           ('D10', 'G1.1', 'Sectores sanitarios del ámbito del CSMC', 'nombre o números', 't')]
    out += [(f'F{f}', 'G1.1', f'Sector sanitario: distrito n.° {f - 9}', UBIGEO, 'u') for f in range(10, 16)]
    out.append(('C19', 'G1.2', 'Centro de Salud Mental Comunitaria del proyecto', RENIPRESS, 't'))
    for f in range(24, 29):
        out += fila('G1.3', f, f'Establecimiento que refiere al CSMC n.° {f - 23}', {
            'C': (RENIPRESS, 't'), **{B.col_letras(9 + k): (f'población asignada de {e}', 'n') for k, e in enumerate(EDAD)}, **{c: (f'población asignada: {e}', 'n') for c, e in ESPECIAL.items()}})
    for sec, dest, fs, via, otras in (('G2.1', 41, range(43, 48), 48, 'P'), ('G2.2', 54, range(56, 61), 61, 'AC')):
        que = 'actual' if sec == 'G2.1' else 'proyectada'
        for k, c in enumerate('J S AB'.split(), 1):
            out.append((f'{c}{dest}', sec, f'Referencia {que}: establecimiento de DESTINO {k}', RENIPRESS, 't'))
        for f in fs:
            o = f'Referencia {que}: establecimiento de ORIGEN n.° {f - fs[0] + 1}'
            out.append((f'C{f}', sec, o, RENIPRESS, 't'))
            for k, (h, d, marcas) in enumerate((('H', 'I', 'J K L M N O P'), ('Q', 'R', 'S T U V W X'), ('Z', 'AA', 'AB AC AD AE AF AG AH')), 1):
                out += [(f'{h}{f}', sec, o, f'tiempo al destino {k}, con su unidad', 't'), (f'{d}{f}', sec, o, f'distancia al destino {k}, con su unidad', 't')]
                for m in marcas.split():
                    if m in ('P', 'AC') and m != otras:
                        continue
                    out.append((f'{m}{f}', sec, o, f'X si refiere al destino {k}: {RUBRICAS.get(m, "consulta por otras especialidades")}', 't'))
        for k, (x, y) in enumerate((('J', 'N'), ('S', 'W'), ('AC', 'AH')), 1):
            o = f'Referencia {que}: traslado al destino {k}'
            out += [(f'{x}{via}', sec, o, 'vía de acceso', 't'), (f'{y}{via}', sec, o, 'otra vía de acceso (solo si la vía es «otros»)', 't'),
                    (f'{x}{via + 1}', sec, o, 'medio de comunicación', 't'), (f'{y}{via + 1}', sec, o, 'modalidad de traslado', 't')]
    for f in range(90, 98):
        out += fila('G2.1.2', f, f'Principal causa de referencia n.° {f - 89}', {'C': ('causa', 't'), 'E': ('cantidad de referencias', 'n')})
    est = {'E': 'establecimiento de DESTINO 1 de G2.1', **{c: f'establecimiento de ORIGEN n.° {k} de G2.2' for k, c in enumerate('FGHIJ', 1)}}
    for f in rango(*B.CARTERA):
        out += fila('G2.3', f, 'Servicio de la cartera: ' + t(G, f'B{f}').capitalize() + (' (fila repetida del formato: usa la primera «Pediatría»)' if f == 111 else ''), {c: (f'X si lo brinda: {n}', 't') for c, n in est.items()})
    for f in (150, 151):
        out += fila('G2.4', f, f'Otro centro de salud mental comunitario cercano n.° {f - 149}', {'E': (RENIPRESS, 't'), 'J': ('tiempo de viaje', 't')})
    for f in range(155, 165):
        out += fila('G2.5', f, f'Principal causa de morbilidad n.° {f - 154}', {'C': ('causa (con su código CIE-10)', 't'), 'F': ('cantidad de casos', 'n')})
    out.append(('F165', 'G2.5', 'Otras causas de morbilidad', 'cantidad de casos', 'n'))
    for f in (172, 173):
        out += fila('G3.1', f, t(G, f'B{f}').capitalize(), {c: (n, x) for c, (n, x) in zip('F G H I J'.split(), ATENCIONES.values())})
    return out


def seccion_h():
    out = []
    grupo = ''
    for f in range(8, 29):
        v = base.wb[SH][f'A{f}'].value
        grupo = t(SH, f'A{f}').capitalize() if v else grupo
        esp = ' (medicina familiar)' if f in (11, 12, 13) else ' (psicología)' if f == 17 else ''
        out += fila('H1', f, f'{grupo}: {t(SH, f"B{f}").capitalize()}{esp}', {
            'C': ('exclusivo, funcional o NA', 't'), 'D': ('funcional con (nombre del otro ambiente)', 't'), 'E': ('cantidad de ambientes', 'n'), 'F': ('capacidad actual en m2', 'n')})
    for b, (a, z) in enumerate(B.TABLAS_H):
        for titulo, desc, cols in ((f'A{a - 4}', 'B', 'G H I'), (f'N{a - 4}', 'O', 'T U V')):
            serv = t(SH, titulo)
            for f in range(a, z + 1):
                crit = t(SH, f'{desc}{f}', 60).split(':')[0]
                out += [(f'{c}{f}', 'H2', f'{serv} · {crit}', f'grado de seguridad: {g}', 'n', serv, titulo)
                        for c, g in zip(cols.split(), ('BAJO (escribir 0)', 'MEDIO (escribir 0.5)', 'ALTO (escribir 1)'))]
    return out


def seccion_j():
    out = [(f'C{f}', 'J2', 'Personal disponible hoy (sin proyecto): ' + n, 'cantidad (año 1; los demás años lo repiten)', 'n')
           for f, n in personal(28)]
    cols = anios('C D E F G H I J K L M N O', antes='cantidad de personal en el ')
    for f, n in personal(70):
        out += fila('J4', f, 'Personal con proyecto (cierre de brecha): ' + n, cols)
    return out + [(f'C{f}', 'J5', 'Costo de personal: ' + n, 'costo unitario mensual (S/)', 'n') for f, n in personal(91, False)]


PERSONAL = ['Médico especialista en psiquiatría', 'Médico especialista en medicina familiar y comunitaria', 'Enfermera(o)', 'Psicólogo(a)', 'Químico farmacéutico',
            'Tecnólogo(a) médico en terapia de lenguaje', 'Tecnólogo(a) médico en terapia ocupacional', 'Tecnólogo(a) médico en laboratorio clínico y anatomía patológica',
            'Técnico(a) en enfermería', 'Técnico(a) en farmacia', 'Técnico(a) en laboratorio', 'Trabajador(a) social', 'Administrativos']


def personal(ini, con_totales=True):
    """Filas de los cuadros J2, J4 y J5: después de los dos médicos va el total de médicos y, antes de los administrativos, dos totales."""
    f = [ini, ini + 1, *range(ini + 3, ini + 13), ini + 15] if con_totales else list(range(ini, ini + 13))
    return list(zip(f, PERSONAL))


def seccion_k():
    out = [('D5', 'K1', 'Terreno donde se realizará la intervención', '', 't'), ('B8', 'K1', 'Descripción y características del terreno elegido y argumentos de su selección', '', 't'),
           ('E13', 'K2', 'Terreno con libre disponibilidad', 'marcar X si corresponde', 't'), ('E14', 'K2', 'Partida registral', 'número', 't'),
           ('F14', 'K2', 'Partida registral', 'precisiones (oficina registral, titular)', 't'), ('E15', 'K2', 'Documento de arreglo institucional', 'nombre, número y fecha', 't'),
           ('B17', 'K2', 'Pasos a seguir, cronograma y responsable del saneamiento físico legal', '', 't'),
           ('E23', 'K3', 'Terreno', 'área en m2', 'n'), ('J23', 'K3', 'Terreno', 'perímetro en metros', 'n')]
    out += [(f'J{f}', 'K3', 'Terreno', f'lindero por el {n}: metros y colindante', 't') for f, n in zip(range(24, 28), ('norte', 'sur', 'este', 'oeste'))]
    out += [(f'{c}30', 'K4', 'Servicio público disponible: ' + n, 'sí o no', 't') for c, n in zip('C F I L'.split(), ('agua', 'comunicaciones', 'energía eléctrica', 'desagüe'))]
    out.append(('B33', 'K4', 'Propuesta para contar con los servicios públicos que faltan', '', 't'))
    for sec, fs in (('K5', (40, 41, 42)), ('K7', (*range(77, 87), 88, 89))):
        for f in fs:
            out += fila(sec, f, ('Suelo: ' if f > 87 else '') + t(SK, f'B{f}', 160), {'H': ('marcar X si la respuesta es SÍ', 't'), 'I': ('marcar X si la respuesta es NO', 't'), 'J': ('precisiones', 't')})
    med = {'H': ('¿se puede mitigar el riesgo? (sí o no)', 't'), 'I': ('características (intensidad, frecuencia, área de impacto)', 't'),
           'K': ('tendencias (influencia del cambio climático)', 't'), 'M': ('fuentes de información', 't'), 'O': ('medidas de reducción del riesgo', 't')}
    for f in range(48, 67):
        out += fila('K6', f, 'Peligro natural: ' + t(SK, f'B{f}'), {
            'D': ('¿existe este peligro en la zona? (sí o no)', 't'), 'E': ('nivel de peligro (bajo, medio, alto, muy alto)', 't'), 'F': ('¿hay antecedentes de ocurrencia? (sí o no)', 't'),
            'G': ('cuántas veces y cuándo ocurrió la última vez', 't'), **med})
    for f in (68, 69):
        out += fila('K6', f, 'Peligro antrópico: ' + t(SK, f'B{f}'), med)
    return out


ANEXAS = [
    (B.A, 'A', 'Sección A: Análisis previo de la intervención', seccion_a, r'^(A\d)\.?\s', ''),
    (ALT, 'ALT2', 'Alternativa 2 de solución (localización, tecnología, impacto ambiental, riesgos, metas y costos de la alternativa 2)', alternativa2,
     r'^(?:([b-d])\.\s|(E\d(?:\.\d+)+)\.?\s)', 'Alt2 '),
    (G, 'G', 'Sección G: Análisis de la red de servicios de salud (RIS), población y producción', seccion_g, r'^(G\d(?:\.\d+)*)\.?\s?', ''),
    (SH, 'H', 'Sección H: Evaluación de la infraestructura del CSMC (ambientes y grado de seguridad)', seccion_h,
     [(4, 'H1', 'Ambientes existentes: cantidad, área y funcionalidad'), (30, 'H2', 'Grado de seguridad de la infraestructura por servicio (bajo 0, medio 0.5, alto 1)')], ''),
    (B.SI, 'I', 'Sección I: Programa Médico Funcional (se llena solo con E2.4.1)', lambda: [], [(3, 'I1', 'Programa Médico Funcional')], ''),
    (SJ, 'J', 'Sección J: Programa de recursos humanos en salud', seccion_j, r'^(J\d)\.?\s', ''),
    (SK, 'K', 'Sección K: Terreno de la alternativa seleccionada', seccion_k, r'^(K\d)\.?\s', ''),
]


# ------------------------------------------------------------------ instructivo
def partir_instructivo(ids):
    lineas = INSTRUCTIVO.read_text(encoding='utf-8').split('\n')
    limpia = [re.sub(r'\s+', ' ', x).strip() for x in lineas]
    anexos = [('G', r'ANEXO N°01 -ENFOQUE DE LA RIS$'), ('H', r'ANEXO N° 02- SECCION H DIAGNOSTICO DE INFRAESTRUCTURA$'), ('I', r'ANEXO N° 03- PROGRAMA MEDICIO FUNCIONAL'),
              ('J', r'ANEXO N° 04: SECCIÓN J-PROGRAMA DE RECURSOS HUMANOS EN SALUD$'), ('_5', r'ANEXO N° 05- PRECISIONES'), ('_6', r'ANEXO N° 06- PROGRAMA DE EQUIPAMIENTO DEL PROYECTO$'),
              ('_7', r'ANEXO N° 07- SANEAMIENTO'), ('K', r'ANEXO N 08 -SECCION K'), ('_9', r'ANEXO N°9 -ESTRUCTURA')]
    pos = []
    for cod, rx in anexos:
        ks = [k for k, x in enumerate(limpia) if re.match(rx, x) and '....' not in x]
        assert ks, ('anexo no encontrado', cod)
        pos.append((ks[-1], cod))
    assert pos == sorted(pos), pos
    lim = lambda a, b: C.limpio([x for x in lineas[a:b] if not x.startswith('--- página')])
    textos = {cod: lim(k, pos[n + 1][0] if n + 1 < len(pos) else len(lineas)) for n, (k, cod) in enumerate(pos)}
    # Precisiones de los servicios, equipamiento y saneamiento: van con la sección que las usa.
    textos['I'] += '\n\n' + textos.pop('_5')
    textos['K'] = textos['K'] + '\n\n' + textos.pop('_7') + '\n\n' + textos.pop('_9')
    equip = textos.pop('_6')
    ini = next(k for k, x in enumerate(limpia) if re.match(r'A1\. DETERMINACIÓN DEL TIPO', x))
    marcas, vistos = [], set()
    # erratas de numeración del instructivo: E2.3.1 y E3.1 se repiten
    por_linea = {'E2.3.1 Aspectos Técnicos': 'E2.4.1', 'E3.1 SOSTENIBILIDAD': None, 'E.2.4.2. METAS FISICAS': 'E2.4.3'}
    for k in range(ini, pos[0][0]):
        x = limpia[k]
        m = re.match(r'^(SECCI[ÓO]N\s+([A-F])\b[.:]?|([A-F]\.?\d(?:\s?\.\s?\d+)*)\.?)\s+\S', x)
        if not m:
            continue
        nid = m.group(2) or re.sub(r'^([A-F])\.', r'\1', re.sub(r'\s', '', m.group(3)))
        fijo = next((v for q, v in por_linea.items() if x.startswith(q)), 0)
        nid = nid if fijo == 0 else fijo
        if nid in ('E2', 'E3') and not re.match(r'E\d\.? [A-ZÓ ]{8}', x):
            continue  # «E2 N° horas en que se utilizan…»: variable de la oferta
        if nid in ids and nid not in vistos:
            vistos.add(nid)
            marcas.append((k, nid))
    for n, (k, nid) in enumerate(marcas):
        textos[nid] = lim(k, marcas[n + 1][0] if n + 1 < len(marcas) else pos[0][0])
    textos['E2.4.1'] += '\n\n' + equip
    return textos


def encabezados(hoja, patron, pref=''):
    ws = base.wb[hoja]
    if isinstance(patron, list):
        return patron
    if hoja == P:
        e = [(f, i, ti) for f, _, i, ti in S.buscar_encabezados(ws, S.PATRON_PRINCIPAL)] + [(637, 'E3.2b', 'Mitigación de riesgos (sostenibilidad)')]
    else:
        e = [(f, i, ti) for f, _, i, ti in S.buscar_encabezados(ws, [(patron, lambda m: pref + next(g for g in m.groups() if g))])]
    return sorted(e)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    enc = encabezados(P, None)
    titulos = {i: ti for _, i, ti in enc}
    datos = [(P, None, principal(), titulos)]
    hojas = []
    for hoja, cod, titulo, fn, patron, pref in ANEXAS:
        e = encabezados(hoja, patron, pref)
        hojas.append((hoja, cod, titulo, e))
        datos.append((hoja, cod, fn(), {i: ti for _, i, ti in e}))
    listos = {}
    for hoja, cod, ds, tit in datos:
        ws = base.wb[hoja]
        cs = []
        for x in ds:
            c = C.campo(base, ws, *x[:5], codigo=cod)
            assert c['seccion'] in tit, (hoja, x)
            if len(x) > 5:
                c['grupo'], c['grupoCelda'] = x[5:]
            cs.append(c)
        ids = {c['celda'] for c in cs}
        assert len(ids) == len(cs), (hoja, 'campos repetidos', [c['celda'] for c in cs if [d['celda'] for d in cs].count(c['celda']) > 1][:10])
        ing = set(B.celdas(B.INGRESOS.get(hoja, [])))
        assert ids == ing, (hoja, 'sin campo', B.H.rangos(ing - ids), 'sin ingreso', B.H.rangos(ids - ing))
        vis = {}
        for c in cs:
            vis.setdefault((c['seccion'], c['etiqueta'], c['columna']), []).append(c['celda'])
        rep = {k: v for k, v in vis.items() if len(v) > 1 and k[1]}
        assert not rep, (hoja, 'rótulos iguales', list(rep.items())[:5])
        cs.sort(key=lambda c: (c['fila'], c['col']))
        listos[hoja] = cs

    textos = partir_instructivo({i for i in titulos} | {i for h in hojas for _, i, _ in h[3]})
    (AQUI / 'instructivo').mkdir(exist_ok=True)
    for f in (AQUI / 'instructivo').glob('*.md'):
        f.unlink()

    def md(nid, titulo, txt):
        (AQUI / f'instructivo/{nid}.md').write_text(f'## {nid}. {titulo}\n\n{txt}\n', encoding='utf-8', newline='\n')
        return f'instructivo/{nid}.md'

    secciones = []
    for k, (f, nid, titulo) in enumerate(enc):
        padre = nid.rsplit('.', 1)[0] if '.' in nid else nid[0] if len(nid) > 1 else None
        while padre and padre not in titulos:
            padre = padre.rsplit('.', 1)[0] if '.' in padre else (padre[0] if len(padre) > 1 else None)
        txt = textos.get(nid, '')
        secciones.append({'id': nid, 'titulo': titulo, 'padre': padre, 'archivo': md(nid, titulo, txt), 'caracteres': len(txt),
                          'filaIni': f, 'filaFin': max(f, enc[k + 1][0] - 1) if k + 1 < len(enc) else 712})
    for hoja, cod, titulo, e in hojas:
        if cod != 'ALT2':
            md(cod, titulo, '\n\n'.join(textos.get(i, '') for _, i, _ in e) if cod == 'A' else textos[cod])
    anexos = {'catalogos': {'ubigeo': [f'{int(r[0]):06d} | ' + ' | '.join(str(x).strip() for x in r[3:0:-1]) for r in
                                       base.wb['UBIGEO'].iter_rows(min_row=2, max_row=2090, max_col=4, values_only=True) if str(r[0]).isdigit() and r[3]]}, 'hojas': []}
    for hoja, cod, titulo, e in hojas:
        bs = [{'id': i, 'titulo': ti[:120], 'filaIni': f, 'filaFin': max(f, e[k + 1][0] - 1) if k + 1 < len(e) else base.wb[hoja].max_row} for k, (f, i, ti) in enumerate(e)]
        anexos['hojas'].append({'codigo': cod, 'hoja': hoja, 'titulo': titulo, 'bloques': bs, 'campos': listos[hoja], 'tablas': []})

    def escribir(nombre, x):
        (AQUI / nombre).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    escribir('campos.json', listos[P])
    escribir('secciones.json', secciones)
    escribir('anexos.json', anexos)
    print('principal:', len(listos[P]), {c: len(v) for (_, c, _, _), v in zip(hojas, [listos[h[0]] for h in hojas])}, 'total', sum(map(len, listos.values())))
    print('ubigeo:', anexos['catalogos']['ubigeo'][:2], len(anexos['catalogos']['ubigeo']))
    print('numerales sin texto del instructivo:', [s['id'] for s in secciones if s['caracteres'] < 40])


if __name__ == '__main__':
    main()
