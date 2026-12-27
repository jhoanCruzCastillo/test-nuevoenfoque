"""Genera los datos de la plantilla D1 de limpieza pública a partir de base.xlsx y del instructivo oficial:
campos.json (hoja «FICHA»), secciones.json, anexos.json (las demás hojas) e instructivo/*.md.

Uso:  python generar.py      (después de preparar_base.py --collabora: los rótulos se leen de los valores calculados)
"""
import importlib.util
import json
import re
import sys
import warnings
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries

warnings.filterwarnings('ignore')
AQUI = Path(__file__).resolve().parent


def modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = modulo('generar_ciai', AQUI.parent / 'fte-ciai' / 'generar.py')
B = modulo('preparar_lp', AQUI / 'preparar_base.py')
INSTRUCTIVO = AQUI.parents[1] / 'texto' / '2_INSTRUCTIVO_FTE_LIMPIEZA_PUBLICA_MINAM.txt'
CRITERIOS = AQUI / 'criterios.md'          # lo que decían las tres hojas de imágenes del Excel oficial
base = C.Base(AQUI / 'base.xlsx')
calc = openpyxl.load_workbook(AQUI / 'base.xlsx', data_only=True)
TAPA = {}
for _ws in base.wb:
    for _r in _ws.merged_cells.ranges:
        a, b, c, d = range_boundaries(str(_r))
        for y in range(b, d + 1):
            for x in range(a, c + 1):
                TAPA[_ws.title, get_column_letter(x) + str(y)] = get_column_letter(a) + str(b)


def t(hoja, ref, n=130):
    """Rótulo de una celda (el valor calculado; si depende de una condición, el texto que trae dentro la fórmula)."""
    ref = TAPA.get((hoja, ref), ref)
    v = calc[hoja][ref].value
    if v in (None, '', 0):
        f = str(base.wb[hoja][ref].value or '')
        dentro = re.findall(r'"([^"]{4,})"', f) if f.startswith('=') else [f]
        v = max(dentro, key=len) if dentro else ''
    return re.sub(r'\s+', ' ', str(v)).strip(' .:*')[:n]


def fila(sec, f, etiqueta, cols):
    return [(f'{c}{f}', sec, etiqueta, nombre, tipo) for c, (nombre, tipo) in cols.items()]


def unicos(datos):
    """Dos renglones con el mismo rótulo se distinguen por su orden."""
    veces, out = {}, []
    for ref, sec, et, col, tipo in datos:
        k = (sec, et, col)
        veces[k] = veces.get(k, 0) + 1
        out.append((ref, sec, et if veces[k] == 1 else f'{et} ({veces[k]}.º renglón)', col, tipo))
    return out


X = 'marcar X si aplica'
ANIOS = 'Q T W Z AC AF AI AL AO AR'.split()
FIN = 'V X Z AB AD AF AH AJ AL AN AP AR'.split()
FIS = 'Y AA AC AE AG AI AK AM AO AQ AS AU'.split()


def accion(r):
    """Texto de la acción de la fila r del cuadro 3.4 (372 a 419)."""
    if r in (378, 379):
        return t(B.FI, 'N378') + (' (hasta 10 mil habitantes)' if r == 378 else ' (más de 10 mil habitantes)')
    if r >= 399:                       # las acciones de gestión y de participación tienen varios renglones: el planteamiento técnico dice cuál es cada uno
        x = t(B.PT, f'B{r + 198 if r <= 412 else r + 202}', 200)
        return f'{OTRO[r]} (especifique)' if r in OTRO else x
    while not (x := t(B.FI, f'N{r}')):
        r -= 1
    return x


OTRO = {412: 'Otro equipo, vehículo o instrumento de supervisión', 406: 'Otra acción para las capacidades del área', 415: 'Otro material de difusión', 419: 'Otra acción de participación ciudadana'}


# 3.5.1 y 3.5.3 repiten las acciones de 3.4 en el mismo orden.
FILA_34 = dict(zip([431, 433, 434, 435, *range(437, 444), *range(445, 455), *range(456, 462), *range(463, 477), *range(478, 485)], range(372, 420)))
FISICAS = [544, 546, 547, 548, *range(550, 557), *range(558, 568), *range(569, 575), *range(576, 590), *range(591, 598)]


# ------------------------------------------------------------------ FICHA
def principal():
    h = B.FI
    o = [('AU6', '1.1', 'Fecha de registro de la ficha', '', 'f'), ('B17', '1.2', 'Naturaleza de intervención', '', 't'), ('B20', '1.2', 'Departamento', '', 't'), ('O20', '1.2', 'Provincia', '', 't'),
         ('AB20', '1.2', 'Distrito', '', 't'), ('AO20', '1.2', 'Localidad urbana', '', 't'), ('AC29', '1.3', '¿El proyecto pertenece a un programa de inversión?', '', 't'),
         ('AC31', '1.3', 'Código del programa de inversión', '', 't'), ('AC34', '1.3', '¿El proyecto pertenece a un conglomerado autorizado?', '', 't'), ('AC36', '1.3', 'Código del conglomerado', '', 't')]
    for sec, fs, que in (('1.4', (40, 41, 42), 'Unidad Formuladora'), ('1.5', (56, 57, 58), 'Unidad Ejecutora de Inversiones')):
        o += [(f'S{f}', sec, f'{que}: {n}', '', 't') for f, n in zip(fs, ('sector (nivel de gobierno)', 'pliego', 'nombre'))]
    o += [('S43', '1.4', 'Persona responsable de la Unidad Formuladora', '', 't'), ('S44', '1.4', 'Persona responsable de la formulación', '', 't'),
          ('S47', '1.4', 'Autor de la ficha técnica (solo si la elaboró una consultoría)', '', 't'), ('S48', '1.4', 'Costo de elaboración de la ficha técnica en soles (solo si la elaboró una consultoría)', '', 'n'),
          ('V51', '1.4', 'N° de convenio con el gobierno local (solo si formula un gobierno regional o un sector)', '', 't'), ('S59', '1.5', 'Persona responsable de la Unidad Ejecutora de Inversiones', '', 't')]
    for f, que in ((51, 'inicio'), (53, 'término')):
        o += fila('1.4', f, f'Convenio con el gobierno local: fecha de {que}', {'AN': ('día', 'n'), 'AP': ('mes (número)', 'n'), 'AR': ('año', 'n')})
    o += [('O69', '1.6', 'Ubigeo del distrito', '', 'u'), *fila('1.6', 70, 'Coordenadas UTM WGS84 del proyecto', {'Q': ('X: este (m)', 'n'), 'AA': ('Y: norte (m)', 'n'), 'AN': ('cota (msnm)', 'n')}), ('O71', '1.6', 'Región natural', '', 't')]
    o += [(f'AE{f}', '2.1.2', t(h, f'B{f}', 200), '', 'p' if f == 136 else 'n') for f in (115, 128, 130, 131, 132, 133, 135, 136)]
    for k, f in enumerate((124, 125, 126), 1):
        o += fila('2.1.2', f, f'Sitio de disposición o área degradada {k}', {'P': ('X: este (m)', 'n'), 'W': ('Y: norte (m)', 'n'), 'AE': ('área (m2)', 'n')})
    # 2.2, 2.5 y 2.6: marcas
    for sec, refs, col, que in (('2.2', B.CAUSAS_D, 'C', 'Causa directa'), ('2.2', B.CAUSAS_I, 'V', 'Causa indirecta'), ('2.2', ['B190:B193'], 'C', 'Efecto directo'), ('2.2', ['U190', 'U191'], 'V', 'Efecto indirecto'),
                                ('2.5', B.MEDIOS[:-1], 'C', 'Medio de primer nivel'), ('2.5', B.MEDIOS[-1:], 'V', 'Medio fundamental'), ('2.6', B.ACCIONES, 'AC', 'Acción'), ('2.7', B.TERRENOS, 'G', 'Saneamiento físico legal'),
                                ('2.7', B.ESTUDIOS, 'D', 'Requerimiento')):
        for ref in B.celdas(refs):
            f = int(re.sub(r'\D', '', ref))
            texto = t(h, f'{"B" if f in (300, 301) and sec == "2.7" else col}{f}', 200)
            if sec == '2.6' and f in (281, 286, 288, 291):
                texto = OTRO[{281: 406, 286: 412, 288: 415, 291: 419}[f]]
            o.append((ref, sec, f'{que}: {texto}', X, 't'))
    for k, f in enumerate(range(202, 208), 1):
        o += fila('2.3', f, f'Involucrado {k}', {'B': ('nombre', 't'), 'G': ('ámbito', 't'), 'P': ('posición', 't'), 'AA': ('intereses', 't'), 'AK': ('compromisos', 't')})
    o += fila('2.7', 301, 'Saneamiento físico legal, otro caso', {'V': ('documento en la fase de formulación', 't'), 'AP': ('documento en la fase de ejecución', 't')})
    o.append(('H326', '3.1', 'Periodo de ejecución del proyecto en meses', '', 'n'))
    for r in [*range(372, 420)]:
        o.append((f'AK{r}', '3.4', f'{accion(r)} — {t(h, f"AD{r}") or "Tecnología"}', 'detalle', 't'))
    for f, r in FILA_34.items():
        et = f'{t(h, f"B{f}") or accion(r)} — {accion(r)}' if t(h, f'B{f}') and t(h, f'B{f}') != accion(r) else accion(r)
        o += fila('3.5.1', f, et, {'AK': ('expediente técnico: fecha de inicio', 'f'), 'AO': ('expediente técnico: fecha de término', 'f'), 'AS': ('ejecución: fecha de inicio', 'f'), 'AW': ('ejecución: fecha de término', 'f')})
        if f in (445, 450, 456):
            o += fila('3.5.1', f, et, {'X': ('meta en unidad de medida (cantidad de espacios físicos)', 'n'), 'AD': ('meta en unidad representativa (m2)', 'n')})
    o += [('Q489', '3.5.2', 'Fecha prevista de inicio de ejecución: mes (número)', '', 'n'), ('W489', '3.5.2', 'Fecha prevista de inicio de ejecución: año', '', 'n'),
          ('F491', '3.5.2', 'Tipo de periodo del cronograma', '', 't'), ('P491', '3.5.2', 'Número de periodos del cronograma', '', 'n')]
    for f in range(496, 516):
        o += fila('3.5.2', f, f'Avance financiero: {t(h, f"B{f}")} ({t(h, f"P{f}") or "documento"})', {c: (f'periodo {k} (S/)', 'n') for k, c in enumerate(FIN, 1)})
    for f, r in zip(FISICAS, range(372, 420)):
        o += fila('3.5.3', f, f'Avance físico: {accion(r)}', {c: (f'periodo {k}', 'n') for k, c in enumerate(FIS, 1)})
    for f in range(598, 603):
        et = f'Avance físico: {t(h, f"B{f}")}'
        o += fila('3.5.3', f, et, {**{c: (f'periodo {k}', 'n') for k, c in enumerate(FIS, 1)}, 'AW': ('total', 'n')})
    o += fila('3.5.5', 651, 'Cierre parcial de plataformas del relleno sanitario', {c: (f'año {k} (S/)', 'n') for k, c in enumerate(ANIOS, 1)})
    o += [('O658', '3.5.5', 'Fecha prevista de inicio de operaciones: mes (número)', '', 'n'), ('R658', '3.5.5', 'Fecha prevista de inicio de operaciones: año', '', 'n'),
          ('B685', '3.7.1', 'Área técnica responsable de la operación y mantenimiento', '', 't'), ('B690', '3.7.2', '¿La Unidad Ejecutora de Inversiones se encarga de la operación y mantenimiento con su presupuesto?', '', 't')]
    for k, f in enumerate((693, 694), 1):
        o += fila('3.7.2', f, f'Acuerdo institucional {k} que garantiza la operación y mantenimiento', {'S': ('documento', 't'), 'X': ('entidad u organización', 't'), 'AG': ('compromiso', 't')})
    for f in range(702, 709):
        o += fila('3.7.3', f, 'Peligro: ' + (t(h, f'B{f}') if f < 708 else 'otros'), {'L': ('ocurrencia', 't'), 'O': ('frecuencia', 't'), 'S': ('intensidad', 't'), 'W': ('afectación', 't'), 'AF': ('medidas de mitigación', 't')})
    o += [('B708', '3.7.3', 'Peligro: otros', 'cuál es', 't'), ('R712', '3.8', 'Modalidad de ejecución de la obra', '', 't'), ('R714', '3.8', 'Fuente de financiamiento', '', 't')]
    for que, fs in (('Impacto negativo durante la ejecución', (720, 721, 722)), ('Impacto negativo durante el funcionamiento', (724, 725))):
        for k, f in enumerate(fs, 1):
            o += fila('3.9', f, f'{que} {k}', {'B': ('impacto', 't'), 'N': ('medida de mitigación', 't'), 'AA': ('costo (S/)', 'n')})
    o += [(f'Z{f}', '3.10', f'Meta del indicador: {t(h, f"Q{f}", 160)}', '', 'n') for f in (744, *range(747, 754))]
    o += [(f'Q{f}', '3.10', f'Meta de la acción: {t(h, f"S{f}", 160)}' + (f' — {t(h, f"G{f}")}' if t(h, f'G{f}') else ''), '', 'n') for f in (781, 782, 783, 785, 786, 787, 788)]
    return o + [('B793', '3.11', 'Conclusiones y recomendaciones', '', 't')]


# ------------------------------------------------------------------ DATOS
def datos():
    h = B.DA
    o = [(f'N{f}', 'DAT.1', n, '', 'n') for f, n in ((7, 'Año del censo'), (8, 'Año de formulación (año base)'), (9, 'Año de inversión'))]
    o += [('Q14', 'DAT.2', 'Población distrital total en el año del censo', '', 'n'), ('Q15', 'DAT.2', 'Población beneficiaria en el año del censo', '', 'n'), ('Q16', 'DAT.2', 'Número total de viviendas urbanas', '', 'n'),
          ('Q18', 'DAT.2', 'Tasa de crecimiento poblacional anual', '', 'p')]
    o += [(f'AQ{f}', 'DAT.2', t(h, f'Y{f}'), '', 'n') for f in (14, 16, 17, 18, 19)]
    o += [(f'Q{f}', 'DAT.3', t(h, f'B{f}') if f in (23, 24, 26) else 'Generación no domiciliaria: ' + t(h, f'B{f}'), '', 'n') for f in (23, 24, *range(26, 33))]
    o += [('AQ24', 'DAT.3', 'Cantidad de residuos sólidos barridos (t/día)', '', 'n'), ('AQ30', 'DAT.3', 'Cantidad de papeleras de 50 litros requeridas en vías urbanas y espacios públicos', '', 'n'),
          ('AQ31', 'DAT.3', 'Almacenamiento efectivo en papeleras', '', 'p'), ('AQ32', 'DAT.3', 'Almacenamiento efectivo en contenedores', '', 'p')]
    for que, a, z in (('vías urbanas', 40, 47), ('espacios públicos', 56, 63)):
        for k in range(4):
            n = ('capacidad (m3)', 'n'), ('cantidad (und)', 'n')
            o += fila('DAT.4', a + k, f'Papeleras existentes en {que}, tipo {k + 1}', {'H': n[0], 'L': n[1]}) + fila('DAT.4', a + k, f'Contenedores superficiales existentes en {que}, tipo {k + 1}', {'AF': n[0], 'AJ': n[1]})
            o += fila('DAT.4', z + k, f'Contenedores soterrados existentes en {que}, tipo {k + 1}', {'H': n[0], 'L': n[1]})
    o += [(f'N{f}', 'DAT.5', t(h, f'B{f}') + ' con que cuenta la municipalidad', '', 'n') for f in (71, 72, 73)]
    lon = ('longitud (m)', 'n'), ('número de aceras', 'n')
    for f in [*range(78, 82), *range(86, 92)]:
        o += fila('DAT.5', f, f'Con capa superpuesta, REQUIERE barrido: {t(h, f"B{f}")}', {'J': lon[0], 'N': lon[1]}) + fila('DAT.5', f, f'Con capa superpuesta, YA CUENTA con barrido: {t(h, f"AB{f}")}', {'AJ': lon[0], 'AN': lon[1]})
    for f in [*range(97, 101), *range(105, 111)]:
        o += fila('DAT.5', f, f'Sin capa superpuesta (papeleo): {t(h, f"B{f}")}', {'J': lon[0], 'N': lon[1]})
    for k, f in enumerate(range(118, 128), 1):
        o += fila('DAT.6', f, f'Vehículo de recolección existente {k}', {'B': ('antigüedad (años)', 'n'), 'G': ('tipo de vehículo', 't'), 'K': ('capacidad (m3)', 'n'), 'AF': ('número de vehículos', 'n'),
                                                                       'AI': ('viajes por turno', 'n'), 'AL': ('turnos por día', 'n'), 'AO': ('días trabajados por semana', 'n')})
    o += [('Y130', 'DAT.7', 'Total de residuos orgánicos generados (t/día)', '', 'n'), ('AU130', 'DAT.7', 'Total de residuos inorgánicos generados (t/día)', '', 'n'),
          ('B134', 'DAT.7', 'Residuos sólidos orgánicos que se aprovechan hoy (t/día)', '', 'n'), ('V134', 'DAT.7', 'Residuos sólidos inorgánicos que se aprovechan hoy (t/día)', '', 'n')]
    can, ant, ope, est, obs = ('cantidad', 'n'), ('antigüedad (años)', 'n'), ('operativo (SI/NO)', 't'), ('estado', 't'), ('observación', 't')
    for f in (137, 138):
        o += fila('DAT.7', f, t(h, f'B{f}'), {'R': can, 'V': ('capacidad (t/día)', 'n'), 'AA': ant, 'AF': ope, 'AK': est, 'AQ': obs})
    for fs, sec, que in ((range(142, 150), 'DAT.7', 'Planta orgánica existente: '), (range(151, 161), 'DAT.7', 'Planta inorgánica existente: '), (range(165, 167), 'DAT.8', ''), (range(169, 180), 'DAT.8', 'Equipo de disposición final existente: ')):
        for f in fs:
            o += fila(sec, f, que + t(h, f'B{f}'), {'R': can, 'V': ('área total (m2)' if f in (165, 166) else 'capacidad (t/día)', 'n'), 'AA': ('capacidad total (t/día)', 'n'), 'AF': ant, 'AK': ope, 'AP': est, 'AV': obs})
    for f in range(184, 188):
        o += fila('DAT.9', f, 'Gestión: ' + t(h, f'B{f}'), {'R': can, 'V': ant, 'AA': ope, 'AF': est, 'AL': obs})
    grupo = ''
    for f in range(193, 277):
        if f'W{f}' in ING[h]:
            o.append((f'W{f}', 'DAT.10', f'Sin proyecto, {grupo}: {t(h, f"D{f}")} ({t(h, f"B{f}")})', 'costo anual (S/)', 'n'))
        else:
            grupo = t(h, f'D{f}').lower()
    return o


# ------------------------------------------------------------------ Planteamiento Técnico
def planteamiento():
    h, o = B.PT, []
    cc = {'C': ('capacidad (m3)', 'n'), 'D': ('cantidad (und)', 'n')}
    gh = {'G': cc['C'], 'H': cc['D']}
    for que, a, i in (('vías urbanas', 11, 15), ('espacios públicos', 24, 28)):
        o += fila('PT.1', a, f'Papeleras nuevas en {que}', cc)
        for k in range(4):
            o += fila('PT.1', i + k, f'Contenedores superficiales nuevos en {que}, tipo {k + 1}', cc) + fila('PT.1', i + k, f'Contenedores soterrados nuevos en {que}, tipo {k + 1}', gh)
    for f in (37, 38, 39):
        o += fila('PT.1', f, f'Reposición: {t(h, f"B{f}")}', {'D': ('años 4 a 6 (se compra el año 3)', 'n'), 'E': ('años 7 a 9 (se compra el año 6)', 'n'), 'F': ('año 10 (se compra el año 9)', 'n'), 'C': ('años 1 a 3', 'n')})
    o += [('C50', 'PT.2', 'Rendimiento óptimo del barrido manual (km por barrendero al día)', '', 'n'), ('C54', 'PT.2', 'Tipo de barrido: BARRIDO MANUAL', X, 't'), ('C55', 'PT.2', 'Tipo de barrido: BARRIDO MIXTO (manual y mecanizado)', X, 't'),
          ('B69', 'PT.2', 'Barrido manual: tipo de locker', '', 't'), ('B111', 'PT.2', 'Barrido mixto: tipo de locker', '', 't'), ('C111', 'PT.2', 'Barrido mixto: lockers', 'cantidad por grupo (1)', 'n'),
          ('B112', 'PT.2', 'Barrido mixto: tipo de barredora mecánica', '', 't'), ('C112', 'PT.2', 'Barrido mixto: barredora mecánica', 'cantidad', 'n'),
          ('C141', 'PT.3', 'Tipo de población: HASTA 10 MIL HABITANTES', X, 't'), ('C142', 'PT.4', 'Tipo de población: MAYOR A 10 MIL HABITANTES', X, 't')]
    veh = {'C': ('capacidad (m3)', 'n'), 'G': ('turnos por día', 'n'), 'H': ('viajes por turno', 'n'), 'J': ('número de vehículos', 'n'), 'L': ('km por vehículo al día en la ruta de recolección', 'n'),
           'M': ('km por vehículo al día hasta el relleno', 'n')}
    DIAS = 'días de recolección a la semana', 'días de recolección al mes', 'días de recolección al año'
    for sec, dia, fijas, lib, mano in (('PT.3', (148, 177, 178, 179), (*range(153, 159), 162, 163, 164, 190), (184, 188, 189), 202), ('PT.4', (250, 272, 273, 274), (*range(256, 266), 279, 283, 284), (), 296)):
        hab = 'hasta 10 mil' if sec == 'PT.3' else 'más de 10 mil'
        for f in dia:
            o.append((f'C{f}', sec, f'{"No aprovechables" if f in (148, 250) else "Aprovechables"}, {hab} habitantes: {t(h, f"B{f}")}', '', 'p' if f in (178, 273) else 'n'))
        for f in (*fijas, *lib):
            apr = 'aprovechables' if f in (184, 188, 189, 190, 279, 283, 284) else 'no aprovechables'
            conv = 'convencional' if f in (*range(153, 159), 184, *range(256, 266), 279) else 'no convencional'
            nombre = t(h, f'B{f}') if f in fijas else {184: 'camión', 188: 'vehículo 1', 189: 'vehículo 2'}[f]
            et = f'Vehículo {conv} para {apr} ({hab} hab.): {nombre}'
            if f in lib:
                o.append((f'B{f}', sec, et, 'tipo de vehículo', 't'))
            o += fila(sec, f, et, veh)
        o.append((f'C{mano}', sec, f'Ayudantes por vehículo compactador o baranda ({hab} habitantes)', '', 'n'))
    o += [(f'C{f}', 'PT.5', 'Orgánicos: ' + t(h, f'B{f}'), '', 'p' if f == 346 else 'n') for f in (344, 345, 346)] + [(f'J{f}', 'PT.5', 'Inorgánicos: ' + t(h, f'I{f}'), '', 'p' if f == 346 else 'n') for f in (344, 345, 346)]
    o += [('C353', 'PT.5', 'Tipo de planta de orgánicos', '', 't'), ('J353', 'PT.5', 'Tipo de planta de inorgánicos', '', 't'), ('C358', 'PT.5', 'Operarios para la valorización de orgánicos', '', 'n'),
          ('J358', 'PT.5', 'Operarios para la valorización de inorgánicos', '', 'n'), ('J363', 'PT.5', 'Planta de inorgánicos MANUAL: rango de residuos generados', '', 't'), ('C387', 'PT.5', 'Orgánicos: costalillos de yute de 75 litros', 'cantidad por operario', 'n'),
          ('J392', 'PT.5', 'Inorgánicos: montacarga (solo semimecanizada o mecanizada)', 'cantidad', 'n'), ('J398', 'PT.5', 'Inorgánicos: sacas de 1000 litros', 'cantidad por operario', 'n')]
    o += [(f'C{f}', 'PT.5', 'Orgánicos: ' + t(h, f'B{f}'), 'cantidad', 'n') for f in (*range(366, 370), 377, 378, 379)]
    o += [(f'J{f}', 'PT.5', f'Inorgánicos, planta {v}: {t(h, f"I{f}")}', 'cantidad', 'n') for v, fs in (('MANUAL', range(366, 371)), ('SEMIMECANIZADA', range(377, 381)), ('MECANIZADA', range(385, 389))) for f in fs]
    o.append(('C424', 'PT.6', 'Tipo de relleno sanitario', '', 't'))
    for v, n, fs, mob in (('MANUAL', {434: 'operadores', 479: 'profundidad o altura máxima de la trinchera o plataforma (m)'}, (439, 440, 441, 445), 458),
                          ('SEMIMECANIZADO', {487: 'operadores', 533: 'profundidad o altura máxima de la trinchera o plataforma (m)'}, (492, 493, 494, 495, 499), 511),
                          ('MECANIZADO', {542: 'operadores', 591: 'profundidad o altura máxima de la trinchera o plataforma (m)'}, (547, 548, 549, 550, 554, 555, 556), 568)):
        o += [(f'C{f}', 'PT.6', f'Relleno {v}: {x}', '', 'n') for f, x in n.items()]
        o += [(f'C{f}', 'PT.6', f'Relleno {v}: {t(h, f"B{f}") if f != 555 else "compactador o tractor"}', 'cantidad', 'n') for f in fs]
        o += [(f'F{mob + k}', 'PT.6', f'Relleno {v}, mobiliario: {t(h, f"B{mob + k}")}', 'número de kits', 'n') for k in range(6)]
    o.append(('B555', 'PT.6', 'Relleno MECANIZADO: compactador o tractor', 'tipo de maquinaria', 't'))
    o += [(f'D{f}', 'PT.7', t(h, f'B{f}', 200), 'cantidad', 'n') for f in range(597, 611)] + [(f'D{f}', 'PT.8', t(h, f'B{f}', 200), 'cantidad', 'n') for f in range(615, 622)]
    return o


# ------------------------------------------------------------------ Costos
def costos():
    h, o, grupo, prev = B.CE, [], '', 0
    TIT = {9: 'Almacenamiento', 22: 'Barrido manual', 27: 'Barrido mixto', 32: 'Barrido, herramientas', 41: 'Barrido, EPP', 59: 'Vehículo convencional, no aprovechables, hasta 10 mil hab.',
           67: 'Vehículo convencional, no aprovechables, más de 10 mil hab.', 79: 'Vehículo no convencional, no aprovechables', 86: 'Vehículo convencional, aprovechables, hasta 10 mil hab.',
           88: 'Vehículo convencional, aprovechables, más de 10 mil hab.', 91: 'Vehículo no convencional, aprovechables, hasta 10 mil hab.', 95: 'Vehículo no convencional, aprovechables, más de 10 mil hab.',
           100: 'Recolección, herramientas', 111: 'Recolección, EPP de ayudantes', 125: 'Recolección, EPP de choferes', 138: 'Orgánicos, equipos', 144: 'Orgánicos, maquinaria semimecanizada',
           146: 'Orgánicos, maquinaria mecanizada', 150: 'Orgánicos, herramientas', 157: 'Orgánicos, EPP', 175: 'Inorgánicos, equipos planta manual', 181: 'Inorgánicos, equipos planta semimecanizada',
           186: 'Inorgánicos, equipos planta mecanizada', 192: 'Inorgánicos, maquinaria', 195: 'Inorgánicos, herramientas', 201: 'Inorgánicos, EPP', 221: 'Relleno manual, equipos', 226: 'Relleno semimecanizado, equipos',
           232: 'Relleno mecanizado, equipos', 239: 'Relleno manual, maquinaria', 242: 'Relleno semimecanizado, maquinaria', 245: 'Relleno mecanizado, maquinaria', 251: 'Relleno manual, herramientas',
           259: 'Relleno semimecanizado, herramientas', 266: 'Relleno mecanizado, herramientas', 274: 'Relleno manual, EPP', 287: 'Relleno semimecanizado, EPP', 300: 'Relleno mecanizado, EPP',
           314: 'Relleno, mobiliario', 326: 'Gestión municipal', 344: 'Participación de la población'}
    for f in sorted(int(r[1:]) for r in ING[h]):
        grupo = TIT.get(f, grupo)
        sec = 'CE.1' if f < 57 else 'CE.2' if f < 136 else 'CE.3' if f < 172 else 'CE.4' if f < 218 else 'CE.5' if f < 324 else 'CE.6'
        et = t(B.PT, f'B{f + 271}', 200) if f >= 326 else t(h, f'B{f}') or {28: 'lockers', 29: 'barredora mecánica', 23: 'lockers', 86: 'camión', 91: 'vehículo 1', 92: 'vehículo 2', 246: 'compactador o tractor'}.get(f, 'renglón')
        o.append((f'H{f}', sec, f'{grupo}: {et}', 'costo unitario (S/)', 'n'))
    return o


def presupuesto(h, bloques, par):
    """Metrado y precio de cada partida con unidad: (capítulo, primera fila, última, columna del código)."""
    o = []
    for sec, a, z, k in bloques:
        ic = B.numero(k)
        cod, des, uni, met, pre = (get_column_letter(ic + j) for j in range(5))
        titulos = {}
        for f in range(9 if h != B.PR else 8, z + 1):
            c, x = str(base.wb[h][f'{cod}{f}'].value or '').strip(), t(h, f'{des}{f}')
            if f'{met}{f}' not in ING[h]:
                if c and x:
                    titulos[c.count('.')] = x
                    titulos = {n: v for n, v in titulos.items() if n <= c.count('.')}
                continue
            if f < a:
                continue
            u = t(h, f'{uni}{f}')
            if h == B.PR and f in (178, 179, 180):  # la descripción y la unidad dependen de B178
                x, u = {178: ('IMPERMEABILIZACIÓN CON GEOMEMBRANA O ARCILLA (suministro y colocación)', 'm2 geomembrana, m3 arcilla'), 179: (x, 'm2'), 180: (x, 'm3')}[f]
                if f == 178:
                    o.append((f'{des}{f}', sec, f'{c} Material de la impermeabilización del relleno', 'geomembrana o arcilla', 't'))
            et = f'{c} {x} [{u}] · {titulos[max(titulos)]}' if u else f'{c} Medida de mitigación de riesgos'
            if not u:
                o += [(f'{des}{f}', sec, et, 'descripción', 't'), (f'{uni}{f}', sec, et, 'unidad', 't')]
            o += [(f'{met}{f}', sec, et, 'metrado', 'n'), (f'{pre}{f}', sec, et, 'precio unitario (S/)', 'n')]
    for sec, col, f in par:
        o += [(f'{col}{f + k}', sec, f'Presupuesto de obra: {n}', 'porcentaje', 'p') for k, n in enumerate(('gastos generales', 'utilidad', 'IGV'))]
    return o


def expediente():
    h, o = B.EX, []
    pt, n = {'D': ('participación (%)', 'p'), 'E': ('tiempo (meses)', 'n'), 'F': ('costo (S/)', 'n')}, ('cantidad', 'n')
    for f in range(9, 20):
        o += fila('EX.1', f, 'Gestión del proyecto: ' + t(h, f'B{f}', 160), {**pt, **({'C': ('unidad', 't')} if f == 19 else {})})
    for f in [*range(28, 39), 41, 42, 45]:
        o += fila('EX.2', f, 'Estudio definitivo, personal: ' + t(h, f'B{f}'), {'C': n, **pt})
    for f in range(48, 54):
        o += fila('EX.2', f, 'Estudio definitivo, estudios: ' + t(h, f'B{f}', 160), {'D': n, 'F': ('costo (S/)', 'n')})
    for sec, que, fs in (('EX.3', 'Supervisión del estudio definitivo', (63, 64, 65)), ('EX.4', 'Supervisión de la ejecución', (*range(77, 82), 84)), ('EX.5', 'Liquidación', (93, 94, 95, 98))):
        for f in fs:
            o += fila(sec, f, f'{que}: {t(h, f"B{f}")}', {'C': n, **pt})
    return o


def opera():
    h, o, grupo = B.OM, [], ''
    REQ = {'D': ('requerimiento anual, años 1 a 3', 'n'), 'E': ('requerimiento anual, años 4 a 6', 'n'), 'F': ('requerimiento anual, años 7 a 9', 'n'), 'G': ('requerimiento anual, año 10', 'n'), 'H': ('costo unitario (S/)', 'n')}
    cortes = [(4, 'OM.1'), (57, 'OM.2'), (101, 'OM.3'), (167, 'OM.4'), (242, 'OM.5'), (309, 'OM.6'), (387, 'OM.7'), (465, 'OM.8')]
    PERSONAL = (19, 60, 61, 107, 108, 171, 172, 248, 315, 393, 394, 471, 472)
    fase = ''
    for f in range(4, 478):
        cols = {c: x for c, x in REQ.items() if f'{c}{f}' in ING[h]}
        if f in PERSONAL:  # la ficha multiplica personas por este costo, sin los 12 meses
            cols['H'] = ('costo ANUAL de una persona (S/)', 'n')
        titulo = t(h, f'B{f}') or t(h, f'A{f}')
        if not cols:
            if re.match(r'I{1,2}\. ', titulo) or f in (16, 57):
                fase = 'mantenimiento' if 'MANTEN' in titulo else 'operación'
            elif re.match(r'[ivx]+\.? ', titulo) or re.match(r'vii ', titulo):
                grupo = re.sub(r'^[ivx]+\.? ', '', titulo)
            continue
        o += fila([s for a, s in cortes if a <= f][-1], f, f'{fase}, {grupo}: {t(h, f"B{f}")}', cols)
    return o


def reinversion():
    h, o = B.RE, []
    u = ('costo unitario (S/)', 'n')
    G = [('RE.1', 'Almacenamiento', range(7, 10), 'G'), ('RE.1', 'Barrido', (17,), 'G'), ('RE.1', 'Barrido, barredora mecánica', (23,), 'E'), ('RE.2', 'No aprovechables, convencional, hasta 10 mil hab.', range(32, 38), 'E'),
         ('RE.2', 'No aprovechables, convencional, más de 10 mil hab.', range(39, 49), 'E'), ('RE.2', 'No aprovechables, no convencional', range(55, 58), 'E'), ('RE.2', 'Aprovechables, convencional, hasta 10 mil hab.', (64,), 'E'),
         ('RE.2', 'Aprovechables, convencional, más de 10 mil hab.', (66,), 'E'), ('RE.2', 'Aprovechables, no convencional, hasta 10 mil hab.', (74, 75, 76), 'E'), ('RE.2', 'Aprovechables, no convencional, más de 10 mil hab.', (78, 79), 'E'),
         ('RE.3', 'Valorización', (87, 88), 'G'), ('RE.3', 'Disposición final', (96, 98), 'E'), ('RE.3', 'Gestión', (105, 107), 'E')]
    for sec, que, fs, col in G:
        for f in fs:
            o.append((f'{col}{f}', sec, f'Reposición, {que}: {t(h, f"B{f}") or {74: "vehículo 1", 75: "vehículo 2"}.get(f, "camión" if f == 64 else "barredora mecánica")}', *u))
    o.append(('D96', 'RE.3', f'Reposición, Disposición final: {t(h, "B96")}', 'cantidad (m2)', 'n'))
    for f, que in ((130, 'Disposición final: obras de reinversión (celdas o plataformas)'), (133, 'Gestión: reposición de vehículos')):
        o += fila('RE.4', f, que, {get_column_letter(3 + k): (f'año {k} (S/)', 'n') for k in range(11)})
    return o


ING = {h: set(B.celdas(r)) for h, r in B.INGRESOS.items()}
HOJAS = [
    (B.DA, 'DAT', 'Datos: población, generación de residuos y diagnóstico del servicio', datos, 'b',
     [(5, 'DAT.1', 'Información general'), (12, 'DAT.2', 'Información poblacional'), (21, 'DAT.3', 'Generación de residuos sólidos'), (36, 'DAT.4', 'Diagnóstico: almacenamiento'), (69, 'DAT.5', 'Diagnóstico: barrido'),
      (113, 'DAT.6', 'Diagnóstico: recolección'), (130, 'DAT.7', 'Diagnóstico: valorización'), (162, 'DAT.8', 'Diagnóstico: disposición final'), (181, 'DAT.9', 'Diagnóstico: gestión'),
      (189, 'DAT.10', 'Costos de operación y mantenimiento sin proyecto')]),
    (B.PT, 'PT', 'Planteamiento técnico: cantidades de cada proceso', planteamiento, 'Planteamiento Técnico',
     [(8, 'PT.1', 'Almacenamiento'), (44, 'PT.2', 'Barrido'), (139, 'PT.3', 'Recolección: hasta 10 mil habitantes'), (246, 'PT.4', 'Recolección: más de 10 mil habitantes'), (340, 'PT.5', 'Valorización'), (418, 'PT.6', 'Disposición final'),
      (593, 'PT.7', 'Gestión municipal'), (612, 'PT.8', 'Participación de la población')]),
    (B.CE, 'CE', 'Costos unitarios de equipamiento y consultorías', costos, 'Costos Equipo y Consul',
     [(4, 'CE.1', 'Almacenamiento y barrido'), (57, 'CE.2', 'Recolección'), (136, 'CE.3', 'Valorización de orgánicos'), (172, 'CE.4', 'Valorización de inorgánicos'), (218, 'CE.5', 'Disposición final'), (324, 'CE.6', 'Gestión y participación')]),
    (B.PV, 'PVO', 'Presupuesto de obra: planta de valorización de orgánicos',
     lambda: presupuesto(B.PV, [('PVO.1', 9, 151, 'A'), ('PVO.2', 9, 156, 'I')], [('PVO.1', 'B', 157), ('PVO.2', 'J', 162)]), 'P. Val. Orgánico',
     [(9, 'PVO.1', 'Planta de orgánicos DENTRO del relleno sanitario'), (9, 'PVO.2', 'Planta de orgánicos FUERA del relleno sanitario')]),
    (B.PI, 'PVI', 'Presupuesto de obra: planta de valorización de inorgánicos',
     lambda: presupuesto(B.PI, [('PVI.1', 9, 158, 'A'), ('PVI.2', 9, 80, 'I'), ('PVI.3', 81, 271, 'I'), ('PVI.4', 272, 470, 'I')], [('PVI.1', 'C', 164), ('PVI.2', 'K', 476)]), 'k. P. Val. inor',
     [(9, 'PVI.1', 'Planta de inorgánicos DENTRO del relleno sanitario'), (9, 'PVI.2', 'Planta de inorgánicos FUERA del relleno: planta de reciclaje'), (81, 'PVI.3', 'Planta de inorgánicos FUERA del relleno: servicios higiénicos y casetas'),
      (272, 'PVI.4', 'Planta de inorgánicos FUERA del relleno: oficina, almacén, comedor y obras provisionales')]),
    (B.PR, 'PRS', 'Presupuesto de obra: relleno sanitario',
     lambda: presupuesto(B.PR, [('PRS.1', 8, 155, 'A'), ('PRS.2', 156, 256, 'A')], [('PRS.2', 'C', 260)]), 'm. P. Relleno Sanitario',
     [(8, 'PRS.1', 'Relleno sanitario: caseta administrativa'), (156, 'PRS.2', 'Relleno sanitario: vía de acceso, trinchera, lixiviados, cercos y mitigación')]),
    (B.EX, 'EX', 'Gestión del proyecto, estudio definitivo, supervisión y liquidación', expediente, 'n. Ex Técnico y otros',
     [(2, 'EX.1', 'Gestión del proyecto'), (23, 'EX.2', 'Estudio definitivo (expediente técnico)'), (58, 'EX.3', 'Supervisión del estudio definitivo'), (69, 'EX.4', 'Supervisión de la ejecución'), (88, 'EX.5', 'Liquidación')]),
    (B.OM, 'OM', 'Operación y mantenimiento con proyecto', opera, 'o. O&M',
     [(4, 'OM.1', 'Almacenamiento y barrido manual'), (57, 'OM.2', 'Barrido manual y mecanizado'), (101, 'OM.3', 'Recolección: hasta 10 mil habitantes'), (167, 'OM.4', 'Recolección: más de 10 mil habitantes y mantenimiento'),
      (242, 'OM.5', 'Valorización de orgánicos'), (309, 'OM.6', 'Valorización de inorgánicos'), (387, 'OM.7', 'Disposición final'), (465, 'OM.8', 'Gestión')]),
    (B.RE, 'RE', 'Reposiciones y reinversiones', reinversion, 'p. Reinv',
     [(1, 'RE.1', 'Almacenamiento y barrido'), (26, 'RE.2', 'Recolección'), (83, 'RE.3', 'Valorización, disposición final y gestión'), (112, 'RE.4', 'Reinversiones por año')]),
]


# ------------------------------------------------------------------ instructivo
def partir_instructivo():
    lineas = [x for x in INSTRUCTIVO.read_text(encoding='utf-8').split('\n') if not re.match(r'\s*--- página', x)]
    marcas = [(k, m[1].rstrip('.')) for k, x in enumerate(lineas) if (m := re.match(r'^\s*([123]\.\d{1,2}(?:\.\d)?)\.?\s+\S{4}', x))]
    ini = next(k for k, x in enumerate(lineas) if re.match(r'^\s*1\.1 ARTICULACI', x))
    marcas = [(k, n) for k, n in marcas if k >= ini]
    out = {}
    for j, (k, n) in enumerate(marcas):
        out[n] = C.limpio(lineas[k:marcas[j + 1][0] if j + 1 < len(marcas) else len(lineas)])
    hojas, actual = {}, None
    for x in lineas[:ini]:
        for _, cod, _, _, clave, _ in HOJAS:
            if (clave == 'b' and x.startswith('b. Datos')) or (clave != 'b' and x.startswith(clave)):
                actual = cod
        if re.match(r'^[a-z]\. ', x) and not any(x.startswith(c[4]) for c in HOJAS) and not x.startswith('b. Datos'):
            actual = None
        if actual:
            hojas.setdefault(actual, []).append(x)
    return out, {k: C.limpio(v) for k, v in hojas.items()}


def encabezados():
    out = []
    for f in range(7, 794):
        a, b = str(base.wb[B.FI][f'A{f}'].value or ''), re.sub(r'\s+', ' ', str(base.wb[B.FI][f'B{f}'].value or '')).strip()
        m = re.match(r'^(\d\.\d(?:\.\d)?)', a.strip()) or re.match(r'^(\d\.\d{1,2}\.?\d?)', b)
        if m:
            nid = m[1].rstrip('.')
            if nid == '3.1' and 'CONCLUSIONES' in b + a:
                nid = '3.11'
            if '3.10' in (a + b) and 'MARC' in a + b:
                nid = '3.10'
            if 'CONCLUSIONES' in a + b:
                nid = '3.11'
            titulo = re.sub(r'^[\d., ]+', '', b or a).strip(' :.')
            out.append((f, nid, {'3.10': 'MATRIZ DE MARCO LÓGICO', '3.11': 'CONCLUSIONES Y RECOMENDACIONES'}.get(nid, titulo)[:120]))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    textos, porhoja = partir_instructivo()
    enc = encabezados()
    criterios = CRITERIOS.read_text(encoding='utf-8') if CRITERIOS.exists() else ''
    trozos = {m[1]: m[2].strip() for m in re.finditer(r'^# (\S+)[^\n]*\n(.*?)(?=^# |\Z)', criterios, re.S | re.M)}
    (AQUI / 'instructivo').mkdir(exist_ok=True)
    for f in (AQUI / 'instructivo').glob('*.md'):
        f.unlink()

    def md(nid, titulo, txt):
        (AQUI / f'instructivo/{nid}.md').write_text(f'## {nid}. {titulo}\n\n{txt}\n', encoding='utf-8', newline='\n')
        return f'instructivo/{nid}.md'
    secciones, ultima, ids = [], base.wb[B.FI].max_row, {n for _, n, _ in enc}
    for k, (f, nid, titulo) in enumerate(enc):
        padre = nid.rsplit('.', 1)[0] if nid.count('.') == 2 and nid.rsplit('.', 1)[0] in ids else None
        txt = '\n\n'.join(x for x in (textos.get(nid, '') or (textos.get(padre, '') if padre else ''), trozos.get(nid, '')) if x)
        secciones.append({'id': nid, 'titulo': titulo, 'padre': padre, 'archivo': md(nid, titulo, txt), 'caracteres': len(txt), 'filaIni': 5 if k == 0 else f,
                          'filaFin': enc[k + 1][0] - 1 if k + 1 < len(enc) else ultima})
    for _, cod, ti, _, _, _ in HOJAS:
        md(cod, ti, '\n\n'.join(x for x in (porhoja.get(cod, ''), trozos.get(cod, '')) if x))
    ciai = json.loads((AQUI.parent / 'fte-ciai' / 'anexos.json').read_text(encoding='utf-8'))
    anexos = {'catalogos': {'ubigeo': ciai['catalogos']['ubigeo']}, 'hojas': []}

    def lista(hoja, datos_, titulos, cod=None):
        cs = [C.campo(base, base.wb[hoja], *d, codigo=cod) for d in unicos(datos_)]
        ids_, ing = [c['celda'] for c in cs], ING[hoja]
        assert len(set(ids_)) == len(ids_), (hoja, 'repetidos', [i for i in ids_ if ids_.count(i) > 1][:9])
        assert set(ids_) == ing, (hoja, 'sin campo', B.H.rangos(ing - set(ids_)), 'sin ingreso', B.H.rangos(set(ids_) - ing))
        assert {c['seccion'] for c in cs} <= titulos, (hoja, {c['seccion'] for c in cs} - titulos)
        malos = [c['celda'] for c in cs if len(c['etiqueta']) < 4 or re.search(r'(: |— )$', c['etiqueta'])]
        assert not malos, (hoja, 'sin rótulo', malos[:20])
        return sorted(cs, key=lambda c: (c['fila'], c['col']))
    campos = lista(B.FI, principal(), ids)
    for h, cod, ti, fn, _, e in HOJAS:
        filas = [f for f, _, _ in e] + [base.wb[h].max_row + 1]
        bs = [{'id': n, 'titulo': x, 'filaIni': f, 'filaFin': next(g for g in filas if g > f) - 1} for f, n, x in e]
        anexos['hojas'].append({'codigo': cod, 'hoja': h, 'titulo': ti, 'bloques': bs, 'campos': lista(h, fn(), {b['id'] for b in bs}, cod), 'tablas': []})
    for nombre, x in (('campos.json', campos), ('secciones.json', secciones), ('anexos.json', anexos)):
        (AQUI / nombre).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    print('campos: principal', len(campos), {h['codigo']: len(h['campos']) for h in anexos['hojas']}, 'total', len(campos) + sum(len(h['campos']) for h in anexos['hojas']))
    print('numerales:', [n for _, n, _ in enc])
    print('instructivo:', {k: len(v) for k, v in textos.items()}, {k: len(v) for k, v in porhoja.items()})


if __name__ == '__main__':
    main()
