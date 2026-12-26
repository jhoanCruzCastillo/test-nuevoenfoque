"""Genera los datos de la plantilla D1 de Riego Tecnificado a partir de base.xlsx y del instructivo oficial:
campos.json (hoja «1. Identificación»), secciones.json, anexos.json (las demás hojas) e instructivo/*.md.

Uso:  python generar.py      (después de preparar_base.py)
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


C = modulo('generar_ciai', AQUI.parent / 'fte-ciai' / 'generar.py')
B = modulo('preparar_rt', AQUI / 'preparar_base.py')
INSTRUCTIVO = AQUI.parents[1] / 'texto' / '2_INSTRUCTIVO_FTS_RIEGO_TECNIFICADO_MINAGRI.txt'
base = C.Base(AQUI / 'base.xlsx')
MESES = 'enero febrero marzo abril mayo junio julio agosto setiembre octubre noviembre diciembre'.split()
S1, S2, S3 = '1. Identificación', '2. Balance Hídrico', '3. Costos'


def t(hoja, ref, n=120):
    return re.sub(r'\s+', ' ', str(base.wb[hoja][ref].value or '')).strip(' .:*')[:n]


def fila(sec, f, etiqueta, cols):
    return [(f'{c}{f}', sec, etiqueta, nombre, tipo) for c, (nombre, tipo) in cols.items()]


# ------------------------------------------------------------------ 1. Identificación
def principal():
    o = [('G10', '1', 'Código único del proyecto en el Banco de Inversiones (lo asigna el registro)', '', 't'),
         ('G18', '1.3', 'Contribución al cierre de brechas: hectáreas que el proyecto tecnifica', '', 'n')]
    o += fila('2', 23, 'Nombre del proyecto', {'B': ('naturaleza de intervención (primera parte del nombre)', 't'), 'E': ('objeto (parte central del nombre)', 't'), 'G': ('localización (última parte del nombre)', 't')})
    for sec, fs, que in (('4', (35, 37, 39), 'Unidad Formuladora'), ('5', (48, 50, 52), 'Unidad Ejecutora de Inversiones')):
        o += [(f'E{f}', sec, f'{que}: {n}', '', 't') for f, n in zip(fs, ('sector (nivel de gobierno)', 'pliego', 'nombre de la unidad'))]
    for sec, f, que in (('4', 41, 'Persona responsable de formular la ficha técnica'), ('4', 43, 'Persona responsable de la Unidad Formuladora'), ('5', 54, 'Persona responsable de la Unidad Ejecutora de Inversiones')):
        o += fila(sec, f, que, {'E': ('nombre y apellidos', 't'), 'I': ('profesión', 't')})
    o.append(('E56', '5', 'Órgano técnico responsable de la ejecución', '', 't'))
    o += [(f'E{f}', '6.1', n, '', 't') for f, n in zip(range(63, 67), ('Región (departamento)', 'Provincia', 'Distrito', 'Localidad'))]
    o += fila('6.2', 70, 'Coordenadas UTM WGS84 del proyecto', {'F': ('este (m)', 'n'), 'H': ('norte (m)', 'n'), 'J': ('zona («18 - L»)', 't')})
    o += [('E71', '6.2', 'Altura del proyecto (msnm)', '', 'n'), ('E72', '6.2', 'Región natural', '', 't'), ('E73', '6.2', 'Ubigeo del distrito', '', 'u')]
    o += fila('6.3', 77, 'Ubicación hidrográfica', {'C': ('vertiente', 't'), 'E': ('cuenca', 't'), 'G': ('subcuenca', 't'), 'I': ('microcuenca', 't')})
    for k, f in enumerate(range(82, 86), 1):
        o += fila('6.4', f, f'Vía de acceso, tramo {k}', {'B': ('desde', 't'), 'C': ('hasta', 't'), 'D': ('distancia (km)', 'n'), 'E': ('tiempo (horas)', 'n'), 'F': ('tipo de vía', 't'), 'G': ('estado: B bueno, R regular, M malo', 't')})
    o += [(f'E{f}', '6.5', n, '', 't') for f, n in zip(range(90, 96), ('Autoridad Administrativa del Agua (AAA)', 'Administración Local del Agua (ALA)', 'Junta de usuarios', 'Comisión de usuarios', 'Comité de usuarios', 'Otras organizaciones de usuarios'))]
    o += fila('6.5', 96, 'Organización de usuarios formalizada por la ANA', {'F': ('marcar X si es SÍ', 't'), 'H': ('marcar X si es NO', 't')})
    for f in range(102, 108):
        o += fila('6.6', f, 'Fuente hídrica: ' + t(S1, f'B{f}'), {'C': ('nombre' + (' (y qué fuente es)' if f == 107 else ''), 't'), 'D': ('este (m)', 'n'), 'E': ('norte (m)', 'n'), 'F': ('zona («18 - L»)', 't'), 'G': ('altitud (msnm)', 'n')})
    o += [('B117', '7.1', 'Descripción de la situación actual', '', 't'), ('B122', '7.2', 'Problema central', '', 't')]
    for sec, i, que, org in (('8.1', 140, 'Población afectada', (('F', 'junta de usuarios'), ('H', 'comisión de usuarios'), ('J', 'nivel mayor de la organización de usuarios de agua (OUA)'))),
                             ('8.2', 147, 'Población objetivo (beneficiarios directos)', (('F', 'comité de usuarios'), ('H', 'bloque de riego'), ('J', 'grupo de gestión empresarial (GGE)')))):
        o += fila(sec, i, que, {'D': ('tipo de población (rural o urbana)', 't'), **{c: (n, 't') for c, n in org}})
        o += [(f'D{i + 1}', sec, f'{que}: número de usuarios (familias)', '', 'n'), (f'D{i + 2}', sec, f'{que}: número de personas', '', 'n'), (f'D{i + 3}', sec, f'{que}: fuente de información', '', 't')]
    o.append(('B157', '9.1', 'Objetivo central', '', 't'))
    for f, n in ((162, 'Indicador 1: rendimiento agrícola del cultivo predominante, en kg/ha'), (163, 'Indicador 2: eficiencia de aplicación del riego parcelario, en %')):
        o += fila('9.2', f, n, {'B': ('nombre del indicador', 't'), 'G': ('valor actual', 'n'), 'H': ('meta', 'n'), 'I': ('fuente de verificación', 't')})
    for k, f in enumerate(range(174, 178), 1):
        o += fila('10', f, f'Involucrado {k}', {'B': ('nombre', 't'), 'D': ('ámbito (nacional, regional, local, otros)', 't'), 'E': ('entidad a la que pertenece', 't'),
                                              'F': ('posición (cooperante, beneficiario, oponente, perjudicado)', 't'), 'G': ('intereses', 't'), 'I': ('contribución', 't')})
    return o + [(f'D{f}', '11', f'Alternativa {k}', 'descripción del sistema de riego', 't') for k, f in ((1, 182), (2, 183))]


# ------------------------------------------------------------------ 2. Balance Hídrico
def balance():
    o = [('G10', '12', 'Horizonte de evaluación (años)', '', 'n'), ('B13', '12', 'Sustento técnico del horizonte elegido', '', 't'),
         ('G17', '12', 'Solo si el horizonte es mayor a 10 años: periodo de productividad del cultivo (frutales tardíos)', '', 't'), ('G18', '12', 'Solo si el horizonte es mayor a 10 años: otro sustento', '', 't'),
         ('F29', '14.1', '¿Tiene licencia de uso de agua?', '', 't'), ('I29', '14.1', '¿Tiene acreditación de disponibilidad hídrica?', '', 't'), ('E30', '14.1', 'Documento de la ANA que sustenta la licencia o la acreditación', '', 't'),
         ('E34', '14.2', 'Caudal autorizado de la fuente (l/s)', '', 'n'), ('D51', '14.2', 'Fuente de información de la oferta', '', 't'),
         ('E58', '15.1', 'Sin proyecto: método de riego parcelario actual', '', 't'), ('E59', '15.1', 'Sin proyecto: eficiencia de aplicación actual', '', 'p')]
    for sec, cab, que in (('15.1', 61, 'Sin proyecto'), ('15.2', 90, 'Con proyecto')):
        cols = {c: f'cultivo {k}' for k, c in enumerate(B.CULTIVO, 1)}
        o += fila(sec, cab, f'{que}: método de riego de cada cultivo', {c: (n, 't') for c, n in cols.items()})
        o += fila(sec, cab + 1, f'{que}: cédula, nombre del cultivo', {c: (n, 't') for c, n in cols.items()})
        for m, mes in enumerate(MESES):
            o += fila(sec, cab + 2 + m, f'{que}: hectáreas en {mes}', {c: (n, 'n') for c, n in cols.items()})
    o.append(('D77', '15.1', 'Sin proyecto: fuente de información de la demanda', '', 't'))
    for k, f in ((1, 81), (2, 85)):
        o += [(f'E{f}', '15.2', f'Con proyecto, método {k}: área a beneficiar (ha)', '', 'n'), (f'E{f + 1}', '15.2', f'Con proyecto, método {k}: método de riego', '', 't'),
              (f'E{f + 2}', '15.2', f'Con proyecto, método {k}: eficiencia de aplicación, en % (75, 90…)', '', 'n')]
    o.append(('D106', '15.2', 'Con proyecto: fuente de información de la demanda', '', 't'))
    return o + [('B149', '17.1', 'Análisis de tamaño', '', 't'), ('B152', '17.2', 'Análisis de localización', '', 't'), ('B155', '17.3', 'Análisis de tecnología', '', 't')]


# ------------------------------------------------------------------ 3. Costos
def costos():
    o = [('C11', '18', 'Descripción de la alternativa de solución', '', 't'), ('H20', '19.1', 'Expediente técnico (estudios definitivos): costo a precios de mercado (S/)', '', 'n')]
    ws = base.wb[S3]
    for f in (*range(22, 37), 38, 39, 40):
        n = t(S3, f'C{f}')
        cols = {}
        if f <= 38:
            cols['D'] = ('tipo de ítem', 't')
        if f != 38:
            cols['F'] = (f'meta ({ws[f"E{f}"].value})', 'n')
        cols['G'] = ('costo unitario (S/)' if f != 38 else 'costo por hectárea (S/)', 'n')
        if f <= 30:
            cols['J'] = (f'capacidad de producción ({str(ws[f"I{f}"].value).strip()})', 'n')
        o += fila('19.1', f, n, cols)
    o += [('C43', '19.1', 'Fuente de información de los costos', '', 't'), ('C45', '19.1', 'Potencia acumulada del equipo de bombeo (Hp)', '', 'n')]
    for f, n in ((52, 'Componente 1: estudio definitivo'), (53, 'Componente 2: instalación de equipos de riego'), (54, 'Componente 3: capacitación en operación y mantenimiento'), (55, 'Componente 4: asistencia técnica')):
        o += fila('19.2', f, n, {'I': ('fecha de inicio', 'f'), 'J': ('fecha de término', 'f')})
    o += [('J64', '19.3', 'Porcentaje de las obras parcelarias que paga el Estado (en blanco: 80 %)', '', 'p'), ('D79', '19.5', 'Modalidad de ejecución', '', 't')]
    for f, n in ((88, 'Componente 1: estudio definitivo'), (89, 'Componente 2: riego tecnificado'), (90, 'Componente 3: capacitación en O&M'), (91, 'Componente 4: asistencia técnica')):
        o += fila('20.1', f, f'Avance físico, {n}', dict(zip('DEFGHI', [(x, 'p') for x in ('año 1, meses 1-3', 'año 1, meses 4-6', 'año 1, meses 7-9', 'año 1, meses 10-12', 'año 2', 'año 3')])))
    o += [('G107', '21', 'Costo de reposición, referencial anual (S/)', '', 'n'), ('G109', '21', 'Año en que se aplica el costo de reposición', '', 'n')]
    for c, d, que in (('C', 'D', 'sin proyecto'), ('H', 'I', 'con proyecto')):
        o += [(f'{c}{f}', '22', f'Costo anual de operación y mantenimiento {que}: {n}', '', 'n') for f, n in ((117, 'mano de obra'), (118, 'materiales'), (119, 'herramientas'))]
        o += [(f'{d}{f}', '22', f'Bombeo {que}: {n}', '', 'n') for f, n in ((125, 'potencia (Hp)'), (127, 'horas de operación al día'), (128, 'días de operación al año'), (131, 'motor eléctrico, tarifa (S/ por kWh)'),
                                                                           (134, 'motor a combustión, consumo (gal por Hp y hora)'), (135, 'motor a combustión, costo del combustible (S/ por galón)')) if (d, f) != ('I', 125)]
    return o


# ------------------------------------------------------------------ 4. Beneficios
def beneficios():
    o = []
    datos = ((1, 'área de cédula (ha)'), (2, 'rendimiento (kg/ha)'), (3, 'precio en chacra (S/ por kg)'), (6, 'costo de producción (S/ por ha)'))
    for sec, est, perm, que in (('23.1', 14, (25, 35), 'Sin proyecto'), ('23.2', 49, (61, 71), 'Con proyecto')):
        cols = {c: f'cultivo estacional {k}' for k, c in enumerate('CDEFG', 1)}
        o += fila(sec, est, f'{que}, cultivos estacionales: nombre', {c: (n, 't') for c, n in cols.items()})
        for d, n in datos:
            o += fila(sec, est + d, f'{que}, cultivos estacionales: {n}', {c: (x, 'n') for c, x in cols.items()})
        for k, r in enumerate(perm, 1):
            o.append((f'B{r}', sec, f'{que}, cultivo permanente {k}: nombre', '', 't'))
            for d, n in datos:
                o += fila(sec, r + d, f'{que}, cultivo permanente {k}: {n}', {c: (f'año {a}', 'n') for a, c in enumerate(B.ANIOS, 1)})
    return o


# ------------------------------------------------------------------ 5. Sostenibilidad
def sostenibilidad():
    o = [('B11', '25.1', 'Responsable de la operación y mantenimiento', '', 't')]
    for k, f in ((1, 16), (2, 17)):
        o += fila('25.2', f, f'Acuerdo {k} que garantiza la operación y mantenimiento', {'E': ('documento', 't'), 'F': ('compromiso', 't')})
    o += [('C23', '26.1', 'Desastres naturales en el área del proyecto: marcar X si NO la han afectado', '', 't'), ('C24', '26.1', 'Desastres naturales en el área del proyecto: marcar X si SÍ la han afectado', '', 't')]
    for f in range(29, 43):
        o += fila('26.2', f, 'Peligro: ' + t(B.SOS, f'B{f}'), {'D': ('nivel (BAJO, MEDIO, ALTO)', 't'), 'E': ('medidas de reducción del riesgo' + (' (y qué peligro es)' if f == 42 else ''), 't'), 'J': ('costo (S/)', 'n')})
    o += [('C50', '27.1', 'Certificación ambiental emitida por la DGAAA: marcar X si NO la tiene', '', 't'), ('C51', '27.1', 'Certificación ambiental emitida por la DGAAA: marcar X si SÍ la tiene', '', 't')]
    for ini, que in ((57, 'ejecución'), (61, 'operación')):
        for k in range(3):
            o += fila('27.2', ini + k, f'Impacto ambiental {k + 1} durante la {que}', {'C': ('impacto negativo', 't'), 'F': ('medida de mitigación', 't'), 'J': ('costo (S/)', 'n')})
    return o + [('E86', '30', 'Fecha de formulación', '', 'f')]


# ------------------------------------------------------------------ hojas del cálculo hídrico
def por_mes(cols, sec, f, etiqueta):
    return fila(sec, f, etiqueta, {c: (m, 'n') for c, m in zip(cols, MESES)})


def oferta():
    return [x for f, n in ((7, 'Caudal asignado por la organización de usuarios (l/s)'), (9, 'Tiempo de riego por dotación (horas por hectárea)'), (10, 'Área de riego (ha)'), (13, 'Frecuencia de la dotación: cada cuántos días'))
            for x in por_mes(B.MES_O, 'OFE.1', f, n)]


def kc():
    return [x for sec, ini, que in (('KC.1', 19, 'sin proyecto (15.1)'), ('KC.2', 48, 'con proyecto (15.2)')) for k in range(4)
            for x in por_mes(B.MESES, sec, ini + k, f'Kc del cultivo {k + 1} {que}')]


def demanda():
    return [x for f, n in ((10, 'Evapotranspiración de referencia Eto (mm/día)'), (13, 'Precipitación efectiva (mm/día)')) for x in por_mes(B.MES_D, 'DEM.1', f, n)]


HOJAS = [
    (B.BAL, 'BAL', 'Horizonte, oferta, demanda y balance hídrico (numerales 12 a 17)', balance, None),
    (B.COS, 'COS', 'Alternativa, costos de inversión, cronograma, reposición, operación y mantenimiento (numerales 18 a 22)', costos, None),
    (B.BEN, 'BEN', 'Beneficios y evaluación costo-beneficio (numerales 23 y 24)', beneficios, None),
    (B.SOS, 'SOS', 'Sostenibilidad, riesgos, certificación ambiental y documentos (numerales 25 a 31)', sostenibilidad, None),
    (B.OFE, 'OFE', 'Hoja de cálculo «Oferta»: caudal, horas y frecuencia de riego de cada mes (de aquí sale 14.2)', oferta, [(3, 'OFE.1', 'Oferta hídrica por mes')]),
    (B.KC, 'KC', 'Hoja de cálculo «Kc»: coeficientes de los cultivos por mes (de aquí sale la demanda)', kc, [(2, 'KC.1', 'Kc de los cultivos sin proyecto'), (28, 'KC.2', 'Kc de los cultivos con proyecto')]),
    (B.DEM, 'DEM', 'Hoja de cálculo «Demanda»: evapotranspiración y precipitación efectiva por mes', demanda, [(6, 'DEM.1', 'Datos del clima por mes')]),
]
NUMERAL = re.compile(r'^(\d{1,2})\.\s?(\d)?\.?\s+(.+)$')
# El Excel agregó 23 (beneficios) y 24 (evaluación): lo que el instructivo numera 23 a 29 es 25 a 31 en la ficha.
CORRIDO = {str(n): str(n + 2) for n in range(23, 30)}
SIN_INSTRUCTIVO = {
    '23': 'El instructivo oficial (2017) no explica este numeral: se agregó después en el Excel. El valor neto de la producción (VNP) de cada cultivo es su valor bruto (hectáreas × rendimiento × '
          'precio en chacra) menos su costo de producción (hectáreas × costo por hectárea). Los cultivos estacionales tienen un solo dato para todos los años; los permanentes, uno por año, porque el '
          'rendimiento cambia mientras la plantación madura. Un año en blanco repite el valor del anterior.',
    '24': 'El instructivo oficial (2017) no explica este numeral: se agregó después en el Excel. Beneficios incrementales = VNP con proyecto menos VNP sin proyecto. Costos incrementales: en el año 0, la inversión total (19.2); '
          'del año 1 al 10, la operación y mantenimiento con proyecto menos sin proyecto (22), más la reposición en el año que dice 21. La tasa es 8 %. El B/C de la ficha es el valor actual de los flujos netos entre la inversión.',
}


def encabezados(hoja):
    out = []
    for r in base.wb[hoja].iter_rows(min_col=2, max_col=2):
        m = NUMERAL.match(re.sub(r'\s+', ' ', r[0].value).strip()) if isinstance(r[0].value, str) else None
        if m:
            nid = m[1] + (f'.{m[2]}' if m[2] else '')
            if nid not in {x[1] for x in out}:
                out.append((r[0].row, nid, m[3].strip(' :')[:120]))
    return out


def partir_instructivo():
    """Texto del instructivo por numeral: cada uno trae sus indicaciones y luego un ejemplo que repite el título."""
    lineas = [x for x in INSTRUCTIVO.read_text(encoding='utf-8').split('\n') if not re.match(r'\s*(--- página|\d+$|Instructivo Práctico|“Mejoramiento del Sistema de Riego Parcelario” \(Riego)', x)]
    marcas, toca = [], 1
    for k, x in enumerate(lineas):
        m = re.match(r'^\s*(\d{1,2})\.\s+[A-ZÁÉÍÓÚ]{4}', x)
        if m and int(m[1]) == toca:
            marcas.append((k, str(toca)))
            toca += 1
    assert toca == 30, toca
    textos = {}
    for n, (k, num) in enumerate(marcas):
        textos[CORRIDO.get(num, num)] = C.limpio(lineas[k:marcas[n + 1][0] if n + 1 < len(marcas) else len(lineas)])
    return {**textos, **SIN_INSTRUCTIVO}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    textos = partir_instructivo()
    # Los ejemplos del instructivo llevan nombres de personas
    for k, x in textos.items():
        textos[k] = re.sub(r'CARLOS NATIVIDAD TORERO|LUIS LIVORA CANTELLA|JUAN PORTILLA CUETO', 'NOMBRES Y APELLIDOS', x)
    enc = encabezados(B.P)
    hojas = [(h, cod, ti, fn, e or encabezados(h)) for h, cod, ti, fn, e in HOJAS]
    (AQUI / 'instructivo').mkdir(exist_ok=True)
    for f in (AQUI / 'instructivo').glob('*.md'):
        f.unlink()

    def md(nid, titulo, txt):
        (AQUI / f'instructivo/{nid}.md').write_text(f'## {nid}. {titulo}\n\n{txt}\n', encoding='utf-8', newline='\n')
        return f'instructivo/{nid}.md'
    secciones, ultima = [], base.wb[B.P].max_row
    for k, (f, nid, titulo) in enumerate(enc):
        padre = nid.split('.')[0] if '.' in nid else None
        txt = textos.get(nid, '')
        archivo = md(nid, titulo, txt) if not padre else f'instructivo/{padre}.md'
        secciones.append({'id': nid, 'titulo': titulo, 'padre': padre, 'archivo': archivo, 'caracteres': len(txt or textos.get(padre, '')), 'filaIni': 8 if nid == '1' else f,
                          'filaFin': enc[k + 1][0] - 1 if k + 1 < len(enc) else ultima})
    for h, cod, ti, _, e in hojas:
        nums = {'OFE': ['14'], 'KC': ['15'], 'DEM': ['15']}.get(cod) or [n for _, n, _ in e if '.' not in n]
        for f, n, titulo in e:
            if cod in ('BAL', 'COS', 'BEN', 'SOS') and '.' not in n:
                md(n, titulo, textos[n])
        md(cod, ti, '\n\n'.join(textos[n] for n in nums))
    ciai = json.loads((AQUI.parent / 'fte-ciai' / 'anexos.json').read_text(encoding='utf-8'))
    anexos = {'catalogos': {'ubigeo': ciai['catalogos']['ubigeo']}, 'hojas': []}

    def lista(hoja, datos, titulos, cod=None):
        cs = [C.campo(base, base.wb[hoja], *d, codigo=cod) for d in datos]
        ids, ing = [c['celda'] for c in cs], set(B.celdas(B.INGRESOS[hoja]))
        assert len(set(ids)) == len(ids), (hoja, 'repetidos', [i for i in ids if ids.count(i) > 1])
        assert set(ids) == ing, (hoja, 'sin campo', B.H.rangos(ing - set(ids)), 'sin ingreso', B.H.rangos(set(ids) - ing))
        assert {c['seccion'] for c in cs} <= titulos, (hoja, {c['seccion'] for c in cs} - titulos)
        vis = [(c['seccion'], c['etiqueta'], c['columna']) for c in cs]
        assert len(set(vis)) == len(vis), (hoja, 'rótulos iguales', [v for v in vis if vis.count(v) > 1][:5])
        return sorted(cs, key=lambda c: (c['fila'], c['col']))
    campos = lista(B.P, principal(), {n for _, n, _ in enc})
    for h, cod, ti, fn, e in hojas:
        bs = [{'id': n, 'titulo': x, 'filaIni': f, 'filaFin': e[k + 1][0] - 1 if k + 1 < len(e) else base.wb[h].max_row} for k, (f, n, x) in enumerate(e)]
        anexos['hojas'].append({'codigo': cod, 'hoja': h, 'titulo': ti, 'bloques': bs, 'campos': lista(h, fn(), {b['id'] for b in bs}, cod), 'tablas': []})
    for nombre, x in (('campos.json', campos), ('secciones.json', secciones), ('anexos.json', anexos)):
        (AQUI / nombre).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    print('campos: principal', len(campos), {h['codigo']: len(h['campos']) for h in anexos['hojas']}, 'total', len(campos) + sum(len(h['campos']) for h in anexos['hojas']))
    print('numerales:', [n for _, n, _ in enc], *[(h['codigo'], [b['id'] for b in h['bloques']]) for h in anexos['hojas']])
    print('instructivo:', {k: len(v) for k, v in textos.items()})


if __name__ == '__main__':
    main()
