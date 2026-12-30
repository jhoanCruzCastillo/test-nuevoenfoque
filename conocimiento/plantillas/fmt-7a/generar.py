"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la única hoja
  secciones.json  numerales del formato (0, A, B y 1 a 12.2) y sus filas
  anexos.json     vacío: el formato no tiene hojas anexas
  mapa.json       celdas de la base que llena la generación automática desde la ficha técnica (backend/formato7a.mjs)
  instructivo/    las indicaciones de cada numeral, un archivo por numeral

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


G = _modulo('generar_5a_para_7a', SALIDA.parent / 'fmt-5a' / 'generar.py')
B = _modulo('preparar_7a', SALIDA / 'preparar_base.py')
C, uno, fila, cuadro, FUENTES, X = G.C, G.uno, G.fila, G.cuadro, G.FUENTES, G.X
F, c = B.F, B.c
LUGAR = ('departamento', 'provincia', 'distrito', 'localidad')
ORGANO = ('nivel de gobierno', 'entidad', 'nombre', 'responsable (persona)')
OTROS = ('gestión del proyecto', 'expediente técnico', 'supervisión', 'liquidación')
MODOS = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – asociación público privada', 'Administración indirecta – obras por impuestos',
         'Administración indirecta – núcleo ejecutor']
DOCUMENTOS = ['Ficha técnica simplificada', 'Ficha técnica estándar', 'Ficha técnica (de baja y mediana complejidad)', 'Perfil']
CRITERIOS = ['Valor Actual Neto (VAN)', 'Tasa Interna de Retorno (TIR)', 'Valor Anual Equivalente (VAE)', 'Valor Actual de los Costos (VAC)', 'Costo Anual Equivalente (CAE)', 'Costo por capacidad de producción',
             'Costo por beneficiario directo']
PELIGROS = ['Sismos', 'Tsunamis', 'Heladas', 'Friajes', 'Erupciones volcánicas', 'Sequías', 'Granizadas', 'Lluvias intensas', 'Avalanchas', 'Flujos de lodo (huaycos)', 'Deslizamientos', 'Inundaciones', 'Vientos fuertes',
            'Otros peligros', 'Otros riesgos relacionados con el cambio climático']
ALTERNATIVAS = ['Alternativa 1 (recomendada)', 'Alternativa 2', 'Alternativa 3']


def inicio():
    out = [uno('0', c('C11'), 'Nombre del proyecto de inversión'), uno('0', c('I13'), 'Código del proyecto de inversión (lo asigna el aplicativo del MEF)'),
           uno('0', c('E17'), '¿El proyecto pertenece a un programa de inversión? NO', 't', X), uno('0', c('E18'), '¿El proyecto pertenece a un programa de inversión? SÍ', 't', X), uno('0', c('E20'), 'Código del programa de inversión')]
    out += [uno('A', c(f'E{r}'), n) for r, n in ((25, 'Función'), (27, 'División funcional'), (29, 'Grupo funcional'), (31, 'Sector responsable'))]
    for k, b in enumerate(B.BLOQUE):
        s, i = f'Servicio {k + 1}', f'Indicador de brecha {k + 1}'
        out += [uno('A', f'F{b}', f'{s}: servicio público con brecha'), uno('A', f'G{b + 2}', f'{i}: nombre'), uno('A', f'G{b + 4}', f'{i}: unidad de medida'), uno('A', f'I{b + 4}', f'{i}: espacio geográfico de la UP'),
                uno('A', f'K{b + 4}', f'{i}: año', 'n'), uno('A', f'M{b + 4}', f'{i}: valor', 'n'), uno('A', f'G{b + 6}', f'{i}: contribución al cierre de la brecha (valor)', 'n')]
    out.append(uno('A', c('F43'), 'Tipología de proyecto'))
    for de, nombre in (('OPMI', 'Oficina de Programación Multianual de Inversiones (OPMI)'), ('UF', 'Unidad Formuladora (UF)'), ('UEI', 'Unidad Ejecutora de Inversiones (UEI)')):
        out += [uno('B', f'G{r}', f'{nombre}: {n}') for r, n in zip(B.ORGANOS[de], ORGANO)]
    return [*out, uno('B', c('G71'), 'Unidad Ejecutora Presupuestal (UEP): nombre')]


def identificacion():
    out = [uno('1.1', f'I{r}', f'Código de la unidad productora {k + 1}') for k, r in enumerate(B.CODIGOS)] + [uno('1.2', f'I{r}', f'Nombre de la unidad productora {k + 1}') for k, r in enumerate(B.NOMBRES_UP)]
    out += [uno('1.3', c('D84'), 'Naturaleza de intervención'), uno('1.4', c('D86'), 'Servicio a intervenir')]
    for k, x in enumerate(B.LUGARES):
        out += [uno('1.5', f'{x}{F(90) + j}', f'Localización {k + 1} de la unidad productora: {n}') for j, n in enumerate((*LUGAR, 'coordenada UTM'))]
    out.append(uno('1.6', B.NACIONAL, 'Ámbito de influencia nacional', 't', X))
    for g, a in enumerate(B.AMBITO):
        for k, x in enumerate(B.LUGARES):
            out += [uno('1.6', f'{x}{a + j}', f'Ámbito de influencia {g * 10 + k + 1}: {n}') for j, n in enumerate(LUGAR)]
    out += [uno('2.1', c('C127'), 'Descripción del objetivo central del proyecto'), uno('2.1', c('H130'), 'Objetivo central: nombre del indicador'), uno('2.1', c('H131'), 'Objetivo central: unidad de medida del indicador'),
            uno('2.1', c('H132'), 'Objetivo central: meta', 'n'), uno('2.1', c('H133'), 'Objetivo central: fuente de información'),
            uno('2.2', c('F137'), 'Denominación de los beneficiarios directos'), uno('2.2', c('F138'), 'Unidad de medida de los beneficiarios directos'),
            uno('2.2', c('F139'), 'Beneficiarios en el último año del horizonte de evaluación', 'n'), uno('2.2', c('F140'), 'Sumatoria de beneficiarios de todo el horizonte de evaluación', 'n')]
    out += [uno('3', f'E{r}', f'{n}: descripción') for r, n in zip(B.ALT, ALTERNATIVAS)]
    out += cuadro('4', B.CAP, 'Capacidad de producción', 'C D E F G', ('Servicio', 'Unidad de medida', 'Capacidad actual', 'Capacidad optimizada', 'Capacidad con proyecto'), 'ttnnn')
    out.append(uno('4', c('D164'), 'Horizonte de evaluación en años', 'n'))
    return out + cuadro('4', B.BRE, 'Balance oferta demanda', ' '.join(['C', 'D', *B.ANIOS]), ('Servicio con brecha', 'Unidad de medida', *(f'Año {k + 1}' for k in range(len(B.ANIOS)))), 'tt' + 'n' * len(B.ANIOS))


def costos():
    fechas = ('Expediente técnico: fecha de inicio', 'Expediente técnico: fecha de término', 'Ejecución física: fecha de inicio', 'Ejecución física: fecha de término')
    medidas = ('Unidad física: unidad de medida', 'Unidad física: cantidad', 'Dimensión física: unidad de medida', 'Dimensión física: cantidad', 'Costo a precio de mercado (S/)')
    out = cuadro('5.1', B.ACC, 'Acción', 'B C D E F G H I J K L M N', ('Producto o componente', 'Acción', 'Activo que define capacidad', 'Tipo de factor productivo', *medidas, *fechas), 'tttttntnnffff')
    for r, n in zip(B.OTRAS, B.FACTORES):
        out += fila('5.1', r, f'Otras acciones de {n.lower()}', 'F G H I J K L M N', (*medidas, *fechas), 'tntnnffff')
    out += [uno('5.2', f'D{r}', f'Otros costos: {n} (S/)', 'n') for r, n in zip(B.OTROS, OTROS)] + [uno('5.2', B.CONCURRENTE, 'Control concurrente (S/)', 'n')]
    out += [uno('5.3', c('E208'), 'Fecha prevista de inicio de ejecución', 'f'), uno('5.3', c('E209'), 'Tipo de periodo'), uno('5.3', c('E210'), 'Número de periodos', 'n')]
    per, cols = [f'Periodo {k + 1}' for k in range(len(B.PERIODOS))], ' '.join(B.PERIODOS)
    for filas, nombres in ((B.FIN_FACTOR, [x.lower() for x in B.FACTORES]), (B.FIN_OTROS, OTROS)):
        for r, n in zip(filas, nombres):
            out += fila('5.3', r, f'Cronograma de inversión: {n} (S/)', cols, per, 'n' * len(per))
    out += [uno('5.4', c('D236'), '¿El proyecto tiene aporte de los beneficiarios? SÍ', 't', X), uno('5.4', c('D238'), '¿El proyecto tiene aporte de los beneficiarios? NO', 't', X), uno('5.4', c('H236'), 'Aporte de los beneficiarios (S/)', 'n')]
    for r, n in zip(B.METAS, B.FACTORES):
        out += fila('5.5', r, f'Metas físicas: {n.lower()}', f'D {cols}', ('Unidad de medida representativa', *per), 't' + 'n' * len(per))
    out += fila('5.6', F(258), 'Costo de inversión a precios de mercado (S/)', 'F G', ALTERNATIVAS[1:], 'nn') + fila('5.6', F(259), 'Costo de inversión a precios sociales (S/)', 'E F G', ALTERNATIVAS, 'nnn')
    out += [uno('6', B.INICIO_OP, 'Fecha prevista de inicio de operaciones', 'f'), uno('6', c('E265'), 'Horizonte de funcionamiento (años)', 'n')]
    for r, n in zip(B.OYM, ('Sin proyecto: operación', 'Sin proyecto: mantenimiento', 'Con proyecto: operación', 'Con proyecto: mantenimiento')):
        out += fila('6', r, f'{n} (S/)', ' '.join(B.ANIOS), [f'Año {k + 1}' for k in range(len(B.ANIOS))], 'n' * len(B.ANIOS))
    for r, n in zip(B.CRIT, CRITERIOS):
        out += fila('7', r, n, 'E F G', ALTERNATIVAS, 'nnn')
    return out


def cierre():
    out = [uno('8.1', c('C293'), 'Análisis de sostenibilidad')]
    for r, n in zip(B.PEL, PELIGROS):
        out += fila('8.2', r, f'Peligro: {n}', 'E F', ('Nivel', 'Medida de reducción de riesgo'))
    out += [uno('8.3', c('H317'), 'Costo de inversión de las medidas de reducción de riesgos (S/)', 'n'), uno('8.4', c('H319'), 'Unidad Ejecutora Presupuestal que financiará la operación y mantenimiento'),
            uno('8.5', c('H321'), 'Organización privada que financiará la operación y mantenimiento')]
    for sec, filas, nombres, que in (('9', B.MOD, MODOS, 'Modalidad de ejecución'), ('10', B.FTE, FUENTES, 'Fuente de financiamiento')):
        out += [uno(sec, f'G{r}', f'{que}: {n}', 't', X) for r, n in zip(filas, nombres)]
    for r, n in zip(B.DOC, DOCUMENTOS):
        out += [uno('11', f'E{r}', f'Documento técnico: {n}', 't', X), *fila('11', r, f'Documento técnico: {n}', 'F H I', ('Persona natural o jurídica que lo elaboró', 'DNI/RUC', 'Número de contrato'))]
    return out + [uno('12.1', c('D361'), 'Resultado: VIABLE', 't', X), uno('12.1', c('D363'), 'Resultado: NO VIABLE', 't', X), uno('12.2', c('C367'), 'Principales argumentos que sustentan el resultado')]


campos_de = lambda: inicio() + identificacion() + costos() + cierre()

# Primera fila de cada numeral en el formato oficial.
INICIO = {'0': 9, 'A': 23, 'B': 47, '1': 73, '1.1': 77, '1.2': 81, '1.3': 84, '1.4': 86, '1.5': 88, '1.6': 104, '2': 122, '2.1': 124, '2.2': 135, '3': 142, '4': 150, '5': 172, '5.1': 175, '5.2': 192, '5.3': 206, '5.4': 233,
          '5.5': 240, '5.6': 255, '6': 262, '7': 275, '8': 289, '8.1': 291, '8.2': 298, '8.3': 317, '8.4': 319, '8.5': 321, '9': 324, '10': 339, '11': 348, '12': 357, '12.1': 359, '12.2': 365}
FIN = F(384)


def mapa():
    """Las celdas de la base por su nombre: así la generación no repite números de fila."""
    una = {k: c(v) for k, v in dict(nombre='C11', programaNo='E17', programaSi='E18', programaCodigo='E20', funcion='E25', division='E27', grupo='E29', sector='E31', tipologia='F43', naturaleza='D84', objeto='D86', nacional='D106', objetivo='C127', indicador='H130',
                                    indicadorUm='H131', meta='H132', fuenteMeta='H133', beneficiarios='F137', beneficiariosUm='F138', beneficiariosUltimo='F139', beneficiariosSuma='F140', horizonte='D164', inicioEjecucion='E208',
                                    tipoPeriodo='E209', periodos='E210', aporteSi='D236', aporteNo='D238', aporte='H236', inicioOperacion='E264', funcionamiento='E265', sostenibilidad='C293', costoRiesgos='H317', uep='H319',
                                    privada='H321', argumentos='C367').items()} | {'concurrente': B.CONCURRENTE}
    return {'hoja': B.P, 'una': una, 'servicios': [dict(servicio=f'F{b}', indicador=f'G{b + 2}', um=f'G{b + 4}', espacio=f'I{b + 4}', anio=f'K{b + 4}', valor=f'M{b + 4}', contribucion=f'G{b + 6}') for b in B.BLOQUE],
            'uf': [f'G{r}' for r in B.ORGANOS['UF']], 'opmi': [f'G{r}' for r in B.ORGANOS['OPMI']], 'uei': [f'G{r}' for r in B.ORGANOS['UEI']], 'uep': c('G71'), 'viable': c('D361'), 'upCodigo': [f'I{r}' for r in B.CODIGOS], 'upNombre': [f'I{r}' for r in B.NOMBRES_UP],
            'localizacion': [[f'{x}{F(90) + j}' for j in range(5)] for x in B.LUGARES], 'ambito': [[f'{x}{a + j}' for j in range(4)] for a in B.AMBITO for x in B.LUGARES],
            'alternativas': [f'E{r}' for r in B.ALT], 'capacidad': B.CAP, 'brecha': B.BRE, 'anios': B.ANIOS, 'acciones': B.ACC, 'otras': dict(zip(B.FACTORES, B.OTRAS)), 'otrosCostos': [f'D{r}' for r in B.OTROS],
            'periodosCol': B.PERIODOS, 'cronograma': dict(zip(B.FACTORES, B.FIN_FACTOR)), 'cronogramaOtros': B.FIN_OTROS, 'metas': dict(zip(B.FACTORES, B.METAS)),
            'mercado': [None, c('F258'), c('G258')], 'social': [c('E259'), c('F259'), c('G259')], 'oym': B.OYM, 'criterios': B.CRIT, 'peligros': dict(zip(PELIGROS, B.PEL)),
            'modalidad': [f'G{r}' for r in B.MOD], 'fuente': [f'G{r}' for r in B.FTE], 'documento': B.DOC, 'factores': B.FACTORES}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = C.Base(SALIDA / 'base.xlsx')
    ws = base.wb[B.P]
    texto = (SALIDA / 'indicaciones.md').read_text(encoding='utf-8')
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    trozos = re.findall(r'^# ([AB0-9]\d?(?:\.\d)?) (.+)\n([\s\S]*?)(?=^# |\Z)', texto, re.M)
    ids = [t[0] for t in trozos]
    assert ids == list(INICIO), set(ids) ^ set(INICIO)
    secs = []
    for i, (nid, titulo, cuerpo) in enumerate(trozos):
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{cuerpo.strip()}\n', encoding='utf-8', newline='\n')
        sig = next((x for x in ids[i + 1:] if not x.startswith(nid + '.')), None)  # un numeral contiene a sus subnumerales
        secs.append({'id': nid, 'titulo': titulo, 'padre': C.padre_de(nid, set(ids)), 'archivo': archivo, 'caracteres': len(cuerpo.strip()), 'filaIni': F(INICIO[nid]), 'filaFin': F(INICIO[sig]) - 1 if sig else FIN})
    filas_de = {s['id']: (s['filaIni'], s['filaFin']) for s in secs}
    campos = sorted((C.campo(base, ws, *d) for d in campos_de()), key=lambda x: (x['fila'], x['col']))
    vis = [(x['seccion'], x['etiqueta'], x['columna']) for x in campos]
    assert len(set(vis)) == len(vis), [v for v in vis if vis.count(v) > 1][:5]
    for x in campos:
        a, b = filas_de[x['seccion']]
        assert a <= x['fila'] <= b, ('campo fuera de su numeral', x['id'], x['seccion'], a, b)
    debe = {x['celda'] for x in campos}
    faltan = G.libres_de(ws) ^ debe
    assert faltan <= set(B.EDITABLES[B.P]), ('celdas de ingreso sin campo', sorted(faltan)[:20])
    for x in campos:  # la TIR se muestra en % y se guarda como fracción
        if x['fila'] == B.CRIT[1]:
            x['validacion']['porcentaje'] = True
    for nombre, datos in (('campos.json', campos), ('secciones.json', secs), ('anexos.json', {'catalogos': {}, 'hojas': []}), ('mapa.json', mapa())):
        (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(f'campos: {len(campos)}; secciones {len(secs)}')


if __name__ == '__main__':
    main()
