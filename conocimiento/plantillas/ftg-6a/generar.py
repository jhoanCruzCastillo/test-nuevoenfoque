"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la hoja principal («DATOS GENERALES», sección 1)
  anexos.json     campos de las demás hojas, con los numerales oficiales del formato como secciones
  secciones.json  numerales del formato y sus partes
  instructivo/    las indicaciones de cada numeral, un archivo por numeral

El Formato N° 06-A no trae un instructivo aparte: indicaciones.md reúne las notas del propio formato, la Directiva
N° 001-2019-EF/63.01 y la Guía General, y cita de dónde sale cada indicación.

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
B = _modulo('preparar_6a', SALIDA / 'preparar_base.py')
import openpyxl  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

XLSX = SALIDA / 'base.xlsx'
LUGAR = {'departamento': ('Departamento', 't'), 'provincia': ('Provincia', 't'), 'distrito': ('Distrito', 't'), 'localidad': ('Localidad o centro poblado', 't')}


def fila(f, sec, rotulo, cols):
    """Una fila del formato: `cols` es {columna: (nombre, tipo)}."""
    return [(f'{c}{f}', sec, rotulo, nombre, tipo) for c, (nombre, tipo) in cols.items()]


def generales():
    out = [(f'R{r}', '1.01', n, '', 't') for r, n in ((9, 'Nivel de gobierno de la Unidad Formuladora'), (11, 'Entidad a la que pertenece la Unidad Formuladora'),
                                                     (13, 'Nombre de la Unidad Formuladora (UF)'), (15, 'Responsable de la Unidad Formuladora (persona)'))]
    out += [(f'G{r}', '1.02', n, '', 't') for r, n in ((21, 'Función'), (23, 'División funcional'), (25, 'Grupo funcional'), (27, 'Sector responsable'), (29, 'Tipología de proyecto'))]
    out += [('B36', '1.03', 'Nombre del proyecto: naturaleza de la intervención', '', 't'), ('J36', '1.03', 'Nombre del proyecto: objeto de la intervención', '', 't'),
            ('Q36', '1.03', 'Nombre del proyecto: localización', '', 't'), ('M43', '1.04', 'Servicios públicos con brecha identificada y priorizada', '', 't')]
    for k in range(B.INDICADORES):
        out += fila(47 + k, '1.04', f'Indicador de brecha {k + 1}', {'B': ('Nombre del indicador', 't'), 'M': ('Unidad de medida', 't'), 'Q': ('Espacio geográfico', 't'),
                                                                     'U': ('Año', 'n'), 'Y': ('Valor', 'n')})
    return out + [(f'M{B.F(B.P, 50)}', '1.04', 'Contribución al cierre de la brecha: capacidad de producción que aporta el proyecto', '', 'n')]


def area():
    out = []
    for sec, ini, que in (('2.01', B.A201, 'Área de estudio'), ('2.02', B.A202, 'Área de influencia')):
        for k in range(B.LOCALIDADES):
            out += fila(ini + k, sec, f'{que}: localidad {k + 1}', {**dict(zip('CGKO', LUGAR.values())), 'S': ('Ubigeo del distrito', 'u')})
    return out + [(f'T{B.F(B.AREA, 27)}', '2.03', 'Leyenda del croquis', '', 't'), (f'G{B.F(B.AREA, 28)}', '2.03', 'Fuente de información del croquis', '', 't')]


def unidad():
    out = [('F5', '3.01', 'Nombre de la Unidad Productora', '', 't'), ('J7', '3.02', 'Código de la Unidad Productora (el que da el Sector)', '', 't')]
    for k in range(B.UPS):
        out += fila(B.A303 + k, '3.03', f'Unidad Productora: localización {k + 1}', {**dict(zip('CFIL', LUGAR.values())), 'O': ('Coordenadas geográficas (latitud, longitud)', 't')})
    return out + [(f'B{B.F(B.UP, 21)}', '3.04', 'Diagnóstico de la Unidad Productora', '', 't')]


def problema():
    out = fila(7, '4.01.A', 'Problema central', {'B': ('Descripción', 't'), 'F': ('Indicador', 't'), 'J': ('Descripción del indicador', 't'), 'M': ('Unidad de medida', 't'), 'N': ('Valor', 'n')})
    for sec, filas, uno, cd in (('4.01.B', B.CAUSA, 'Causa', 'causa'), ('4.01.C', B.EFECTO, 'Efecto', 'efecto')):
        for k, r in enumerate(filas):
            g = 'a' if cd == 'causa' else 'o'
            out += [(f'B{r}', sec, f'{uno} direct{g} {k + 1}', '', 't'), (f'F{r}', sec, f'Sustento de {"la" if g == "a" else "el"} {cd} direct{g} {k + 1}', '', 't')]
            out += [(f'J{r + j}', sec, f'{uno} indirect{g} {k + 1}.{j + 1}', '', 't') for j in range(3)]
    out.append((f'B{B.OBJ}', '4.02.A', 'Descripción del objetivo central', '', 't'))
    for k, fs in enumerate(B.MEDIO):
        out.append((f'C{fs[0]}', '4.02.B', f'Medio fundamental {k + 1}', '', 't'))
        out += [(f'G{r}', '4.02.B', f'Acción {k + 1}.{j + 1} (del medio fundamental {k + 1})', '', 't') for j, r in enumerate(fs)]
    for k, r in enumerate(B.FIN):
        out.append((f'B{r}', '4.02.C', f'Fin directo {k + 1}', '', 't'))
        out += [(f'F{r + j}', '4.02.C', f'Fin indirecto {k + 1}.{j + 1}', '', 't') for j in range(3)]
    return out + [(f'B{r}', '4.03', f'Descripción de la alternativa {k + 1}', '', 't') for k, r in enumerate(B.ALTERNATIVA)]


def horizonte():
    return [(f'{c}{r}', '5.01', n, f'Alternativa {k + 1}', 'n') for r, n in ((7, 'Años de la ejecución del proyecto'), (10, 'Años del funcionamiento del proyecto')) for k, c in enumerate('HJL')]


def brecha():
    out = [(f'B{B.A601}', '6.01', 'Definición y caracterización del servicio o de la cartera de servicios', '', 't')]
    for sec, ini, que in (('6.02', B.A602, 'Demanda'), ('6.03', B.A603, 'Oferta'), ('6.04', B.A604, 'Brecha')):
        for k in range(B.SERVICIOS):
            out += fila(ini + k, sec, f'{que}: servicio {k + 1}', {'B': ('Servicio', 't'), 'C': ('Descripción', 't'), 'E': ('Unidad de medida', 't'),
                                                                  **{c: (f'Año {j + 1}', 'n') for j, c in enumerate(B.ANIO_B)}})
    return out + [(f'B{B.F(B.BREC, 21)}', '6.02', 'Parámetros, supuestos y fuentes de la demanda', '', 't'), (f'B{B.F(B.BREC, 33)}', '6.03', 'Parámetros, supuestos y fuentes de la oferta', '', 't')]


def tecnico():
    return [('B10', '7.01', 'Análisis de tamaño (¿cuánto producir?)', '', 't'), ('B16', '7.02', 'Análisis de localización (¿dónde producir?)', '', 't'),
            ('B22', '7.03', 'Análisis de tecnología (¿cómo producir?)', '', 't')]


OTROS = ['Gestión del proyecto', 'Expediente técnico o documento equivalente', 'Supervisión', 'Liquidación', 'Otros (línea de base, etc.)']


def nombre_accion(k, j):
    return f'Componente {k + 1}: acción {j + 1}' if k < len(B.ACCIONES) else f'Riesgo y mitigación ambiental: medida {j + 1}'


def costos():
    out = []
    for k, (t, fs) in enumerate(B.C801):
        if k < len(B.ACCIONES):
            out.append((f'B{t}', '8.01.A', f'Nombre del componente {k + 1}', '', 't'))
        for j, r in enumerate(fs):
            out += fila(r, '8.01.A', nombre_accion(k, j), {
                'B': ('Acción', 't'), 'E': ('Activo', 't'), 'G': ('Tipo de factor productivo', 't'), 'I': ('Unidad física: unidad de medida', 't'), 'J': ('Unidad física: cantidad', 'n'),
                'K': ('Dimensión física: unidad de medida', 't'), 'L': ('Dimensión física: cantidad', 'n'), 'M': ('Costo unitario (S/)', 'n'), 'N': ('Costo total (S/)', 'n')})
    out += [(f'E{B.OTROS + k}', '8.01.B', n, 'Costo a precios de mercado (S/)', 'n') for k, n in enumerate(OTROS)]
    for k in range(3):
        out.append((f'B{B.A802 + 3 * k}', '8.02', f'Reinversión {k + 1}', '', 't'))
        for j in range(3):
            out += fila(B.A802 + 3 * k + j, '8.02', f'Reinversión {k + 1}: activo {j + 1}', {'D': ('Activo', 't'), 'F': ('Tipo de factor productivo', 't'),
                                                                                       **{c: (f'Año {n + 1}', 'n') for n, c in enumerate(B.ANIO_R)}})
    out += [(f'G{B.FECHA_OP}', '8.03', 'Fecha prevista de inicio de operaciones (mes y año)', '', 't'), (f'G{B.HOR_F}', '8.03', 'Horizonte de funcionamiento (años)', '', 'n')]
    for k, n in enumerate(('Sin proyecto: operación', 'Sin proyecto: mantenimiento', 'Con proyecto: operación', 'Con proyecto: mantenimiento')):
        out += fila(B.A803 + k, '8.03', f'Costo anual (S/) {n[0].lower()}{n[1:]}', {c: (f'Año {j + 1}', 'n') for j, c in enumerate(B.ANIO_B)})
    out += [(f'F{B.INI_E}', '8.04.A', 'Fecha prevista de inicio de ejecución (mes y año)', '', 't'), (f'F{B.TIPO_P}', '8.04.A', 'Tipo de periodo del cronograma', '', 't'),
            (f'F{B.NUM_P}', '8.04.A', 'Número de periodos del cronograma', '', 'n')]
    per = lambda cols: {c: (f'Periodo {j + 1}', 'n') for j, c in enumerate(cols)}
    for k, (t, fs) in enumerate(B.C804):
        for j, r in enumerate(fs):
            out += fila(r, '8.04.A', nombre_accion(k, j), per(B.PER_4))
    for k, n in enumerate(OTROS):
        out += fila(B.OTROS4 + k, '8.04.B', n if k < 4 else 'Otros costos (estudio de línea de base)', per(B.PER_O))
    out += [(f'C{B.AP_SI}', '8.04.C', 'Los beneficiarios SÍ aportan a la inversión', 'Marcar (X)', 't'), (f'H{B.AP_SI}', '8.04.C', 'Monto del aporte de los beneficiarios (S/)', '', 'n'),
            (f'C{B.AP_NO}', '8.04.C', 'Los beneficiarios NO aportan a la inversión', 'Marcar (X)', 't')]
    for k, (_, fs) in enumerate(B.C805):
        for j, r in enumerate(fs):
            out += fila(r, '8.05', nombre_accion(k, j), per(B.PER_5))
    return out


def social():
    filas = [('Valor Actual Neto social (VAN)', 'n'), ('Tasa Interna de Retorno social (TIR)', 'p'), ('Valor Anual Equivalente (VAE)', 'n'), ('Valor Actual de los Costos sociales (VAC)', 'n'),
             ('Costo Anual Equivalente (CAE)', 'n'), ('Costo por capacidad de producción', 'n'), ('Costo por beneficiario directo', 'n')]
    return [(f'{c}{9 + k}', '9.01', n, f'Alternativa {j + 1}', t) for k, (n, t) in enumerate(filas) for j, c in enumerate('FGH')]


def sostenibilidad():
    items = ['Órgano técnico responsable de la operación y mantenimiento', 'Disponibilidad oportuna de recursos para la operación y mantenimiento',
             'Arreglos institucionales para la fase de Funcionamiento', 'Capacidad de gestión del operador']
    out = [x for k, n in enumerate(items) for x in fila(7 + k, '10.01', n, {'G': ('Descripción', 't'), 'K': ('Fuente de información', 't')})]
    for k in range(B.RIESGOS):
        out += fila(B.A1002 + k, '10.02', f'Riesgo {k + 1}', {'B': ('Tipo de riesgo', 't'), 'E': ('Descripción del riesgo', 't'), 'H': ('Probabilidad de ocurrencia', 't'),
                                                             'J': ('Impacto', 't'), 'L': ('Medidas de mitigación', 't')})
    return out


def gestion():
    out = [('F4', '11.01', 'Duración del plan de implementación: años', '', 'n'), ('G4', '11.01', 'Duración del plan de implementación: meses', '', 'n')]
    cols = {'F': ('Fecha de inicio', 'f'), 'G': ('Fecha de fin', 'f'), 'H': ('Órgano responsable', 't')}
    sel = ['convocatoria', 'integración de bases', 'buena pro', 'suscripción del contrato']
    for (ini, s, a, b, x), etapa, ultima in zip(B.PASOS.values(), ('Expediente técnico', 'Supervisión', 'Ejecución'), ('elaboración del ET o ED', 'supervisión del PI', None)):
        for r, n in zip(range(a, b + 1), sel):
            out += fila(r, '11.01', f'{etapa}: {n}', cols)
        if ultima:
            out += fila(x, '11.01', f'{etapa}: {ultima}', cols)
    for k, r in enumerate(B.PASO_ACCION):
        out += fila(r, '11.01', f'Ejecución contractual: acción {k + 1}', {'B': ('Nombre de la acción', 't'), **cols})
    for r, n in zip(B.CIERRE, ('Recepción', 'Liquidación física y financiera', 'Transferencia')):
        out += fila(r, '11.01', n, cols)
    modos = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – Asociación Público Privada (APP)', 'Administración indirecta – Núcleo Ejecutor',
             'Administración indirecta – Ley 29230 (Obras por Impuestos)']
    fuentes = ['Recursos ordinarios', 'Recursos directamente recaudados', 'Recursos por operaciones oficiales de crédito', 'Donaciones y transferencias', 'Recursos determinados']
    out += [(f'G{B.A1102 + k}', '11.02', f'Modalidad de ejecución: {n}', 'Marcar (X)', 't') for k, n in enumerate(modos)]
    out += [(f'G{B.A1103 + k}', '11.03', f'Fuente de financiamiento: {n}', 'Marcar (X)', 't') for k, n in enumerate(fuentes)]
    return out + [(f'B{B.A1104}', '11.04', 'Requerimientos institucionales y normativos', '', 't')]


def ambiental():
    cols = {'B': ('Impacto negativo', 't'), 'F': ('Medida de mitigación', 't'), 'I': ('Costo (S/)', 'n')}
    return [x for ini, n, que in ((B.AMB_E, B.IMPACTOS_E, 'Durante la ejecución'), (B.AMB_F, B.IMPACTOS_F, 'Durante el funcionamiento')) for k in range(n)
            for x in fila(ini + k, '12.01', f'{que}: impacto {k + 1}', cols)]


HOJAS = [
    ('AREA', B.AREA, 'Sección 2: diagnóstico del área de estudio', area), ('UP', B.UP, 'Sección 3: diagnóstico de la unidad productora', unidad),
    ('PROB', B.PROB, 'Sección 4: problema y objetivo', problema), ('HORI', B.HORI, 'Sección 5: horizonte de evaluación', horizonte),
    ('BREC', B.BREC, 'Sección 6: brecha de servicio', brecha), ('TECN', B.TECN, 'Sección 7: análisis técnico', tecnico), ('COST', B.COST, 'Sección 8: costos del proyecto', costos),
    ('EVAL', B.EVAL, 'Sección 9: evaluación social', social), ('SOST', B.SOST, 'Sección 10: sostenibilidad', sostenibilidad), ('GEST', B.GEST, 'Sección 11: gestión del proyecto', gestion),
    ('AMBI', B.AMBI, 'Sección 12: impacto ambiental', ambiental), ('CONC', B.CONC, 'Sección 13: conclusiones y recomendaciones', lambda: [('B6', '13.01', 'Conclusiones y recomendaciones', '', 't')]),
    ('FIRM', B.FIRM, 'Sección 14: firmas (no se llenan con la IA)', None),
]
# Numerales de cada hoja y sus partes: id, título (None: el de indicaciones.md) y filas en la hoja principal.
FILAS_P = {'1': (2, B.F(B.P, 53)), '1.01': (4, 16), '1.02': (18, 30), '1.03': (31, 37), '1.04': (39, B.F(B.P, 53))}
HOJA_DE = {str(k + 2): c for k, (c, *_) in enumerate(HOJAS)}
PARTES = [('4.01.A', 'Problema central y su indicador'), ('4.01.B', 'Causas del problema y su sustento'), ('4.01.C', 'Efectos del problema y su sustento'),
          ('4.02.A', 'Objetivo central'), ('4.02.B', 'Medios fundamentales y acciones'), ('4.02.C', 'Fines directos e indirectos'),
          ('8.01.A', 'Costo de las acciones por componente'), ('8.01.B', 'Otros costos de inversión'), ('8.04.A', 'Cronograma de inversión de las acciones (soles por periodo)'),
          ('8.04.B', 'Cronograma de los otros costos de inversión (soles por periodo)'), ('8.04.C', 'Aporte de los beneficiarios')]


def indicaciones():
    """Un archivo por numeral, y la lista de secciones."""
    texto = (SALIDA / 'indicaciones.md').read_text(encoding='utf-8')
    formato = openpyxl.load_workbook(B.FUENTE, data_only=True)[B.CONC]['B6'].value
    texto = texto.replace('@CONCLUSIONES@', re.sub(r'\s*\n\s*', '\n', formato.split('en términos de lo siguiente:')[-1].strip()))
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    trozos = re.findall(r'^# (\d+(?:\.\d\d)?) (.+)\n([\s\S]*?)(?=^# |\Z)', texto, re.M)
    ids = {t[0] for t in trozos}
    out = []
    for nid, titulo, cuerpo in trozos:
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{cuerpo.strip()}\n', encoding='utf-8', newline='\n')
        f1, f2 = FILAS_P.get(nid, (0, 0))
        out.append({'id': nid, 'titulo': titulo, 'padre': C.padre_de(nid, ids), 'archivo': archivo, 'caracteres': len(cuerpo.strip()), 'filaIni': f1, 'filaFin': f2})
    por_id = {s['id']: s for s in out}
    for nid, titulo in PARTES:
        padre = por_id[C.padre_de(nid, por_id)]
        out.append({'id': nid, 'titulo': titulo, 'padre': padre['id'], 'archivo': padre['archivo'], 'caracteres': padre['caracteres'], 'filaIni': 0, 'filaFin': 0})
    return sorted(out, key=lambda s: C.orden(s['id']))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = C.Base(XLSX)
    secciones = indicaciones()
    titulos = {s['id']: s['titulo'] for s in secciones}
    por_id = {s['id']: s for s in secciones}
    for num, cod in HOJA_DE.items():
        titulo = next(t for c, _, t, _ in HOJAS if c == cod)
        secciones.append({'id': cod, 'titulo': titulo, 'padre': None, 'archivo': por_id[num]['archivo'], 'caracteres': por_id[num]['caracteres'], 'filaIni': 0, 'filaFin': 0})

    def lista(hoja, datos, codigo=None):
        ws = base.wb[hoja]
        cs = [C.campo(base, ws, *d, codigo=codigo) for d in datos]
        assert len({c['id'] for c in cs}) == len(cs), ('campos repetidos', hoja)
        for c in cs:
            assert c['seccion'] in titulos, ('sección sin título', c['id'], c['seccion'])
        # las celdas desbloqueadas y los campos son las mismas, en los dos sentidos (el croquis y las firmas no son campos)
        tapadas = {f'{get_column_letter(k)}{r}' for m in ws.merged_cells.ranges for r in range(m.min_row, m.max_row + 1)
                   for k in range(m.min_col, m.max_col + 1) if (r, k) != (m.min_row, m.min_col)}
        libres = {x.coordinate for x in list(ws._cells.values()) if x.protection.locked is False} - tapadas
        faltan = libres - {c['celda'] for c in cs} - set(B.EDITABLES.get(hoja, []))
        assert not faltan, (hoja, 'celdas de ingreso sin campo', sorted(faltan)[:20])
        return cs

    campos = lista(B.P, generales())
    ciai = json.loads((SALIDA.parent / 'fte-ciai' / 'anexos.json').read_text(encoding='utf-8'))
    anexos = {'catalogos': {'ubigeo': ciai['catalogos']['ubigeo']}, 'hojas': []}  # los 1 874 distritos del INEI
    for num, (cod, hoja, titulo, f) in zip(HOJA_DE, HOJAS):
        cs = lista(hoja, f() if f else [], cod)
        fs = C.filas_de_numerales(base.wb[hoja], titulos)
        propios = [i for i in titulos if i.split('.')[0] == num]
        bs = [{'id': i, 'titulo': titulos[i], **({'filaIni': fs[i][0], 'filaFin': fs[i][1]} if i in fs else {})} for i in sorted(propios, key=C.orden)]
        anexos['hojas'].append({'codigo': cod, 'hoja': hoja, 'titulo': titulo, 'bloques': bs, 'campos': cs, 'tablas': []})

    def escribir(nombre, datos):
        (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    escribir('campos.json', campos)
    escribir('secciones.json', secciones)
    escribir('anexos.json', anexos)
    print(f'campos.json: {len(campos)} campos de la hoja principal')
    for h in anexos['hojas']:
        print(f'  {h["codigo"]} {h["hoja"]}: {len(h["campos"])} campos; filas de {[b["id"] for b in h["bloques"] if "filaIni" in b]}')
    print(f'total: {len(campos) + sum(len(h["campos"]) for h in anexos["hojas"])}; secciones {len(secciones)}')


if __name__ == '__main__':
    main()
