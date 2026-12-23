"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y del instructivo oficial:

  campos.json     campos de la hoja principal («Datos Generales», sección 1)
  anexos.json     campos de las demás hojas, con los numerales oficiales del formato como secciones
  secciones.json  numerales del instructivo (y sus partes: las de costos, una por alternativa)
  instructivo/    el texto del instructivo, un archivo por numeral

Uso:  python -I generar.py
"""
import json
import re
import site
import sys
import warnings
from pathlib import Path

sys.path.append(site.getusersitepackages())  # openpyxl instalado para el usuario (python -I no lo agrega solo)
warnings.filterwarnings('ignore')
import openpyxl  # noqa: E402
from openpyxl.utils import column_index_from_string, get_column_letter  # noqa: E402
from openpyxl.utils.cell import coordinate_from_string, range_boundaries  # noqa: E402

SALIDA = Path(__file__).resolve().parent
XLSX = SALIDA / 'base.xlsx'
INSTRUCTIVO = SALIDA.parents[1] / 'texto' / '2_INSTRUCTIVO_FTE_CIAI_MIDIS.txt'
PRINCIPAL = 'Datos Generales'

# Tipos: t texto · n número · p porcentaje (la celda guarda la fracción) · f fecha · u ubigeo. Las listas salen de la base.


def tabla(sec, tramos, cols, rotulo=None):
    """Una fila de campos por fila del formato. `cols`: 'E' → ('Columna', tipo). `rotulo(k, fila)` nombra la fila
    (None: sin rótulo, la plataforma le pone «fila k de N»)."""
    out, k = [], 0
    for a, b in tramos:
        for f in range(a, b + 1):
            k += 1
            for c, (nombre, tipo) in cols.items():
                out.append((f'{c}{f}', sec, rotulo(k, f) if rotulo else '', nombre, tipo))
    return out


def filas(sec, nombres, cols):
    """Filas con rótulo propio: {fila: rótulo} × columnas."""
    return [(f'{c}{f}', sec, r, nombre, tipo) for f, r in nombres.items() for c, (nombre, tipo) in cols.items()]


def desde(fila, *nombres):
    return {fila + k: n for k, n in enumerate(nombres)}


PELIGROS = ['Inundaciones', 'Movimientos en masa', 'Lluvias intensas', 'Helada', 'Nevadas', 'Friaje', 'Sismos', 'Sequías', 'Vulcanismo',
            'Tsunamis', 'Incendios forestales', 'Erosión', 'Vientos fuertes', 'Incendios urbanos', 'Radiación solar', 'Otros']
AMBIENTES = ['Sala de cuidado diurno', 'Sala de usos múltiples', 'Ambiente de recreación activa', 'Ambiente de servicios generales',
             'Ambiente de preparación y expendio de alimentos (cocina)', 'Almacén', 'Cerco perimétrico', 'Muro de contención']
MOB_SALA, MOB_COCINA = 'Mobiliario de sala de cuidado diurno', 'Mobiliario del ambiente de preparación y expendio de alimentos (cocina)'
EQUIPO = 'Equipo del ambiente de preparación y expendio de alimentos (cocina)'
OTROS_AMB = 'Otros ambientes complementarios'
ACTORES = ['Madre cuidadora', 'Madre guía', 'Guía de familia', 'Socia de cocina', 'Repartidor', 'Apoyo de limpieza y vigilancia']
EQUIPO_PNCM = ['Acompañantes técnicos (AT)', 'Especialistas integrales', 'Especialistas en nutrición']
SERVICIOS = ['Agua y alcantarillado', 'Energía eléctrica', 'Internet', 'Seguridad', 'Mantenimiento']
UBIGEO = ('Ubigeo del distrito', 'u')
TRI = 'I J K L M N O P'.split()


# ---------------------------------------------------------------- Sección 1 (hoja principal)
def generales():
    out = []
    for sec, quien, a in (('1.01.A', 'Unidad Formuladora (UF)', 8), ('1.01.B', 'Unidad Ejecutora de Inversiones (UEI)', 18)):
        nombre = 'UF' if a == 8 else 'UEI'
        for k, r in enumerate(('nivel de gobierno', 'entidad', f'nombre de la {nombre}', f'responsable de la {nombre}')):
            out.append((f'H{a + 2 * k}', sec, f'{quien}: {r}', '', 't'))
    return out + [
        ('B44', '1.03', 'Naturaleza de intervención', '', 't'),
        ('R53', '1.04', 'Año al que corresponde el valor del indicador de brecha', '', 'n'),
        ('T53', '1.04', 'Valor del indicador de brecha en el espacio geográfico (% de CIAI en condición inadecuada)', '', 'p'),
        ('M55', '1.04', 'Contribución al cierre de brecha (número de CIAI)', '', 'n'),
    ]


# ---------------------------------------------------------------- Módulo 2: identificación
def territorio():
    out = []
    for sec, a, que in (('2.01', 7, 'Área de estudio'), ('2.02', 18, 'Área de influencia')):
        out += tabla(sec, [(a, a + 4)], {'C': UBIGEO, 'S': ('Localidad o centro poblado', 't')}, lambda k, f, q=que: f'{q}: ubicación {k}')
    out.append(('G33', '2.03', 'Fuente de información de los mapas de macro y microlocalización', '', 't'))
    out += [('B42', '2.04.A', 'Altitud del distrito (m s. n. m.)', '', 'n'), ('E42', '2.04.A', 'Temperatura media anual del distrito', '', 't'),
            ('I42', '2.04.A', 'Humedad del distrito (%)', '', 'p'), ('L42', '2.04.A', 'Precipitación media anual del distrito', '', 't'),
            ('O42', '2.04.A', 'Coordenadas geográficas del distrito en decimales (latitud, longitud)', '', 't'),
            ('E43', '2.04.A', 'Fuente de los datos generales del distrito', '', 't'),
            ('B47', '2.04.B', 'Accesibilidad al distrito', '', 't'), ('B49', '2.04.B', 'Condiciones de pobreza del distrito', '', 't'),
            ('B51', '2.04.B', 'Principales características sociales y económicas del distrito', '', 't')]
    out += filas('2.04.C', desde(55, 'Agua por red pública dentro de la vivienda', 'Desagüe por red pública dentro de la vivienda',
                                 'Alumbrado eléctrico por red pública', 'Servicio de internet'),
                 {'H': ('Porcentaje de viviendas con acceso', 'p'), 'L': ('Año de la información', 'n'), 'O': ('Fuente de información', 't')})
    return out + filas('2.05', desde(66, *PELIGROS), {
        'G': ('¿Hay antecedentes de ocurrencia? (Sí/No)', 't'), 'H': ('Características (intensidad, frecuencia, área de impacto)', 't'),
        'O': ('¿Hay información de cambios futuros o nuevos peligros? (Sí/No)', 't'), 'P': ('Características de los cambios o los nuevos peligros', 't')})


def unidad():
    out = [('C9', '3.01', 'Nombre del CIAI (unidad productora)', '', 't'), ('D14', '3.02', 'Código del CIAI (Local ID)', '', 't'),
           ('C20', '3.03', 'CIAI: ubigeo del distrito', '', 'u'), ('L20', '3.03', 'CIAI: localidad o centro poblado', '', 't'),
           ('N20', '3.03', 'CIAI: coordenadas geográficas en decimales (latitud, longitud)', '', 't')]
    out += filas('3.04', desde(28, 'Aprendizaje infantil: cuidado y juego', 'Cuidado de la salud infantil en el CIAI', 'Atención alimentaria y nutricional',
                               'Fortalecimiento de prácticas de cuidado saludable y aprendizaje en la familia usuaria'), {'I': ('Situación actual del proceso', 't')})
    out += filas('3.05', desde(41, *AMBIENTES, MOB_SALA, MOB_COCINA, EQUIPO), {
        'G': ('Norma técnica del PNCM', 't'), 'I': ('¿Cumple con los estándares? (Sí/No)', 't'), 'J': ('Estado situacional', 't')})
    pregunta = {60: '¿Está alejado de agentes contaminantes o peligros que no puedan ser mitigados?',
                62: '¿Está a no menos de 50 metros de estaciones de expendio de combustible?', 64: '¿Está a no menos de 25 metros de una línea de alta tensión eléctrica?',
                66: '¿Es COLINDANTE con hospitales, centros médicos o similares (I-3, I-4, II o III)?', 68: '¿Las salas se ubican en el primer piso?',
                70: '¿Las puertas dan DIRECTAMENTE a una vía de alto tránsito vehicular?', 74: '¿Cuenta con conexión a una red pública de agua?',
                76: '¿Cuenta con conexión a una red pública de alcantarillado?', 78: '¿Cuenta con conexión a la red pública de energía eléctrica?'}
    out += [(f'I{f}', '3.06.A', f'CIAI hoy: {q} (Sí/No)', '', 't') for f, q in pregunta.items()]
    out += [('G83', '3.06.B', 'Hoy: titularidad del local donde funciona el CIAI', '', 't'), ('G85', '3.06.B', 'Hoy: saneamiento físico legal o arreglo institucional', '', 't')]
    costo = {'F': ('Cantidad', 'n'), 'G': ('Costo anual por unidad (S/)', 'n')}
    out += filas('3.07.A', {**desde(95, *ACTORES), **desde(102, *EQUIPO_PNCM)}, costo)
    out.append(('I94', '3.07.A', 'Descripción de las prácticas de operación, en la situación sin proyecto', '', 't'))
    out += filas('3.07.B', desde(111, *SERVICIOS), costo)
    out.append(('I110', '3.07.B', 'Descripción de las condiciones del mantenimiento y los servicios, en la situación sin proyecto', '', 't'))
    out += [(f'{c}121', '3.08', 'Niñas y niños atendidos en el CIAI', f'Año -{5 - k} (hace {5 - k} año{"s" if k < 4 else ""})', 'n') for k, c in enumerate('FGHIJ')]
    return out + filas('3.09', desde(128, *PELIGROS), {
        'G': ('Nivel de exposición del CIAI (Bajo/Medio/Alto)', 't'), 'H': ('Nivel de fragilidad del CIAI (Bajo/Medio/Alto)', 't'),
        'I': ('¿Tiene plan de contingencia? (Sí/No)', 't')})


def involucrados():
    pob = desde(8, 'Población total del área de influencia (personas)', 'Población de referencia (niños de 6 a 36 meses)', 'Población demandante potencial (cumple la focalización del PNCM)',
                'Población demandante efectiva', 'Población objetivo (meta de atención del CIAI)')
    out = [(f'I{f}', '4.01', r, '', 'n') for f, r in pob.items()]
    out += [('I13', '4.01', 'Tasa de crecimiento de la población del área de influencia', '', 'p'),
            ('J8', '4.01', 'Población total: distrito, año y fuente del dato', '', 't')]
    car = desde(22, 'Edad: de 6 a 12 meses', 'Edad: de 13 a 24 meses', 'Edad: de 25 a 36 meses', 'Género (total de niños y de niñas)', 'Con desnutrición', 'Con anemia',
                'Acceden al Servicio de Cuidado Diurno en el CIAI', 'Acceden al servicio alimentario en el CIAI', 'Con adecuado nivel de desarrollo cognitivo',
                'Cumplen con su control CRED')
    out += filas('4.02', car, {'G': ('Número de niños', 'n'), 'H': ('Número de niñas', 'n'), 'J': ('Fuente', 't')})
    return out + tabla('4.03', [(38, 44)], {
        'B': ('Grupo involucrado', 't'), 'D': ('Posición', 't'), 'E': ('Situación negativa percibida', 't'), 'H': ('Intereses o expectativas', 't'),
        'K': ('Estrategias del proyecto', 't'), 'N': ('Acuerdos y compromisos', 't')}, lambda k, f: f'Involucrado {k}')


def problema():
    comp = ['infraestructura', 'equipos', 'mobiliario', 'recursos humanos']
    out = [('B12', '5.01.A', 'Causa directa 1 (infraestructura, equipos y mobiliario)', '', 't'), ('B15', '5.01.A', 'Causa directa 2 (capacidades)', '', 't')]
    out += [(f'F{12 + k}', '5.01.A', f'Causa indirecta {k + 1}: {c}', '', 't') for k, c in enumerate(comp)]
    out += [(f'J{12 + k}', '5.01.A', f'Evidencia de la causa indirecta {k + 1}: {c}', '', 't') for k, c in enumerate(comp)]
    out += [('J19', '5.01.B', 'Evidencia del efecto directo 1 e indirecto 1 (aprendizaje y desarrollo cognitivo)', '', 't'),
            ('J22', '5.01.B', 'Evidencia de los efectos directos 2 y 3 e indirecto 2 (alimentación, hierro y control CRED)', '', 't')]
    acc = {40: 'Componente 1 (infraestructura): acción 1', 41: 'Componente 1 (infraestructura): acción 2', 42: 'Componente 1 (infraestructura): acción 3',
           43: 'Componente 1 (infraestructura): acción 4', 44: 'Componente 2 (equipos): acción', 45: 'Componente 3 (mobiliario): acción',
           46: 'Componente 4 (capacidades): acción 1', 47: 'Componente 4 (capacidades): acción 2'}
    return out + [(f'G{f}', '5.02', r, '', 't') for f, r in acc.items()]


# ---------------------------------------------------------------- Módulo 3: formulación
def horizonte():
    out = [('K8', '6.01', 'Fecha prevista para declarar la viabilidad del proyecto', '', 'f')]
    for f, r in ((10, 'Contratación para elaborar el expediente técnico'), (12, 'Elaboración y aprobación del expediente técnico'),
                 (14, 'Contratación para la ejecución física'), (16, 'Ejecución física del proyecto')):
        out += [(f'I{f}', '6.01', r, 'Fecha de inicio', 'f'), (f'K{f}', '6.01', r, 'Fecha de finalización', 'f')]
    return out + [('I18', '6.01', 'Inicio de la fase de Funcionamiento', 'Fecha de inicio', 'f')]


def brecha():
    out = [('B39', '7.04', 'Condición para optimizar la oferta', '', 't'), ('G39', '7.04', 'Capacidad actual del CIAI (niñas y niños)', '', 'n')]
    out += tabla('7.04', [(39, 42)], {'H': ('Factor de producción a optimizar', 't'), 'J': ('Acción para optimizar la oferta actual', 't')}, lambda k, f: f'Optimización {k}')
    return out + [('N39', '7.04', 'Capacidad optimizada del CIAI (niñas y niños)', '', 'n')]


def tecnico():
    cond = {'G25': 'alejado de agentes contaminantes o peligros no mitigables', 'G27': 'a no menos de 50 m de estaciones de combustible',
            'G29': 'a no menos de 25 m de una línea de alta tensión', 'G31': 'no colinda con hospitales o centros médicos', 'N25': 'puertas que no dan a una vía de alto tránsito',
            'N27': 'conexión a red pública de agua', 'N29': 'conexión a red pública de alcantarillado', 'N31': 'conexión a la red pública de energía eléctrica'}
    out = [(c, '8.02.A', f'Con proyecto: {r} (Cumple/No Cumple)', '', 't') for c, r in cond.items()]
    out += [('G37', '8.02.B', 'Para la ejecución: titularidad del local', '', 't'),
            ('G39', '8.02.B', 'Para la ejecución: saneamiento físico legal o arreglo institucional previsto', '', 't'),
            ('G64', '8.03', 'Descripción de los otros ambientes complementarios', '', 't')]
    act = desde(56, *AMBIENTES, OTROS_AMB, EQUIPO, MOB_SALA, MOB_COCINA, 'Recursos humanos (capacitación de actores comunales)')
    out += filas('8.03', act, {'L': ('¿Se incluye en el proyecto?', 't'), 'M': ('Normativa aplicable', 't')})
    out += [(f'G{76 + k}', '8.04', f'Medidas de reducción del riesgo de desastres: {p}', '', 't') for k, p in enumerate(PELIGROS)]
    out += [(f'H{97 + n}', '8.05', f'Alternativa {n}: descripción de la tecnología', '', 't') for n in (1, 2, 3)]
    meta = desde(110, *AMBIENTES, OTROS_AMB)
    unidad_ = {116: 'ml', 117: 'ml o m3', 118: 'en su unidad'}
    for f, r in meta.items():
        out += [(f'B{f}', '8.06.A', r, 'Acción sobre el activo', 't'), (f'L{f}', '8.06.A', r, 'Unidad física: cantidad', 'n'),
                (f'N{f}', '8.06.A', r, f'Dimensión física: cantidad total ({unidad_.get(f, "m2")})', 'n')]
    out.append(('M118', '8.06.A', OTROS_AMB, 'Dimensión física: unidad de medida', 't'))
    for sec, f, r, que in (('8.06.B', 124, EQUIPO, 'Número de equipos'), ('8.06.C', 131, MOB_SALA, 'Número de mobiliario'), ('8.06.C', 132, MOB_COCINA, 'Número de mobiliario'),
                           ('8.06.D', 138, 'Recursos humanos', 'Número de eventos de capacitación')):
        out += [(f'B{f}', sec, r, 'Acción sobre el activo', 't'), (f'L{f}', sec, r, que, 'n')]
    return out


COMPONENTES = {135: 'Componente 1: infraestructura', 137: 'Componente 2: equipos', 139: 'Componente 3: mobiliario', 141: 'Componente 4: recursos humanos',
               143: 'Medidas de reducción del riesgo y mitigación ambiental'}
INDIRECTOS = ['Gestión del proyecto', 'Expediente técnico o documento equivalente', 'Supervisión', 'Liquidación', 'Gastos generales']


def costos(n):
    """Las tres hojas de costos son iguales: una por alternativa."""
    s = lambda sub: f'{sub[:4]}.A{n}{sub[4:]}'
    soles = lambda r: (r, 'n')

    def f():
        out = [(f'N{11 + k}', s('9.01.1'), r, f'Costo unitario (S/ por {u})', 'n')
               for k, (r, u) in enumerate(zip([*AMBIENTES, OTROS_AMB], [*['m2'] * 6, 'ml', 'ml o m3', 'unidad de medida']))]
        out += [(f'M{c}', s('9.01.1'), r, 'Costo total (S/)', 'n') for c, r in ((25, EQUIPO), (32, MOB_SALA), (33, MOB_COCINA), (40, 'Recursos humanos (capacitación)'))]
        out += filas(s('9.01.2'), {47 + k: f'Medida frente a: {p}' for k, p in enumerate(PELIGROS)}, {
            'J': ('Unidad de medida', 't'), 'L': ('Cantidad', 'n'), 'M': soles('Costo unitario (S/)'), 'N': soles('Costo total (S/)')})
        out += [(f'E{70 + k}', s('9.01.3'), r, 'Costo a precios de mercado (S/)', 'n') for k, r in enumerate(INDIRECTOS)]
        out += tabla(s('9.02'), [(86, 93)], {'B': ('Activo que se repone', 't'), 'D': ('Unidad de medida', 't'), 'E': ('Cantidad', 'n'),
                                             **{c: (f'Año {k + 1} (S/)', 'n') for k, c in enumerate('FGHIJKLMNO')}}, lambda k, r: f'Reinversión {k}')
        out += filas(s('9.03'), {**desde(105, *ACTORES), **desde(112, *EQUIPO_PNCM), **desde(117, *SERVICIOS)}, {
            'N': ('Con proyecto: cantidad', 'n'), 'O': ('Con proyecto: costo anual por unidad (S/)', 'n')})
        out += [(f'{c}{r}', s('9.04'), nombre, f'Trimestre {k + 1} (S/)', 'n') for r, nombre in COMPONENTES.items() for k, c in enumerate(TRI)]
        out += [(f'{c}{148 + j}', s('9.04'), nombre, f'Trimestre {k + 1} (S/)', 'n') for j, nombre in enumerate(INDIRECTOS) for k, c in enumerate('DEFGHIJK')]
        return out + [('L156', s('9.04'), 'Control concurrente (hasta el 2 % del costo total de inversión)', 'Costo (S/)', 'n')]
    return f


# ---------------------------------------------------------------- Módulo 4: evaluación
def sostenibilidad():
    out = filas('11.01', desde(8, 'Órgano técnico responsable de la operación y mantenimiento', 'Disponibilidad oportuna de recursos para la operación y mantenimiento',
                               'Arreglos institucionales para la fase de Funcionamiento'), {'G': ('Descripción', 't'), 'M': ('Documento de opinión favorable del PNCM', 't')})
    riesgos = ['A. Saneamiento físico legal o arreglo institucional', 'B. Ubicación de activos de la UP', 'C. Impactos ambientales del proyecto', 'D. Organización y experiencia de la UEI',
               'E. Ejecución por núcleos ejecutores', 'F. Exposición a peligros', 'G. Ubicación en zonas arqueológicas o patrimonio cultural', 'H. Identificación de interferencias']
    return out + filas('11.02', desde(17, *riesgos), {'J': ('Probabilidad de ocurrencia', 't'), 'K': ('Impacto', 't')})


def gestion():
    out = []
    for sec, a, que in (('12.01.A', 10, 'Expediente técnico o estudio definitivo'), ('12.01.B', 20, 'Supervisión'), ('12.01.C', 30, 'Ejecución')):
        out += tabla(sec, [(a, a + 8)], {'B': ('Actividad', 't'), 'F': ('Fecha de inicio', 'f'), 'G': ('Fecha de fin', 'f'), 'H': ('Órgano responsable', 't'),
                                         **{c: (f'Trimestre {k + 1} (X)', 't') for k, c in enumerate('JKLMNOPQ')}}, lambda k, f, q=que: f'{q}: actividad {k}')
    out.append(('B44', '12.02', 'Modalidad (tipo) de ejecución', '', 't'))
    out += filas('12.03', desde(51, 'Saneamiento técnico legal o arreglo institucional', 'Factibilidad de servicios de agua, desagüe y electricidad',
                                'Certificado de parámetros urbanísticos', 'Licencia de construcción'), {'G': ('Marcar si corresponde (X)', 't'), 'H': ('Estado situacional', 't')})
    return out + [('B64', '12.05', 'Fuente de financiamiento', '', 't')]


def ambiental():
    cols = {'B': ('Impacto negativo', 't'), 'F': ('Medida de mitigación', 't'), 'I': ('Costo (S/)', 'n')}
    return tabla('13.01.A', [(9, 11)], cols, lambda k, f: f'Durante la ejecución {k}') + tabla('13.01.B', [(13, 15)], cols, lambda k, f: f'Durante el funcionamiento {k}')


def marco_logico():
    return [('H9', '14.01', 'Fin: valor meta del indicador (%)', '', 'n'), ('H11', '14.01', 'Propósito: valor meta del indicador (%)', '', 'n')]


def conclusiones():
    return [('B6', '15.01', 'Conclusiones y recomendaciones', '', 't')]


def anexos_():
    nombres = ['A. Resumen ejecutivo', 'B. Informe técnico de la situación actual de la unidad productora', 'C. Evidencias de talleres, reuniones y actividades',
               'D. Informe técnico de la propuesta de intervención', 'E. Opinión favorable del PNCM a la propuesta técnica', 'F. Detalle del costo de inversión de las alternativas',
               'G. Opinión favorable del PNCM para la sostenibilidad', 'H. Documento de saneamiento físico legal o arreglo institucional']
    return [(f'P{7 + k}', '17.01', f'¿Se presenta el anexo {n}? (Sí/No)', '', 't') for k, n in enumerate(nombres)]


ANEXOS = [
    ('TERR', 'Territorio', 'Sección 2: diagnóstico del territorio', territorio),
    ('UP', 'Unidad Productora', 'Sección 3: diagnóstico de la unidad productora (el CIAI)', unidad),
    ('INVO', 'Involucrados', 'Sección 4: población afectada e involucrados', involucrados),
    ('PROB', 'Problema-Objetivo', 'Sección 5: problema, objetivo y acciones', problema),
    ('HORI', 'Horizonte', 'Sección 6: horizonte de evaluación', horizonte),
    ('BREC', 'Brecha', 'Sección 7: análisis de mercado (demanda, oferta y brecha)', brecha),
    ('TECN', 'Análisis Técnico', 'Sección 8: análisis técnico', tecnico),
    *[(f'COS{n}', f'CostosAlt{n}', f'Sección 9: costos de la alternativa {n}', costos(n)) for n in (1, 2, 3)],
    *[(f'SOC{n}', f'Evaluación Social Alt{n}', f'Sección 10: evaluación social de la alternativa {n} (se calcula sola)', None) for n in (1, 2, 3)],
    ('SOST', 'Sostenibilidad', 'Sección 11: sostenibilidad y riesgos', sostenibilidad),
    ('GEST', 'Gestión', 'Sección 12: gestión del proyecto', gestion),
    ('AMBI', 'Impacto ambiental', 'Sección 13: impacto ambiental', ambiental),
    ('MML', 'Marco Lógico', 'Sección 14: marco lógico', marco_logico),
    ('CONC', 'Conclusiones', 'Sección 15: conclusiones y recomendaciones', conclusiones),
    ('ANEX', 'Anexos', 'Sección 17: anexos', anexos_),
]
# Celdas libres que no son campos: los recuadros de los mapas (se pega la imagen).
IMAGENES = {'Territorio': {'B28', 'B32'}}

# Numerales del formato con su texto en el instructivo: id, título, hoja (None = la principal), filas (solo la hoja
# principal) y patrón de su línea («1.01. Institucionalidad»: el índice y la imagen de la ficha lo escriben sin el punto final).
N = lambda nid, titulo, hoja='', f1=0, f2=0, pat=None: (nid, titulo, hoja, f1, f2, pat or (re.escape(nid) + r'\.\s+\S'))
NUMERALES = [
    N('1', 'Datos generales', None, 2, 55, r'MÓDULO 1: DATOS GENERALES'), N('1.01', 'Institucionalidad', None, 4, 24),
    N('1.02', 'Responsabilidad funcional y tipología del proyecto de inversión', None, 27, 37), N('1.03', 'Nombre del proyecto de inversión', None, 40, 44),
    N('1.04', 'Alineamiento y contribución al cierre de una brecha prioritaria', None, 47, 55),
    N('2', 'Diagnóstico del territorio', 'TERR', pat='SECCIÓN 2 - '), N('2.01', 'Localización del área de estudio del proyecto', 'TERR'),
    N('2.02', 'Localización del área de influencia del proyecto', 'TERR'), N('2.03', 'Macrolocalización y microlocalización del área de estudio', 'TERR'),
    N('2.04', 'Características del distrito donde se ubica o ubicará el CIAI', 'TERR'), N('2.05', 'Peligros que pueden ocurrir en el área de estudio', 'TERR'),
    N('3', 'Diagnóstico de la unidad productora', 'UP', pat='SECCIÓN 3 – '), N('3.01', 'Nombre de la unidad productora (CIAI)', 'UP'), N('3.02', 'Código de identificación del CIAI (Local ID)', 'UP'),
    N('3.03', 'Localización geográfica de la unidad productora', 'UP'), N('3.04', 'Diagnóstico de procesos de la unidad productora', 'UP'),
    N('3.05', 'Diagnóstico de los activos de la unidad productora', 'UP'), N('3.06', 'Condiciones técnicas del local del CIAI', 'UP'),
    N('3.07', 'Prácticas de operación y mantenimiento del CIAI, en la situación actual', 'UP'), N('3.08', 'Evolución del nivel de producción del servicio', 'UP'),
    N('3.09', 'Exposición de la UP frente a los peligros identificados', 'UP'),
    N('4', 'Diagnóstico de la población afectada e involucrados', 'INVO', pat='SECCIÓN 4 - '), N('4.01', 'Descripción de la población afectada', 'INVO'),
    N('4.02', 'Caracterización de la población afectada', 'INVO'), N('4.03', 'Matriz de involucrados', 'INVO'),
    N('5', 'Problema y objetivo del proyecto', 'PROB', pat='SECCIÓN 5 - '), N('5.01', 'Definición del problema, sus causas y efectos', 'PROB'),
    N('5.02', 'Objetivos del proyecto: medios fundamentales y acciones', 'PROB'), N('5.03', 'Descripción de la alternativa de solución al problema', 'PROB'),
    N('6', 'Horizonte de evaluación', 'HORI', pat='SECCIÓN 6 - '), N('6.01', 'Horizonte de evaluación', 'HORI'),
    N('7', 'Análisis de mercado', 'BREC', pat='SECCIÓN 7 - '), N('7.01', 'Definición y caracterización del Servicio de Cuidado Diurno', 'BREC'),
    N('7.02', 'Análisis y proyección de la demanda del servicio', 'BREC'), N('7.03', 'Proyección de la demanda del Servicio de Cuidado Diurno', 'BREC'),
    N('7.04', 'Estimación de la oferta optimizada (sin proyecto)', 'BREC'), N('7.05', 'Proyección de la oferta del Servicio de Cuidado Diurno', 'BREC'),
    N('7.06', 'Brecha del Servicio de Cuidado Diurno', 'BREC'),
    N('8', 'Análisis técnico', 'TECN', pat='SECCIÓN 8 - '), N('8.01', 'Análisis de tamaño (¿cuánto producir?)', 'TECN'), N('8.02', 'Análisis de localización (¿dónde producir?)', 'TECN'),
    N('8.03', 'Análisis de tecnología (¿cómo producir?)', 'TECN'), N('8.04', 'Medidas de reducción del riesgo de desastres', 'TECN'),
    N('8.05', 'Resumen de las alternativas técnicas', 'TECN'), N('8.06', 'Metas físicas de los activos', 'TECN'),
    N('9', 'Costos del proyecto', 'COS1', pat='SECCIÓN 9 - '), N('9.01', 'Costo de ejecución física de las acciones', 'COS1'), N('9.02', 'Costos de reinversión', 'COS1'),
    N('9.03', 'Costos de operación y mantenimiento con y sin proyecto', 'COS1'), N('9.04', 'Cronograma de inversión de metas financieras', 'COS1'),
    N('9.05', 'Cronograma de metas físicas', 'COS1'),
    N('10', 'Evaluación social', 'SOC1', pat='SECCIÓN 10 - '), N('10.01', 'Beneficios sociales', 'SOC1'), N('10.02', 'Costos sociales', 'SOC1'),
    N('10.03', 'Flujo de costos a precios sociales', 'SOC1'), N('10.04', 'Indicadores de rentabilidad social', 'SOC1'), N('10.05', 'Análisis de sensibilidad', 'SOC1'),
    N('11', 'Sostenibilidad', 'SOST', pat='SECCIÓN 11 - '), N('11.01', 'Capacidad institucional en la sostenibilidad del proyecto', 'SOST'), N('11.02', 'Gestión integral de los riesgos', 'SOST'),
    N('12', 'Gestión del proyecto', 'GEST', pat='SECCIÓN 12 - '), N('12.01', 'Plan de implementación', 'GEST'), N('12.02', 'Modalidad de ejecución del proyecto', 'GEST'),
    N('12.03', 'Requerimientos institucionales y normativos', 'GEST'), N('12.04', 'Entidad a cargo de la operación y mantenimiento', 'GEST'), N('12.05', 'Fuente de financiamiento', 'GEST'),
    N('13', 'Impacto ambiental', 'AMBI', pat='SECCIÓN 13 - '), N('13.01', 'Impacto ambiental', 'AMBI'),
    N('14', 'Marco lógico', 'MML', pat='SECCIÓN 14 - '), N('14.01', 'Matriz del marco lógico', 'MML'),
    N('15', 'Conclusiones', 'CONC', pat='SECCIÓN 15 - '), N('15.01', 'Conclusiones y recomendaciones', 'CONC'),
    N('16', 'Firmas', 'CONC', pat='SECCIÓN 16 - '), N('17', 'Anexos', 'ANEX', pat='SECCIÓN 17 - '),
]
TEXTO_DE = {}
_SUB9 = {'9.01': 'Costo de ejecución física de las acciones', '9.02': 'Costos de reinversión', '9.03': 'Costos de operación y mantenimiento con proyecto',
         '9.04': 'Cronograma de inversión', '9.05': 'Cronograma de metas físicas', '10.01': 'Beneficios sociales', '10.02': 'Costos sociales',
         '10.03': 'Flujo de costos a precios sociales', '10.04': 'Indicadores de rentabilidad social', '10.05': 'Análisis de sensibilidad'}
# Partes de un numeral (una por cuadro o por alternativa). Su texto es el del numeral que las contiene.
PARTES = [
    ('1.01.A', 'Institucionalidad: Unidad Formuladora (UF)', 6, 14), ('1.01.B', 'Institucionalidad: Unidad Ejecutora de Inversiones (UEI)', 16, 24),
    ('2.04.A', 'Datos generales del distrito'), ('2.04.B', 'Accesibilidad, pobreza y características sociales y económicas'), ('2.04.C', 'Acceso a servicios públicos en el distrito'),
    ('3.06.A', 'Condiciones técnicas del local (situación actual)'), ('3.06.B', 'Situación actual del saneamiento físico legal del local'),
    ('3.07.A', 'Operación actual: personal'), ('3.07.B', 'Operación actual: servicios y mantenimiento'),
    ('5.01.A', 'Causas del problema y sus evidencias'), ('5.01.B', 'Efectos del problema y su sustento'),
    ('8.02.A', 'Cumplimiento de las condiciones técnicas del local, con proyecto'), ('8.02.B', 'Saneamiento físico legal del local, para la ejecución del proyecto'),
    ('8.06.A', 'Metas físicas: infraestructura'), ('8.06.B', 'Metas físicas: equipos'), ('8.06.C', 'Metas físicas: mobiliario'), ('8.06.D', 'Metas físicas: capacitación'),
    *[(f'{k}.A{n}', f'{t} (alternativa {n})') for k, t in _SUB9.items() for n in (1, 2, 3)],
    *[(f'9.01.A{n}.{k}', f'Alternativa {n}: {t}') for n in (1, 2, 3) for k, t in ((1, 'costo de los componentes'), (2, 'costo de las medidas de reducción del riesgo'), (3, 'costos indirectos'))],
    ('12.01.A', 'Plan de implementación: expediente técnico'), ('12.01.B', 'Plan de implementación: supervisión'), ('12.01.C', 'Plan de implementación: ejecución'),
    ('13.01.A', 'Impactos ambientales durante la ejecución'), ('13.01.B', 'Impactos ambientales durante el funcionamiento'),
    ('17.01', 'Anexos de la ficha'),
]


class Base:
    def __init__(self, ruta):
        self.wb = openpyxl.load_workbook(ruta)

    def rango_de(self, ws, celda):
        col, fila = coordinate_from_string(celda)
        ci = column_index_from_string(col)
        for r in ws.merged_cells.ranges:
            c1, r1, c2, r2 = range_boundaries(str(r))
            if c1 <= ci <= c2 and r1 <= fila <= r2:
                assert (c1, r1) == (ci, fila), f'{ws.title}!{celda} está dentro de {r} y no es su primera celda'
                return str(r), r2, c2
        return celda, fila, ci

    def lista(self, ws, celda):
        for dv in ws.data_validations.dataValidation:
            if celda not in dv.sqref or dv.type != 'list':
                continue
            f = dv.formula1.strip()
            if f.startswith('"'):
                return [x.strip() for x in f.strip('"').split(',') if x.strip()]
            if f in self.wb.defined_names:  # las listas del formato son nombres definidos («Si_No», «Impacto»…)
                f = self.wb.defined_names[f].attr_text
            m = re.match(r"^(?:'?(.+?)'?!)?\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$", f)
            assert m, (ws.title, celda, f)
            hoja = self.wb[m.group(1)] if m.group(1) else ws
            vals = [hoja[f'{m.group(2)}{r}'].value for r in range(int(m.group(3)), int(m.group(5) or m.group(3)) + 1)]
            return [str(v) for v in vals if v not in (None, '')]
        return None


REGLA = {'n': {'tipo': 'numero', 'detalle': 'Número'},
         'p': {'tipo': 'numero', 'detalle': 'Porcentaje con su signo: «12 %» (la celda guarda 0.12)', 'porcentaje': True},
         'f': {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}, 't': None,
         # El formato guarda el código y saca de él los nombres; los documentos casi siempre traen los nombres.
         'u': {'tipo': 'catalogo', 'detalle': 'Distrito: su ubigeo del INEI (6 dígitos) o «distrito, provincia, departamento»', 'catalogo': 'ubigeo'}}


def fmt(v):
    return str(int(v)) if isinstance(v, float) and v.is_integer() else str(v).strip()


def campo(base, ws, celda, seccion, etiqueta, columna, tipo, codigo=None):
    c = ws[celda]
    assert c.protection.locked is False, f'{ws.title}!{celda} está bloqueada en la base'
    assert c.data_type != 'f', f'{ws.title}!{celda} tiene fórmula'
    rango, fila_fin, col_fin = base.rango_de(ws, celda)
    col, fila = coordinate_from_string(celda)
    vals = base.lista(ws, celda) if tipo != 'u' else None  # 1 874 distritos: van en el catálogo
    if vals is not None:
        # Las opciones van literales (con sus espacios): es lo que la celda guarda.
        val = {'tipo': 'lista', 'valores': vals}
    else:
        val = dict(REGLA[tipo]) if REGLA[tipo] else None
    ci = column_index_from_string(col)
    out = {'celda': celda, 'rango': rango, 'fila': fila, 'col': ci, 'filaFin': fila_fin, 'colFin': col_fin, 'seccion': seccion,
           'etiqueta': etiqueta, 'columna': columna, 'fila_texto': '', 'ejemplo': fmt(c.value) if c.value not in (None, '') else '',
           'validacion': val, 'id': f'{codigo}!{celda}' if codigo else celda}
    if codigo:
        out['hoja'] = ws.title
    return out


# ---------------------------------------------------------------- instructivo
def limpio(lineas):
    out = []
    for l in lineas:
        l = re.sub(r'\s{3,}', '   ', l.replace('\f', '').strip())
        if re.fullmatch(r'\d{1,2}', l):  # número de página
            continue
        if not l and (not out or not out[-1]):
            continue
        out.append(l)
    return '\n'.join(out).strip()


def padre_de(nid, ids):
    while '.' in nid:
        nid = nid.rsplit('.', 1)[0]
        if nid in ids:
            return nid
    return None


def antecesores(nid):
    while '.' in nid:
        nid = nid.rsplit('.', 1)[0]
        yield nid


def orden(nid):
    return [(0, int(x), '') if x.isdigit() else (1, 0, x) for x in nid.split('.')]


def escribir_instructivo():
    """Un archivo por numeral (el texto que va hasta el siguiente numeral) y la lista de secciones."""
    lineas = INSTRUCTIVO.read_text(encoding='utf-8').split('\n')
    pos, desde = [], 0
    for nid, *_, pat in NUMERALES:
        i = next((i for i in range(desde, len(lineas)) if re.match(r'^\s*' + pat, lineas[i]) and '.....' not in lineas[i]), None)
        assert i is not None, f'no se encontró en el instructivo: {nid} ({pat})'
        pos.append(i)
        desde = i + 1
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    secciones, ids = [], {n[0] for n in NUMERALES} | {p[0] for p in PARTES}
    for k, (nid, titulo, hoja, f1, f2, _) in enumerate(NUMERALES):
        ini = pos[k] + 1
        texto = limpio(lineas[ini:pos[k + 1] if k + 1 < len(pos) else len(lineas)])
        if nid == '1':
            i = next(i for i, l in enumerate(lineas) if re.match(r'\s*7\.5 PROYECTOS DE INVERSIÓN EN CIAI', l))
            texto = limpio(lineas[i:pos[0]]) + '\n\n' + texto  # ámbito de aplicación de la FTE
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{texto}\n', encoding='utf-8', newline='\n')
        secciones.append({'id': nid, 'titulo': titulo, 'padre': padre_de(nid, ids), 'archivo': archivo, 'caracteres': len(texto), 'filaIni': f1, 'filaFin': f2})
    por_id = {s['id']: s for s in secciones}
    for nid, titulo, *fs in PARTES:
        assert nid not in por_id, nid
        padre = padre_de(nid, ids)
        texto_de = next((TEXTO_DE[i] for i in (nid, *antecesores(nid)) if i in TEXTO_DE), None) or padre_de(nid, por_id)
        s = {'id': nid, 'titulo': titulo, 'padre': padre, 'archivo': por_id[texto_de]['archivo'], 'caracteres': por_id[texto_de]['caracteres'],
             'filaIni': fs[0] if fs else 0, 'filaFin': fs[1] if fs else 0}
        por_id[nid] = s
        secciones.append(s)
    return sorted(secciones, key=lambda s: orden(s['id']))


def filas_de_numerales(ws, titulos, sufijo=''):
    """Numeral → (primera, última fila) en su hoja, por los títulos del formato («8.02 ANÁLISIS…» en la columna B).
    En las hojas de una alternativa el numeral es el de esa alternativa («9.01» → «9.01.A2»)."""
    ini = []
    for f in range(1, ws.max_row + 1):
        m = re.match(r'\s*(\d+\.\d\d)\b', str(ws.cell(f, 2).value or ''))
        if not m:
            continue
        nid = m.group(1) + sufijo if m.group(1) + sufijo in titulos else m.group(1)
        if nid in titulos and nid not in [n for n, _ in ini]:
            ini.append((nid, f))
    return {n: (f, ini[i + 1][1] - 1 if i + 1 < len(ini) else ws.max_row) for i, (n, f) in enumerate(ini)}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = Base(XLSX)
    secciones = escribir_instructivo()
    titulos = {s['id']: s['titulo'] for s in secciones}
    # Los activos de cada hoja de apoyo también tienen su texto: el de los numerales que contiene.
    for cod, hoja, titulo, _ in ANEXOS:
        propios = [n for n in NUMERALES if n[2] == re.sub(r'(COS|SOC)\d', r'\g<1>1', cod)]
        secciones.append({'id': cod, 'titulo': titulo, 'padre': None, 'archivo': f'instructivo/{propios[0][0]}.md',
                          'caracteres': titulos and next(s['caracteres'] for s in secciones if s['id'] == propios[0][0]), 'filaIni': 0, 'filaFin': 0})

    def lista(hoja, datos, codigo=None):
        ws = base.wb[hoja]
        cs = [campo(base, ws, *d, codigo=codigo) for d in datos]
        assert len({c['id'] for c in cs}) == len(cs), ('campos repetidos', hoja)
        for c in cs:
            assert c['seccion'] in titulos, ('sección sin título', c['id'], c['seccion'])
        # Las celdas desbloqueadas y los campos son las mismas, en los dos sentidos.
        tapadas = {f'{get_column_letter(k)}{r}' for m in ws.merged_cells.ranges for r in range(m.min_row, m.max_row + 1)
                   for k in range(m.min_col, m.max_col + 1) if (r, k) != (m.min_row, m.min_col)}
        # ws._cells y no iter_rows(): las celdas auxiliares de XFD harían recorrer 16 384 columnas por fila.
        libres = {x.coordinate for x in list(ws._cells.values()) if x.protection.locked is False} - tapadas
        faltan = libres - {c['celda'] for c in cs} - IMAGENES.get(hoja, set())
        assert not faltan, (hoja, 'celdas de ingreso sin campo', sorted(faltan)[:20])
        return cs

    campos = lista(PRINCIPAL, generales())
    # Catálogo de distritos del propio formato (hoja UBIGEO): código, distrito, provincia y departamento.
    ubigeo = [' | '.join(str(x).strip() for x in r) for r in base.wb['UBIGEO'].iter_rows(min_row=3, max_row=1876, max_col=4, values_only=True)]
    anexos = {'catalogos': {'ubigeo': ubigeo}, 'hojas': []}
    for cod, hoja, titulo, f in ANEXOS:
        cs = lista(hoja, f() if f else [], cod)
        usadas = list(dict.fromkeys(c['seccion'] for c in cs))
        propios = [n[0] for n in NUMERALES if n[2] == cod]
        bloques = sorted({*usadas, *propios, *[a for u in usadas for a in (padre_de(u, titulos),) if a]}, key=orden)
        # Filas de cada numeral: así la revisión dice de qué numeral es un control o un error de fórmula de estas hojas.
        alternativa = re.search(r'Alt(\d)$', hoja)
        fs = filas_de_numerales(base.wb[hoja], titulos, f'.A{alternativa.group(1)}' if alternativa else '')
        bloques = sorted({*bloques, *fs}, key=orden)
        bs = [{'id': i, 'titulo': titulos[i], **({'filaIni': fs[i][0], 'filaFin': fs[i][1]} if i in fs else {})} for i in bloques]
        anexos['hojas'].append({'codigo': cod, 'hoja': hoja, 'titulo': titulo, 'bloques': bs,
                                'campos': cs, 'tablas': []})

    def escribir(nombre, datos):
        (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    escribir('campos.json', campos)
    escribir('secciones.json', secciones)
    escribir('anexos.json', anexos)
    print(f'campos.json: {len(campos)} campos de la hoja principal')
    for h in anexos['hojas']:
        print(f'  {h["codigo"]} {h["hoja"]}: {len(h["campos"])} campos')
    print(f'total: {len(campos) + sum(len(h["campos"]) for h in anexos["hojas"])}')
    sin = [p[0] for p in PARTES if not any(c['seccion'] == p[0] for h in [{'campos': campos}, *anexos['hojas']] for c in h['campos'])]
    print('partes sin campos propios:', sin)
    print(f'secciones.json: {len(secciones)}; instructivo/: {len(NUMERALES)} archivos')


if __name__ == '__main__':
    main()
