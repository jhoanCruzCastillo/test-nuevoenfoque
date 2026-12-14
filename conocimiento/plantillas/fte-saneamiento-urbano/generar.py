"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y del instructivo oficial:

  campos.json     campos de la hoja principal («Aspectos Generales», numeral 1)
  anexos.json     campos de las demás hojas, con los numerales oficiales del formato como secciones
  secciones.json  numerales del instructivo (y sus partes: una por sistema, por unidad productora…)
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
INSTRUCTIVO = SALIDA.parents[1] / 'texto' / '2_INSTRUCTIVO_FTE_SANEAMIENTO_URBANO_MVCS.txt'
PRINCIPAL = 'Aspectos Generales'

# Tipos: t texto · n número · p porcentaje (la celda guarda la fracción) · f fecha. Las listas salen de la base.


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


# ---------------------------------------------------------------- I. Aspectos generales (hoja principal)
def aspectos():
    uf = {9: 'nivel de gobierno', 10: 'entidad', 11: 'nombre de la UF', 12: 'responsable de la UF',
          13: 'responsable de formular el proyecto'}
    uei = {16: 'nivel de gobierno', 17: 'entidad', 18: 'nombre de la UEI', 19: 'responsable de la UEI'}
    out = [(f'I{f}', '1.1.A', f'Unidad Formuladora (UF): {r}', '', 't') for f, r in uf.items()]
    out += [(f'I{f}', '1.1.B', f'Unidad Ejecutora de Inversiones (UEI) recomendada: {r}', '', 't') for f, r in uei.items()]
    out.append(('C28', '1.3.A', 'Nombre del proyecto de inversión (naturaleza + objeto de intervención + localización)', '', 't'))
    out += tabla('1.3.B', [(32, 35)], {'C': ('Naturaleza de intervención', 't'), 'I': ('Objeto de intervención: servicio', 't'),
                                       'N': ('Objeto de intervención: sistema', 't')})
    out += tabla('1.3.C', [(39, 42)], {'D': ('Departamento', 't'), 'G': ('Provincia', 't'), 'K': ('Distrito', 't'),
                                       'N': ('AA.HH. / Urb. / Sector / Localidad', 't'), 'R': ('Ubigeo del distrito (6 dígitos)', 't')},
                 lambda k, f: f'Localización {k}')
    out.append(('C45', '1.3.C', 'Otros distritos o localidades que interviene el proyecto (si son más de cuatro)', '', 't'))
    return out


# ---------------------------------------------------------------- II. Identificación
def area():
    out = [('AF13', '2.1.1', 'Área de estudio: zona geográfica (Costa, Sierra, Selva o Lima Metropolitana)', '', 't'),
           ('AF22', '2.1.2', 'Área de influencia: zona geográfica (Costa, Sierra, Selva o Lima Metropolitana)', '', 't'),
           ('C28', '2.1.2', 'Otras localidades del área de influencia que no entran en el cuadro (cuando corresponda)', '', 't')]
    out += tabla('2.1.3', [(34, 37)], {'N': ('Tipo de suelo', 't'), 'Q': ('Altitud (m.s.n.m.)', 'n'), 'U': ('Temperatura (°C)', 't'),
                                       'W': ('Precipitación (mm)', 't'), 'Z': ('Humedad (%)', 't'), 'AD': ('Fuente de información', 't')},
                 lambda k, f: f'Centro poblado {k} (el de la localización {k} de 1.3)')
    out += tabla('2.1.4', [(42, 45)], {
        'C': ('Nombre de la fuente de agua', 't'), 'I': ('Fecha de aforo', 'f'), 'K': ('Q aforado (l/s)', 'n'),
        'L': ('Q mínimo estimado (l/s)', 'n'), 'M': ('Cota referencial (m.s.n.m.)', 'n'), 'O': ('Coordenadas UTM: Este', 't'),
        'Q': ('Coordenadas UTM: Norte', 't'), 'T': ('Uso actual', 't'), 'W': ('¿Cuenta con disponibilidad hídrica? (SI/NO)', 't'),
        'X': ('Documento de disponibilidad hídrica', 't'), 'AB': ('Calidad del agua (parámetros que superan los LMP)', 't')},
        lambda k, f: f'Fuente de agua {k}')
    out.append(('O48', '2.1.4', '¿El análisis de las fuentes determina que el agua necesita tratamiento? (SI/NO)', '', 't'))
    out += tabla('2.1.5', [(54, 58)], {
        'C': ('Peligro', 't'), 'G': ('¿Hay antecedentes de ocurrencia? (SI/NO)', 't'), 'H': ('Frecuencia', 't'), 'L': ('Intensidad', 't'),
        'O': ('Grado de peligro', 't'), 'S': ('¿Hay información de cambios futuros o nuevos peligros? (Si/No)', 't'),
        'T': ('Características de los cambios o los nuevos peligros', 't')}, lambda k, f: f'Peligro {k}')
    return out


def up_agua():
    out = tabla('2.2.1', [(11, 22)], {
        'E': ('Servicio', 't'), 'L': ('Nombre de la Unidad Productora', 't'), 'T': ('Código de la UP (si el Sector lo definió)', 't'),
        'W': ('Coordenadas WGS84: Este', 't'), 'X': ('Coordenadas WGS84: Norte', 't'),
        'Z': ('Centro poblado urbano de la población que atiende la UP', 't'),
        'AF': ('¿En Área Natural Protegida o zona de amortiguamiento? (SI/NO)', 't'), 'AJ': ('¿En zona de restos arqueológicos? (SI/NO)', 't'),
        'AM': ('¿Zona inundable? (SI/NO)', 't')}, lambda k, f: f'Unidad productora {k}')
    out += tabla('2.2.2.A', [(29, 35)], {
        'E': ('Nombre de la UP', 't'), 'L': ('N.° de fuentes hídricas de la UP', 'n'), 'N': ('Tipo de fuente hídrica', 't'),
        'Q': ('Nombre de las fuentes hídricas', 't'), 'AC': ('Tipo de sistema de agua potable', 't')}, lambda k, f: f'UP de agua potable {k}')
    cols = {'C': ('Activo de la UP', 't'), 'H': ('Unidad física: U.M.', 't'), 'I': ('Unidad física: cantidad', 'n'),
            'K': ('Dimensión física: U.M.', 't'), 'L': ('Dimensión física: cantidad', 'n'), 'M': ('Tipo de suelo', 't'),
            'N': ('¿Hay nivel freático?', 't'), 'O': ('¿Hay falla geológica?', 't'), 'P': ('Antigüedad (años)', 'n'), 'Q': ('Estado', 't'),
            'R': ('¿Operativo? (Si/No)', 't'), 'T': ('Nombre del lugar donde se ubica', 't'),
            'W': ('¿Documento que acredite la disponibilidad del terreno?', 't'), 'Y': ('Coordenadas UTM: Este', 't'),
            'AA': ('Coordenadas UTM: Norte', 't'), 'AC': ('Descripción del estado actual', 't')}
    for n, t in ((1, (42, 61)), (2, (65, 84)), (3, (88, 109))):
        out += tabla(f'2.2.2.B.{n}', [t], cols, lambda k, f: f'Activo {k}')
    return out


def up_saneamiento():
    utm = lambda e, n: {e: ('Coordenadas UTM: Este', 't'), n: ('Coordenadas UTM: Norte', 't')}
    act = lambda k, f: f'Activo {k}'
    out = tabla('2.2.3.A', [(11, 16)], {
        'C': ('Unidad productora', 't'), 'E': ('AA.HH. / Urb. / Sector', 't'), 'F': ('Capacidad de diseño (l/s)', 'n'),
        'G': ('Volumen de producción (l/s)', 'n'), 'H': ('Antigüedad (años)', 'n'), 'I': ('¿Operativo? (SI/NO)', 't'), 'J': ('Estado', 't'),
        **utm('K', 'L'), 'M': ('Descripción del estado actual', 't')}, lambda k, f: f'UP de alcantarillado {k}')
    cols = {'C': ('Activo de la UP', 't'), 'E': ('Unidad física: U.M.', 't'), 'F': ('Unidad física: cantidad', 'n'),
            'G': ('Dimensión física: U.M.', 't'), 'H': ('Dimensión física: cantidad', 'n'), 'I': ('Tipo de suelo', 't'),
            'J': ('¿Hay nivel freático?', 't'), 'K': ('¿Hay falla geológica?', 't'), 'L': ('Antigüedad (años)', 'n'),
            'M': ('¿Operativo? (SI/NO)', 't'), 'N': ('Estado', 't'), 'O': ('¿Documento que acredite la disponibilidad del terreno?', 't'),
            **utm('P', 'Q'), 'R': ('Descripción del estado actual', 't')}
    out += tabla('2.2.3.B.1', [(22, 30)], cols, act) + tabla('2.2.3.B.2', [(32, 39)], cols, act)
    out += tabla('2.2.4.A', [(46, 50)], {
        'C': ('Tipo de tratamiento', 't'), 'D': ('Opción tecnológica de tratamiento', 't'), 'E': ('Centro poblado / distrito', 't'),
        'F': ('Capacidad de diseño (l/s)', 'n'), 'G': ('Volumen tratado (l/s)', 'n'), 'H': ('Tipo de suelo', 't'), 'I': ('¿Hay nivel freático?', 't'),
        'J': ('¿Hay falla geológica?', 't'), 'K': ('Antigüedad (años)', 'n'), 'L': ('¿Operativo? (SI/NO)', 't'), 'M': ('Estado', 't'),
        **utm('N', 'O'), 'P': ('Descripción del estado actual', 't')}, lambda k, f: f'Planta o sistema de tratamiento {k}')
    out += tabla('2.2.4.B', [(55, 59)], {
        'C': ('Nombre del cuerpo receptor', 't'), 'E': ('Centro poblado / distrito', 't'), 'F': ('Volumen de aguas residuales vertidas (l/s)', 'n'),
        'G': ('Volumen de aguas residuales tratadas (l/s)', 'n'), 'H': ('¿Las aguas vertidas cumplen los LMP?', 't'),
        'I': ('¿Las aguas vertidas cumplen los ECA?', 't'), **utm('J', 'K'), 'L': ('Descripción del estado actual', 't')},
        lambda k, f: f'Cuerpo receptor {k}')
    cols = {'C': ('Activo de la UP', 't'), 'F': ('Unidad física: U.M.', 't'), 'G': ('Unidad física: cantidad', 'n'), 'H': ('Dimensión física: U.M.', 't'),
            'I': ('Dimensión física: cantidad', 'n'), 'J': ('Antigüedad (años)', 'n'), 'K': ('¿Operativo? (SI/NO)', 't'), 'L': ('Estado', 't'),
            'M': ('¿Documento que acredite la disponibilidad del terreno?', 't'), **utm('N', 'O'), 'P': ('Descripción del estado actual', 't')}
    out += tabla('2.2.4.C.1', [(65, 70)], cols, act) + tabla('2.2.4.C.2', [(72, 78)], cols, act)
    out += tabla('2.2.5.A', [(83, 86)], {'C': ('Nombre de la UP', 't'), 'F': ('Nivel freático (m)', 'n'), 'G': ('¿Zona inundable? (Si/No)', 't'),
                                         'H': ('Tasa de percolación (min/cm)', 'n'), 'I': ('Características del suelo', 't')},
                 lambda k, f: f'UP de disposición de excretas {k}')
    out += tabla('2.2.5.B', [(92, 94)], {'C': ('Tipo de disposición sanitaria de excretas', 't'), 'F': ('Cantidad', 'n'), 'G': ('Material', 't'),
                                         'H': ('Antigüedad (años)', 'n'), 'I': ('Estado', 't'), 'J': ('¿Cuántas se encuentran operativas?', 'n'),
                                         'K': ('Diagnóstico del estado actual', 't')}, lambda k, f: f'Tipo de disposición {k}')
    return out


def peligros():
    out = tabla('2.2.6', [(10, 14)], {'G': ('Grado de exposición bajo: marcar X', 't'), 'I': ('Grado de exposición medio: marcar X', 't'),
                                      'K': ('Grado de exposición alto: marcar X', 't'), 'M': ('UP expuesta al peligro', 't')},
                lambda k, f: f'Peligro {k} (el de la fila {k} de 2.1.5)')
    out += tabla('2.2.7', [(23, 31)], {
        'I': ('Factor de fragilidad: tipo de construcción', 't'), 'K': ('Factor de fragilidad: aplicación de normas de construcción', 't'),
        'M': ('Factor de resiliencia: capacidad de los operadores para responder ante un evento natural', 't'),
        'O': ('Factor de resiliencia: capacidad de respuesta de la organización ante una contingencia', 't'),
        'Q': ('Factor de resiliencia: capacidad financiera de la entidad para la respuesta', 't'),
        'S': ('Factor de resiliencia: existencia de recursos financieros para la respuesta', 't')},
        lambda k, f: f'Grado de vulnerabilidad de la unidad productora {k} de 2.2.1')
    return out


def gestion():
    out = tabla('2.2.8.A', [(12, 17)], {
        'C': ('Servicio', 't'), 'E': ('Operador del servicio', 't'), 'F': ('¿Cuenta con un plan operativo?', 't'),
        'G': ('¿Dispone de personal, materiales y equipos?', 't'), 'H': ('Cobertura del servicio (%)', 'p'), 'I': ('Costo de O&M (S/ por mes)', 'n'),
        'J': ('Pago por el servicio (S/ por mes)', 'n'), 'K': ('¿Cuenta con subsidio?', 't'), 'L': ('Conexiones existentes: domésticas', 'n'),
        'M': ('Conexiones existentes: comerciales', 'n'), 'N': ('Conexiones existentes: estatales', 'n'), 'O': ('Conexiones existentes: sociales', 'n'),
        'P': ('Conexiones existentes: industriales', 'n'), 'R': ('Restricciones o limitaciones para la operación y mantenimiento', 't')},
        lambda k, f: f'Servicio {k}')
    out += tabla('2.2.8.B', [(22, 27)], {
        'E': ('Población con servicio de agua por red pública las 24 horas y 7 días a la semana (personas)', 'n'),
        'G': ('N.° de viviendas con cloro residual ≥ 0.5 mg/l', 'n')}, lambda k, f: f'UP de agua potable {k}')
    cols = {'C': ('Activo de la UP', 't'), 'F': ('Mantenimiento preventivo que realiza el operador', 't'),
            'G': ('Mantenimiento correctivo que realiza el operador', 't'), 'I': ('Frecuencia del mantenimiento realizado', 't'),
            'J': ('Fecha del último mantenimiento realizado', 'f'), 'K': ('Acciones de mantenimiento realizado', 't')}
    for n, t in ((1, (35, 50)), (2, (56, 65)), (3, (71, 77)), (4, (83, 88))):
        out += tabla(f'2.2.8.C.{n}', [t], cols, lambda k, f: f'Activo {k}')
    return out


SISTEMAS_CAUSAS = {'F': 'infraestructura del sistema de agua potable', 'J': 'infraestructura del sistema de alcantarillado sanitario',
                   'N': 'infraestructura del sistema de tratamiento de aguas residuales', 'R': 'infraestructura del sistema de saneamiento básico (UBS)',
                   'V': 'gestión de los servicios'}
SERVICIOS = ['agua potable', 'alcantarillado sanitario', 'tratamiento de aguas residuales', 'saneamiento básico (UBS)', 'capacitación, comunicación y educación sanitaria']


def poblacion(ws):
    out = [('M11', '2.3.1.A', 'Año base de la información (año 0)', '', 'n')]
    out += filas('2.3.1.A', {18: 'Tasa de crecimiento poblacional (% anual)'}, {'K': ('Valor', 'p')})
    out += filas('2.3.1.A', {21: 'N.° de viviendas con cloro residual ≥ 0.5 mg/l (total)', 22: 'N.° de horas con servicio de agua potable'}, {'K': ('Valor', 'n')})
    out += [(f'M{f}', '2.3.1.A', re.sub(r'\s+', ' ', ws[f'C{f}'].value).strip(), 'Fuente', 't') for f in range(14, 23)]
    out += tabla('2.3.1.B', [(27, 30)], {'G': ('Población (personas)', 'n'), 'I': ('Viviendas (unidades)', 'n'),
                                         'K': ('Ingreso promedio mensual familiar (S/)', 'n'), 'M': ('Fuente de información', 't')},
                 lambda k, f: f'Centro poblado urbano {k} (el de la localización {k} de 1.3)')
    out += [('K38', '2.3.1.C', 'No conectados, camión cisterna: N.° de cilindros, tanques u otro que se llenan a la semana por familia', '', 'n'),
            ('K39', '2.3.1.C', 'No conectados, camión cisterna: pago por cada cilindro, tanque u otro (S/)', '', 'n'),
            ('K40', '2.3.1.C', 'No conectados, camión cisterna: capacidad del cilindro, tanque u otro (litros)', '', 'n')]
    out += filas('2.3.1.C', {46: 'No conectados, acarreo desde la fuente: madre', 47: 'No conectados, acarreo desde la fuente: padre',
                             48: 'No conectados, acarreo desde la fuente: hijos mayores', 49: 'No conectados, acarreo desde la fuente: hijos menores'},
                 {'H': ('Tiempo de acarreo por viaje (min)', 'n'), 'J': ('N.° de viajes por día', 'n'), 'L': ('N.° de baldes por viaje', 'n'),
                  'N': ('Capacidad del balde (litros)', 'n')})
    for s, r, que in (('2.3.2.A', 58, 'agua potable'), ('2.3.2.B', 68, 'alcantarillado o saneamiento básico (UBS)')):
        out += tabla(s, [(r, r + 3)], {'L': ('Población con acceso al servicio', 'n'), 'R': ('Viviendas con conexión al servicio', 'n')},
                     lambda k, f, que=que: f'{que[0].upper()}{que[1:]}, centro poblado {k}')
    out += tabla('2.3.3', [(76, 82)], {'C': ('Involucrado', 't'), 'G': ('Posición', 't'), 'J': ('Interés', 't'), 'P': ('Estrategia', 't'), 'T': ('Compromiso', 't')},
                 lambda k, f: f'Involucrado {k}')
    out.append(('F87', '2.4.A', 'Problema central', '', 't'))
    for c, s in SISTEMAS_CAUSAS.items():
        out.append((f'{c}92', '2.4.B', f'Causa directa: {s}', '', 't'))
        out += [(f'{c}{f}', '2.4.B', f'Causa indirecta {f - 94}: {s}', '', 't') for f in range(95, 100)]
    out += [('F101', '2.4.B', 'Efectos directos', '', 't'), ('F107', '2.5.1', 'Objetivo central', '', 't')]
    for c, s in SISTEMAS_CAUSAS.items():
        out.append((f'{c}111', '2.5.2', f'Medio de primer nivel: {s}', '', 't'))
        out += [(f'{c}{f}', '2.5.2', f'Medio fundamental {f - 112}: {s}', '', 't') for f in range(113, 118)]
    out.append(('F119', '2.5.2', 'Fin específico', '', 't'))
    for n, r in ((1, 125), (2, 130)):
        out += filas(f'2.5.3.{n}', {r + i: f'Fila {i + 1} (p. ej. {s})' for i, s in enumerate(SERVICIOS)},
                     {'D': (f'Servicio · alternativa {n}', 't'), 'G': (f'Nombre de la UP · alternativa {n}', 't'),
                      'L': (f'Descripción de la alternativa (acciones) · alternativa {n}', 't')})
    out.append(('C139', '2.5.4', 'Análisis de las alternativas posibles y, si solo se plantea una, el sustento', '', 't'))
    brecha = 'Contribución del proyecto al cierre de la brecha (d), no mayor que la brecha (c)'
    out += [('P146', '2.6.1', 'Cobertura de agua potable: personas sin acceso que atiende el proyecto', brecha, 'n'),
            ('P147', '2.6.1', 'Cobertura de alcantarillado u otra disposición de excretas: personas sin acceso que atiende el proyecto', brecha, 'n'),
            ('L149', '2.6.1', 'Aguas residuales con tratamiento, situación actual (m3/año)', 'Con tratamiento (b)', 'n'),
            ('P149', '2.6.1', 'Aguas residuales sin tratamiento que tratará el proyecto (m3/año)', brecha, 'n'),
            ('P153', '2.6.2', 'Calidad, cloro residual: viviendas que pasarán a tener cloro residual ≥ 0.5 mg/l', brecha, 'n'),
            ('P155', '2.6.2', 'Calidad, continuidad: personas que pasarán a tener agua las 24 horas y 7 días a la semana', brecha, 'n')]
    return out


# ---------------------------------------------------------------- III. Formulación
def demanda():
    out = [('F8', '3.1', 'Fase de ejecución (meses, incluido el expediente técnico)', '', 'n'), ('J8', '3.1', 'Fase de funcionamiento (años; 20 en saneamiento)', '', 'n')]
    sin, con = 'Sin proyecto', 'Con proyecto'
    out.append(('J23', '3.2.1.A', 'Cobertura de agua potable (% de la población)', con, 'p'))
    nom = {24: ('Cobertura de alcantarillado sanitario (% de la población)', 'p'), 25: ('Cobertura de disposición sanitaria de excretas, UBS (% de la población)', 'p'),
           26: ('Pérdidas de agua (%)', 'p'), 27: ('Coeficiente de variación de consumo diaria (K1)', 'n'), 28: ('Coeficiente de variación de consumo horaria (K2)', 'n'),
           29: ('N.° de horas de servicio al día', 'n'), 30: ('N.° de horas de bombeo al día', 'n'), 31: ('Regulación para el volumen de almacenamiento (%)', 'p'),
           32: ('Reserva para el volumen de almacenamiento (%)', 'p'), 33: ('Volumen contra incendio (m3)', 'n'),
           34: ('Factor de contribución al sistema de alcantarillado (%)', 'p'), 35: ('Tasa de contribución de infiltración (l/s por km de red)', 'n'),
           36: ('Longitud de la red de colectores (km)', 'n')}
    for f, (r, t) in nom.items():
        out += [(f'H{f}', '3.2.1.A', r, sin, t), (f'J{f}', '3.2.1.A', r, con, t)]
    cat = ['doméstico', 'comercial', 'estatal', 'social', 'industrial']
    for i, c in enumerate(cat):
        out += [(f'R{16 + 2 * i}', '3.2.1.B', f'Conexiones de agua, usuario {c}', 'Con medidor', 'n'),
                (f'R{17 + 2 * i}', '3.2.1.B', f'Conexiones de agua, usuario {c}', 'Sin medidor', 'n'),
                (f'T{16 + 2 * i}', '3.2.1.B', f'Conexiones de alcantarillado, usuario {c}', 'Total', 'n')]
    for i, c in enumerate(cat):
        out += [(f'Z{17 + 3 * i}', '3.2.1.C', f'Consumo unitario, usuario {c} (m3/mes por conexión)', 'Con medidor', 'n'),
                (f'Z{18 + 3 * i}', '3.2.1.C', f'Consumo unitario, usuario {c} (m3/mes por conexión)', 'Sin medidor', 'n')]
    return out


def oferta():
    cols = {'H': ('Capacidad actual', 'n'), 'J': ('Oferta optimizada (igual o mayor que la actual)', 'n')}
    agua = ['Fuente (l/s)', 'Captación (l/s)', 'Línea de impulsión (l/s)', 'Planta de tratamiento de agua (l/s)', 'Línea de conducción (l/s)',
            'Reservorio (m3)', 'Línea de aducción (l/s)', 'Red de distribución (l/s)', 'Conexiones de agua (unidades)', 'Micromedidores (unidades)']
    alc = ['Colectores (l/s)', 'Conexiones de alcantarillado (unidades)', 'Planta de tratamiento de aguas residuales (l/s)',
           'Emisor, disposición final (l/s)', 'Línea de impulsión (l/s)']
    return (filas('3.3.1', {11 + i: r for i, r in enumerate(agua)}, cols) + filas('3.3.2', {27 + i: r for i, r in enumerate(alc)}, cols)
            + filas('3.3.3', {36: 'Unidades Básicas de Saneamiento, UBS (unidades)'}, cols))


def alternativa():
    out = []
    for i, s in enumerate(['Agua potable', 'Alcantarillado sanitario', 'Tratamiento de aguas residuales', 'Disposición, saneamiento básico (UBS)']):
        sec = f'3.5.1.{"ABCD"[i]}'
        out += [(f'G{10 + 3 * i + j}', sec, f'{s}: factores empleados para elegir la {a}', '', 't') for j, a in enumerate(['localización', 'tamaño', 'tecnología'])]
        out.insert(len(out) - 2, (f'N{10 + 3 * i}', sec, f'{s}: planteamiento técnico de la alternativa', '', 't'))
    cols = {'C': ('Naturaleza de acción', 't'), 'E': ('Componente / activo', 't'), 'G': ('Tipo de factor productivo', 't'),
            'I': ('Unidad física: U.M.', 't'), 'J': ('Unidad física: cantidad', 'n'), 'K': ('Dimensión física: U.M.', 't'),
            'L': ('Dimensión física: cantidad', 'n'), 'M': ('Tipo de tecnología / material', 't'),
            'O': ('Documento de disponibilidad de terreno o de arreglo institucional', 't')}
    comp = lambda k, f: f'Componente {k}'
    for s, t in (('A', (27, 44)), ('B', (50, 58)), ('C', (64, 74)), ('D', (80, 94))):
        out += tabla(f'3.5.2.{s}', [t], cols, comp)
    return out + tabla('3.5.2.E', [(99, 103)], {c: cols[c] for c in 'CEGIJ'}, comp)


SERV_INV = [('A', 'Agua potable', 11, 12, 31, 95, 114, 160), ('B', 'Alcantarillado sanitario', 34, 35, 44, 115, 124, 181),
            ('C', 'Tratamiento de aguas residuales', 45, 46, 55, 125, 134, 192), ('D', 'Saneamiento básico (UBS)', 56, 57, 59, 135, 137, 203),
            ('E', 'Intangibles', 60, 61, 65, 139, 143, 207)]
INDIRECTOS = [(69, 146, 214, 'Elaboración del expediente técnico'), (70, 147, 215, 'Supervisión del expediente técnico'),
              (72, 149, 217, 'Supervisión de la obra'), (73, 150, 218, 'Supervisión del componente social'),
              (75, 152, 220, 'Gestión del proyecto'), (77, 154, 222, 'Liquidación')]


def inversion():
    out = [('M9', '3.6.1.G', 'Gastos generales (% del costo de inversión)', '', 'p'), ('N9', '3.6.1.G', 'Utilidad (% del costo de inversión; solo por contrata)', '', 'p'),
           ('P9', '3.6.1.G', 'Impuestos, IGV (% del subtotal; solo por contrata)', '', 'p')]
    cols = {'D': ('Naturaleza de acción', 't'), 'E': ('Componente / activo', 't'), 'F': ('U.M.', 't'), 'G': ('Cantidad', 'n'), 'H': ('Costo unitario (S/)', 'n')}
    for s, nom, tot, a, b, *_ in SERV_INV:
        if s != 'E':
            out += [(f'J{tot}', f'3.6.1.{s}', f'{nom}: mitigación de impacto ambiental, total del sistema (S/)', '', 'n'),
                    (f'K{tot}', f'3.6.1.{s}', f'{nom}: flete, total del sistema (S/)', '', 'n')]
        out += tabla(f'3.6.1.{s}', [(a, b)], cols, lambda k, f: f'Componente {k}')
    out += filas('3.6.1.F', {f: r for f, _, _, r in INDIRECTOS}, {c: cols[c] for c in 'FGH'})
    out += [('Q80', '3.6.1.F', 'Costo de control concurrente (S/; no entra en la evaluación social)', '', 'n'),
            ('I93', '3.6.3.G', 'Periodicidad de los cronogramas (Mes, Bimestre o Trimestre)', '', 't')]
    per = {c: (f'Meta física ejecutada · Periodo {k}', 'n') for k, c in enumerate('IJKLMNOP', 1)}
    fechas = {'G': ('Fecha de inicio', 'f'), 'H': ('Fecha de término', 'f')}
    for s, nom, _, a, b, fa, fb, fin in SERV_INV:
        out += [(f'{c}{fa}', f'3.6.3.{s}', f'{nom}: {n.lower()} de la ejecución física', '', 'f') for c, (n, _) in fechas.items()]
        out += tabla(f'3.6.3.{s}', [(fa, fb)], per, lambda k, f: f'Componente {k}')
    out += filas('3.6.3.F', {f: r for _, f, _, r in INDIRECTOS}, {**fechas, **per})
    for s, nom, _, a, b, fa, fb, fin in SERV_INV:
        if s == 'E':
            # una sola fecha de inicio para todos los intangibles; H207:H211 no es de ingreso en el formato
            out.append(('G207', '3.6.4.E', 'Intangibles: fecha de inicio de la ejecución financiera', '', 'f'))
        else:
            out += tabla(f'3.6.4.{s}', [(fin, fin + fb - fa)], fechas, lambda k, f: f'Componente {k}')
    return out + filas('3.6.4.F', {f: r for _, _, f, r in INDIRECTOS}, fechas)


RUBROS = ['Mano de obra calificada', 'Mano de obra semicalificada', 'Mano de obra no calificada', 'Herramientas', 'Materiales o insumos', 'Equipos',
          'Subcontratos y/o servicios']


def oym():
    def cols(unidad, costo):
        return {'E': ('Unidad de medida', 't'), 'F': ('Con proyecto: cantidad', 'n'), costo: ('Con proyecto: costo unitario (S/)', 'n'),
                'I': ('Con proyecto: frecuencia anual', 'n'), 'L': ('Sin proyecto: cantidad', 'n'), 'M': ('Sin proyecto: costo unitario (S/)', 'n'),
                'N': ('Sin proyecto: frecuencia anual', 'n')}
    out = []
    for sec, a, que, c in (('3.7.1.A', 13, 'Administración y operación', 'G'), ('3.7.1.B', 23, 'Mantenimiento rutinario', 'G'), ('3.7.1.C', 30, 'Mantenimiento periódico', 'G'),
                           ('3.7.2.A', 100, 'Operación', 'G'), ('3.7.2.B', 109, 'Mantenimiento rutinario', 'G'), ('3.7.2.C', 116, 'Mantenimiento periódico', 'G'),
                           ('3.7.2.D', 128, 'Mantenimiento rutinario de 1 UBS', 'H'), ('3.7.2.E', 136, 'Mantenimiento periódico de 1 UBS', 'H')):
        n = 7 if a in (13, 100, 128) else 6
        out += filas(sec, {a + i: f'{que}: {RUBROS[i].lower()}' for i in range(n)}, cols('', c))
        if a == 30:
            out.append(('F43', '3.7.1.D', 'Precio del desinfectante (S/ por kg; dosis fija de 1.5 mg/l)', '', 'n'))
    return out + [('J143', '3.7.2.F', 'Cantidad de UBS', 'Con proyecto', 'n'), ('O143', '3.7.2.F', 'Cantidad de UBS', 'Sin proyecto', 'n')]


# ---------------------------------------------------------------- IV. Evaluación
def beneficio():
    out = [('H12', '4.1.1.A', 'Forma en que se abastecen de agua los no conectados (camión cisterna, acarreo o ambos)', '', 't')]
    out += [(f'J{29 + i}', '4.1.1.A', f'Acarreo de agua, {p}: propósito del viaje (Laboral o No laboral)', '', 't')
            for i, p in enumerate(['madre', 'padre', 'hijos mayores', 'hijos menores'])]
    out += [('S28', '4.1.1.A', 'Valor social del tiempo, propósito laboral (S/ por hora; Anexo N.° 11)', '', 'n'),
            ('S29', '4.1.1.A', 'Factor de corrección para propósito no laboral, adultos (Anexo N.° 11)', '', 'n'),
            ('S30', '4.1.1.A', 'Factor de corrección para propósito no laboral, menores (Anexo N.° 11)', '', 'n'),
            ('H40', '4.1.1.B', 'Situación actual de los conectados: con o sin medición', '', 't'),
            ('I45', '4.1.1.B', 'Conectados con medición: tarifa que pagan los usuarios con micromedición (S/ por m3)', '', 'n'),
            ('I49', '4.1.1.B', 'Conectados sin medición: consumo de saturación (m3/mes por familia)', '', 'n'),
            ('I52', '4.1.1.B', 'Conectados sin medición: consumo con racionamiento (m3/mes por familia)', '', 'n'),
            ('F79', '4.1.2', 'Situación con proyecto: con o sin medición', '', 't')]
    out += [(f'M{88 + k}', '4.1.2.A', f'Beneficios adicionales debidamente sustentados (S/ por año) · Año {k}', '', 'n') for k in range(1, 21)]
    return out


def precios_sociales():
    out = []
    for s, nom, a in (('A', 'Agua potable', 12), ('B', 'Alcantarillado', 20), ('C', 'Tratamiento de aguas residuales', 28), ('D', 'Disposición sanitaria de excretas', 36),
                      ('E', 'Capacitaciones (intangibles)', 44)):
        rub = ['bienes transables', 'bienes no transables', 'mano de obra calificada', 'mano de obra semicalificada', 'mano de obra no calificada', 'combustible']
        out += filas(f'4.2.1.{s}', {a + i: f'{nom}: {r}' for i, r in enumerate(rub)},
                     {'G': ('Costo total a precios de mercado (S/ con IGV)', 'n'), 'J': ('Factor de corrección', 'n')})
    out += filas('4.2.1.F', {52: 'Estudio definitivo', 53: 'Supervisión', 54: 'Gestión del proyecto', 55: 'Liquidación'}, {'J': ('Factor de corrección', 'n')})
    rub = ['bienes transables', 'bienes no transables', 'mano de obra calificada', 'mano de obra semicalificada', 'mano de obra no calificada', 'combustible']
    tramos = [('4.3.1.A', 75, 'Administración y operación'), ('4.3.1.B', 84, 'Mantenimiento rutinario'), ('4.3.1.C', 91, 'Mantenimiento periódico'), None,
              ('4.3.2.A', 162, 'Operación'), ('4.3.2.B', 170, 'Mantenimiento rutinario'), ('4.3.2.C', 177, 'Mantenimiento periódico'),
              ('4.3.2.D', 189, 'Mantenimiento rutinario de 1 UBS'), ('4.3.2.E', 196, 'Mantenimiento periódico de 1 UBS')]
    for t in tramos:
        if not t:
            out.append(('H104', '4.3.1.D', 'Factor de corrección del precio del desinfectante', '', 'n'))
            continue
        sec, a, que = t
        for i, r in enumerate(rub):
            monto = 'costo total a precios de mercado (S/ con IGV)'
            if i in (0, 5):
                out.append((f'E{a + i}', sec, f'{que}: {r}', f'Con proyecto: {monto}', 'n'))
            out.append((f'G{a + i}', sec, f'{que}: {r}', 'Con proyecto: factor de corrección', 'n'))
            if i in (0, 5):
                out.append((f'M{a + i}', sec, f'{que}: {r}', f'Sin proyecto: {monto}', 'n'))
            out.append((f'N{a + i}', sec, f'{que}: {r}', 'Sin proyecto: factor de corrección', 'n'))
    return out


def evaluacion():
    out = [('Q13', '4.4.1', 'Tasa social de descuento (8 %, Anexo N.° 11): evaluación costo-beneficio del agua potable', '', 'p'),
           ('K46', '4.4.2', 'Tasa social de descuento (8 %, Anexo N.° 11): evaluación costo-efectividad del saneamiento', '', 'p')]
    nom = {77: ('Monto de inversión total a precio de mercado (S/)', 'n'), 79: ('Monto de inversión total a precio social (S/)', 'n'),
           81: ('Valor actual neto social, VAN (S/)', 'n'), 83: ('Tasa interna de retorno social, TIR (%)', 'p'), 85: ('Índice costo-efectividad, ICE (S/ por habitante)', 'n')}
    for c, s, n in (('J', 'A', 2), ('L', 'B', 3)):
        out += [(f'{c}{f}', f'4.4.3.{s}', r, f'Alternativa {n}', t) for f, (r, t) in nom.items()]
    return out


def sostenibilidad():
    out = [('I13', '4.6.1', 'Tasa de descuento del factor de actualización de la tarifa (8 %, Anexo N.° 11)', '', 'p')]
    out += [(f'E{14 + k}', '4.6.1.A', f'Reposición de equipos a precios privados (S/) · Año {k}', '', 'n') for k in range(1, 21)]
    out += [('C46', '4.6.2', 'Nombre de la entidad a cargo de la operación y mantenimiento (primera línea)', '', 't'),
            ('C47', '4.6.2', 'Entidad a cargo de la operación y mantenimiento (segunda línea: otra entidad o detalle, si corresponde)', '', 't')]
    mod = ['Administración directa', 'Administración indirecta, por contrata', 'Administración indirecta, asociación público privada (APP)',
           'Administración indirecta, núcleo ejecutor', 'Administración indirecta, Ley 29230 (obras por impuestos)']
    fue = ['Recursos ordinarios', 'Recursos directamente recaudados', 'Recursos por operaciones oficiales de crédito', 'Donaciones y transferencias', 'Recursos determinados']
    out += [(f'H{52 + i}', '4.7.A', f'Modalidad de ejecución: {m}. Marcar X si es la elegida.', '', 't') for i, m in enumerate(mod)]
    out += [(f'O{52 + i}', '4.7.B', f'Fuente de financiamiento: {m}. Marcar X si corresponde.', '', 't') for i, m in enumerate(fue)]
    out += tabla('4.8', [(60, 63)], {
        'C': ('Tipo de riesgo (operacional, contexto de cambio climático, mercado, financiero, legal…)', 't'), 'F': ('Descripción del riesgo', 't'),
        'I': ('Probabilidad de ocurrencia (baja, media o alta)', 't'), 'K': ('Impacto (bajo, moderado o mayor)', 't'), 'L': ('Medidas de mitigación', 't')},
        lambda k, f: f'Riesgo {k}')
    out += [(f'E{67 + k}', '4.9.A', f'Durante la ejecución, impacto negativo {k}', '', 't') for k in (1, 2, 3)]
    out.append(('I68', '4.9.A', 'Durante la ejecución: medidas de mitigación', '', 't'))
    out += filas('4.9.B', {71 + k: f'Durante el funcionamiento, impacto {k}' for k in (1, 2, 3)},
                 {'E': ('Impacto negativo', 't'), 'I': ('Medidas de mitigación', 't'), 'N': ('Costo (S/)', 'n')})
    return out


def marco_logico():
    obj = {9: 'Fin', 10: 'Propósito', **{10 + i: f'Componente {i} ({s})' for i, s in enumerate(
        ['agua potable', 'alcantarillado', 'tratamiento de aguas residuales', 'saneamiento básico, UBS', 'gestión de los servicios'], 1)}}
    out = [(f'J{f}', '4.10.A', f'{r}: indicadores', '', 't') for f, r in obj.items()]
    out += tabla('4.10.B', [(16, 35)], {'D': ('Acción', 't'), 'J': ('Indicador (meta y costo)', 't')}, lambda k, f: f'Acción {k}')
    return out + [('C39', '4.11', 'Conclusiones y recomendaciones', '', 't')]


# Código, hoja, título, función. «Flujo de Costos…» (3.8) no se llena: está para que la revisión siga sus fórmulas.
ANEXOS = [
    ('AREA', 'Área de Estudio e Influencia', 'Área de estudio y área de influencia (2.1)', area),
    ('UPAP', 'UP Agua Potable', 'Unidades productoras y diagnóstico del agua potable (2.2.1 y 2.2.2)', up_agua),
    ('UPAS', 'UP Alcantarillado - Tratamiento', 'Diagnóstico del alcantarillado, tratamiento y disposición de excretas (2.2.3 a 2.2.5)', up_saneamiento),
    ('PELI', 'Exp UP a peligros', 'Exposición y vulnerabilidad de la UP frente a los peligros (2.2.6 y 2.2.7)', peligros),
    ('GEST', 'Diagnóstico de Gestión Operativ', 'Diagnóstico de la gestión operativa del servicio (2.2.8)', gestion),
    ('POBL', 'Diagnóstico de la Población', 'Población, problema, planteamiento del proyecto y brecha (2.3 a 2.6)', poblacion),
    ('DEMA', 'Estimación de la Demanda', 'Horizonte de evaluación y estimación de la demanda (3.1 y 3.2)', demanda),
    ('OFER', 'Estimación de la Oferta', 'Estimación de la oferta y balance oferta-demanda (3.3 y 3.4)', oferta),
    ('ALTE', 'Alternativa Técnica', 'Descripción de la alternativa técnica (3.5)', alternativa),
    ('INVE', 'Costos de inversión', 'Costos de inversión y cronogramas (3.6)', inversion),
    ('OYM', 'Costos de O&M', 'Costos de operación y mantenimiento (3.7)', oym),
    ('FLUJ', 'Flujo de Costos a Precio de Mer', 'Flujo de costos incrementales a precios de mercado (3.8; se calcula solo)', None),
    ('BENE', 'Beneficio social', 'Beneficios sociales (4.1)', beneficio),
    ('PSOC', 'Costos a precios sociales', 'Costos a precios sociales (4.2 y 4.3)', precios_sociales),
    ('EVAL', 'Evaluación social', 'Indicadores de rentabilidad social y costo per cápita (4.4 y 4.5)', evaluacion),
    ('SOST', 'Sostenibilidad', 'Sostenibilidad, modalidad, riesgos e impacto ambiental (4.6 a 4.9)', sostenibilidad),
    ('MML', 'Matriz ML', 'Matriz del marco lógico, conclusiones y anexos (4.10 a 4.12)', marco_logico),
]

# Numerales del instructivo: id, título, hoja (None = la principal), filas (solo la hoja principal) y patrón de su línea.
N = lambda nid, titulo, hoja='', f1=0, f2=0, pat=None: (nid, titulo, hoja, f1, f2, pat or (re.escape(nid) + r'\s+\S'))
NUMERALES = [
    N('1', 'Aspectos generales', None, 4, 60, r'I\. Aspectos Generales'),
    N('1.1', 'Institucionalidad', None, 6, 19), N('1.2', 'Responsabilidad funcional y tipología del proyecto', None, 21, 25),
    N('1.3', 'Nombre del proyecto de inversión', None, 27, 48), N('1.4', 'Alineamiento y contribución al cierre de una brecha prioritaria', None, 49, 56),
    N('2', 'Identificación', 'AREA', pat=r'II\. Identificaci'),
    N('2.1', 'Área de estudio y área de influencia', 'AREA'), N('2.1.1', 'Área de estudio', 'AREA'), N('2.1.2', 'Área de influencia', 'AREA'),
    N('2.1.3', 'Características físicas que influirán en el diseño, la demanda y los costos', 'AREA'),
    N('2.1.4', 'Disponibilidad del recurso hídrico en el área de estudio', 'AREA'), N('2.1.5', 'Peligros que pueden ocurrir en el área de estudio', 'AREA'),
    N('2.2', 'Diagnóstico de la unidad productora de los servicios de saneamiento', 'UPAP'), N('2.2.1', 'Identificación de la unidad productora del servicio', 'UPAP'),
    N('2.2.2', 'Diagnóstico de la UP del servicio de agua potable', 'UPAP'), N('2.2.3', 'Diagnóstico de la UP de alcantarillado sanitario', 'UPAS'),
    N('2.2.4', 'Diagnóstico de la UP de tratamiento de aguas residuales', 'UPAS'), N('2.2.5', 'Diagnóstico de la UP de disposición sanitaria de excretas', 'UPAS'),
    N('2.2.6', 'Exposición de la UP frente a los peligros identificados', 'PELI'), N('2.2.7', 'Vulnerabilidad por factores de fragilidad y resiliencia', 'PELI'),
    N('2.2.8', 'Diagnóstico de la gestión operativa del servicio', 'GEST'),
    N('2.3', 'Diagnóstico de la población del área de influencia', 'POBL'), N('2.3.1', 'Características de la población del área de influencia', 'POBL'),
    N('2.3.2', 'Población con y sin acceso al servicio actual', 'POBL'), N('2.3.3', 'Diagnóstico de involucrados', 'POBL'),
    N('2.4', 'Problema central, causas y efectos', 'POBL'), N('2.5', 'Planteamiento del proyecto', 'POBL'), N('2.5.1', 'Objetivo del proyecto', 'POBL'),
    N('2.5.2', 'Medios fundamentales y fines', 'POBL'), N('2.5.3', 'Planteamiento de alternativas de solución', 'POBL'),
    N('2.6', 'Aporte al cierre de brecha y vinculación al indicador', 'POBL'), N('2.6.1', 'Brecha de cobertura', 'POBL'), N('2.6.2', 'Brecha de calidad', 'POBL'),
    N('3', 'Formulación', 'DEMA', pat=r'III\. Formulaci'), N('3.1', 'Horizonte de evaluación', 'DEMA'), N('3.2', 'Estimación de la demanda', 'DEMA'),
    N('3.2.1', 'Parámetros y supuestos para la proyección de la demanda de agua y alcantarillado', 'DEMA'), N('3.2.2', 'Estimación y proyección de la demanda de agua potable', 'DEMA'),
    N('3.2.3', 'Estimación y proyección de la demanda de alcantarillado sanitario', 'DEMA'), N('3.2.4', 'Estimación de la demanda de disposición sanitaria de excretas', 'DEMA'),
    N('3.3', 'Estimación de la oferta', 'OFER'), N('3.3.1', 'Oferta de agua potable', 'OFER'), N('3.3.2', 'Oferta de alcantarillado y tratamiento de aguas residuales', 'OFER'),
    N('3.3.3', 'Oferta de disposición sanitaria de excretas', 'OFER'), N('3.4', 'Balance oferta - demanda', 'OFER'),
    N('3.5', 'Descripción de la alternativa técnica', 'ALTE'), N('3.5.1', 'Análisis técnico de la alternativa seleccionada', 'ALTE'), N('3.5.2', 'Metas físicas de los sistemas', 'ALTE'),
    N('3.6', 'Costos de inversión', 'INVE'), N('3.6.1', 'Costos de inversión a precios de mercado', 'INVE'), N('3.6.2', 'Costos de inversión a precios de mercado por tipo de servicio', 'INVE'),
    N('3.6.3', 'Cronograma de ejecución física', 'INVE'), N('3.6.4', 'Cronograma de ejecución financiera', 'INVE'),
    N('3.7', 'Costos de operación y mantenimiento', 'OYM'), N('3.7.1', 'Costos de operación y mantenimiento del sistema de agua potable', 'OYM'),
    N('3.7.2', 'Costos de operación y mantenimiento de los sistemas de saneamiento', 'OYM'), N('3.7.3', 'Costos incrementales de operación y mantenimiento', 'OYM'),
    N('3.8', 'Flujo de costos incrementales a precios de mercado', 'FLUJ'),
    N('4', 'Evaluación social', 'BENE', pat=r'IV\. Evaluaci'), N('4.1', 'Beneficios sociales', 'BENE'), N('4.1.1', 'Estimación de la curva de demanda de agua', 'BENE'),
    N('4.1.2', 'Beneficios de los nuevos y antiguos usuarios', 'BENE'), N('4.2', 'Costos sociales', 'PSOC'), N('4.2.1', 'Costos de inversión a precios sociales', 'PSOC'),
    N('4.2.2', 'Costos de inversión a precios sociales por tipo de servicio', 'PSOC'), N('4.3', 'Costos de operación y mantenimiento a precios sociales', 'PSOC'),
    N('4.4', 'Estimación de indicadores de rentabilidad social', 'EVAL'), N('4.4.1', 'Evaluación social costo-beneficio del agua potable', 'EVAL'),
    N('4.4.2', 'Evaluación social costo-efectividad del saneamiento', 'EVAL'), N('4.5', 'Costo per cápita según componente', 'EVAL'),
    N('4.6', 'Sostenibilidad', 'SOST'), N('4.6.1', 'Cálculo de la tarifa media a largo plazo', 'SOST'), N('4.6.2', 'Responsable de la operación y mantenimiento del proyecto', 'SOST'),
    N('4.7', 'Modalidad de ejecución y fuente de financiamiento', 'SOST'), N('4.8', 'Gestión integral de los riesgos', 'SOST'), N('4.9', 'Impacto ambiental', 'SOST'),
    N('4.10', 'Resumen del proyecto: matriz del marco lógico', 'MML'), N('4.11', 'Conclusiones y recomendaciones', 'MML'), N('4.12', 'Anexos', 'MML'),
]
# Partes de un numeral (una por cuadro, sistema o alternativa): id, título, filas en la hoja principal. Su texto es
# el del numeral que las contiene. Las que el instructivo no titula (2.5.4, 4.4.3) también van aquí, con su padre.
PARTES = [
    ('1.1.A', 'Institucionalidad: Unidad Formuladora (UF)', 8, 13), ('1.1.B', 'Institucionalidad: Unidad Ejecutora de Inversiones (UEI) recomendada', 15, 19),
    ('1.3.A', 'Nombre del proyecto', 27, 29), ('1.3.B', 'Naturaleza y objeto de intervención', 30, 35), ('1.3.C', 'Localización', 36, 48),
    ('2.2.2.A', 'Fuentes hídricas de cada UP de agua potable'), *[(f'2.2.2.B.{n}', f'Situación actual: activos de la UP de agua potable {n} (la {n}.ª de 2.2.2 A)') for n in (1, 2, 3)],
    ('2.2.3.A', 'Alcantarillado: área donde se ubica la UP e identificación del servicio'), *[(f'2.2.3.B.{n}', f'Situación actual: activos de la UP de alcantarillado {n}') for n in (1, 2)],
    ('2.2.4.A', 'Tratamiento de aguas residuales: área de la UP y tipo de tratamiento'), ('2.2.4.B', 'Características del cuerpo receptor'),
    *[(f'2.2.4.C.{n}', f'Situación actual: activos de la UP de tratamiento {n}') for n in (1, 2)],
    ('2.2.5.A', 'Disposición de excretas: características del área donde se ubica la UP'), ('2.2.5.B', 'Situación actual de la disposición sanitaria de excretas'),
    ('2.2.8.A', 'Gestión actual de los servicios'), ('2.2.8.B', 'Continuidad y calidad del servicio de agua potable'), ('2.2.8.C', 'Mantenimiento de las UP de los servicios'),
    ('2.2.8.C.1', 'Mantenimiento: sistema de agua potable'), ('2.2.8.C.2', 'Mantenimiento: sistema de alcantarillado sanitario'),
    ('2.2.8.C.3', 'Mantenimiento: sistema de tratamiento de aguas residuales'), ('2.2.8.C.4', 'Mantenimiento: sistema de disposición sanitaria de excretas'),
    ('2.3.1.A', 'Población: información general'), ('2.3.1.B', 'Información de cada centro poblado urbano'), ('2.3.1.C', 'Información de consumo de los no conectados'),
    ('2.3.2.A', 'Población con y sin acceso al servicio de agua potable'), ('2.3.2.B', 'Población con y sin acceso al servicio de saneamiento'),
    ('2.4.A', 'Problema central'), ('2.4.B', 'Causas y efectos'), ('2.5.3.1', 'Descripción de las acciones (Alternativa 1)'), ('2.5.3.2', 'Descripción de las acciones (Alternativa 2)'),
    ('2.5.4', 'Análisis de las alternativas posibles y sustento si es una sola'),
    ('3.2.1.A', 'Parámetros de la demanda sin y con proyecto'), ('3.2.1.B', 'Conexiones actuales por categoría de usuario'), ('3.2.1.C', 'Consumo por conexión según categoría de usuario'),
    ('3.4.1', 'Balance oferta - demanda de agua potable'),
    *[(f'3.5.1.{s}', f'Análisis técnico: {t}') for s, t in zip('ABCD', ['agua potable', 'alcantarillado sanitario', 'tratamiento de aguas residuales', 'saneamiento básico (UBS)'])],
    *[(f'3.5.2.{s}', f'Metas físicas: {t}') for s, t in zip('ABCDE', ['agua potable', 'alcantarillado sanitario', 'tratamiento de aguas residuales', 'saneamiento básico (UBS)', 'intangibles'])],
    *[(f'{n}.{s}', f'{que}: {t}') for n, que in (('3.6.1', 'Costo de inversión'), ('3.6.3', 'Cronograma físico'), ('3.6.4', 'Cronograma financiero'))
      for s, t in zip('ABCDEF', ['agua potable', 'alcantarillado sanitario', 'tratamiento de aguas residuales', 'saneamiento básico (UBS)', 'intangibles',
                                 'estudio definitivo, supervisión, gestión y liquidación' + (' (y control concurrente)' if n == '3.6.1' else '')])],
    ('3.6.1.G', 'Porcentajes de gastos generales, utilidad e IGV'), ('3.6.3.G', 'Periodicidad de los cronogramas'),
    ('3.7.1.A', 'O&M de agua potable: administración y operación'), ('3.7.1.B', 'O&M de agua potable: mantenimiento rutinario'), ('3.7.1.C', 'O&M de agua potable: mantenimiento periódico'),
    ('3.7.1.D', 'O&M de agua potable: costos variables (desinfectante)'), ('3.7.2.A', 'O&M de alcantarillado y tratamiento: operación'),
    ('3.7.2.B', 'O&M de alcantarillado y tratamiento: mantenimiento rutinario'), ('3.7.2.C', 'O&M de alcantarillado y tratamiento: mantenimiento periódico'),
    ('3.7.2.D', 'Saneamiento básico: mantenimiento rutinario por UBS'), ('3.7.2.E', 'Saneamiento básico: mantenimiento periódico por UBS'), ('3.7.2.F', 'Saneamiento básico: cantidad de UBS'),
    ('4.1.1.A', 'Primer punto de la curva de demanda: los no conectados'), ('4.1.1.B', 'Segundo punto de la curva de demanda: los conectados'),
    ('4.1.2.A', 'Beneficios adicionales por año'),
    *[(f'4.2.1.{s}', f'Inversión a precios sociales: {t}') for s, t in zip('ABCDEF', ['agua potable', 'alcantarillado', 'tratamiento de aguas residuales', 'disposición de excretas',
                                                                                  'capacitaciones (intangibles)', 'estudio definitivo, supervisión, gestión y liquidación'])],
    ('4.3.1', 'O&M del agua potable a precios sociales'), ('4.3.1.A', 'O&M social del agua: administración y operación'), ('4.3.1.B', 'O&M social del agua: mantenimiento rutinario'),
    ('4.3.1.C', 'O&M social del agua: mantenimiento periódico'), ('4.3.1.D', 'O&M social del agua: desinfectante'), ('4.3.2', 'O&M del saneamiento a precios sociales'),
    ('4.3.2.A', 'O&M social de alcantarillado y tratamiento: operación'), ('4.3.2.B', 'O&M social de alcantarillado y tratamiento: mantenimiento rutinario'),
    ('4.3.2.C', 'O&M social de alcantarillado y tratamiento: mantenimiento periódico'), ('4.3.2.D', 'O&M social de las UBS: mantenimiento rutinario'),
    ('4.3.2.E', 'O&M social de las UBS: mantenimiento periódico'), ('4.3.3', 'O&M incremental a precios sociales'),
    ('4.4.3', 'Resumen de indicadores de rentabilidad social'), ('4.4.3.A', 'Resumen de indicadores (Alternativa 2)'), ('4.4.3.B', 'Resumen de indicadores (Alternativa 3)'),
    ('4.6.1.A', 'Reposición de equipos por año'), ('4.7.A', 'Modalidad de ejecución'), ('4.7.B', 'Fuente de financiamiento'),
    ('4.9.A', 'Impacto ambiental durante la ejecución'), ('4.9.B', 'Impacto ambiental durante el funcionamiento'),
    ('4.10.A', 'Marco lógico: indicadores del fin, propósito y componentes'), ('4.10.B', 'Marco lógico: acciones'),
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
            m = re.match(r"^(?:'?(.+?)'?!)?\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$", f)
            assert m, (ws.title, celda, f)
            hoja = self.wb[m.group(1)] if m.group(1) else ws
            vals = [hoja[f'{m.group(2)}{r}'].value for r in range(int(m.group(3)), int(m.group(5) or m.group(3)) + 1)]
            return [str(v) for v in vals if v not in (None, '')]
        return None


REGLA = {'n': {'tipo': 'numero', 'detalle': 'Número'},
         'p': {'tipo': 'numero', 'detalle': 'Porcentaje con su signo: «12 %» (la celda guarda 0.12)', 'porcentaje': True},
         'f': {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}, 't': None}
# Rótulo de la base que el título de la lista ocupa como una opción más (no es una opción válida).
NO_ES_OPCION = {'Naturaleza de acción', 'Frecuencia'}


def fmt(v):
    return str(int(v)) if isinstance(v, float) and v.is_integer() else str(v).strip()


def campo(base, ws, celda, seccion, etiqueta, columna, tipo, codigo=None):
    c = ws[celda]
    assert c.protection.locked is False, f'{ws.title}!{celda} está bloqueada en la base'
    assert c.data_type != 'f', f'{ws.title}!{celda} tiene fórmula'
    rango, fila_fin, col_fin = base.rango_de(ws, celda)
    col, fila = coordinate_from_string(celda)
    vals = base.lista(ws, celda)
    if vals is not None:
        # Las opciones van literales (con sus espacios): es lo que la celda guarda.
        val = {'tipo': 'lista', 'valores': [v for v in vals if v not in NO_ES_OPCION]}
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
        if lineas[ini].strip() and not lineas[ini + 1].strip():
            ini += 1  # el título ocupa dos líneas
        texto = limpio(lineas[ini:pos[k + 1] if k + 1 < len(pos) else len(lineas)])
        if nid == '1':
            i = next(i for i, l in enumerate(lineas) if 'Consideraciones Generales' in l)
            texto = limpio(lineas[i:pos[0]]) + '\n\n' + texto  # ámbito de aplicación de la FTE
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{texto}\n', encoding='utf-8', newline='\n')
        secciones.append({'id': nid, 'titulo': titulo, 'padre': padre_de(nid, ids), 'archivo': archivo, 'caracteres': len(texto), 'filaIni': f1, 'filaFin': f2})
    por_id = {s['id']: s for s in secciones}
    for nid, titulo, *fs in PARTES:
        assert nid not in por_id, nid
        padre = padre_de(nid, ids)
        texto_de = padre_de(nid, por_id)
        s = {'id': nid, 'titulo': titulo, 'padre': padre, 'archivo': por_id[texto_de]['archivo'], 'caracteres': por_id[texto_de]['caracteres'],
             'filaIni': fs[0] if fs else 0, 'filaFin': fs[1] if fs else 0}
        por_id[nid] = s
        secciones.append(s)
    return sorted(secciones, key=lambda s: orden(s['id']))


def filas_de_numerales(ws, titulos):
    """Numeral → (primera, última fila) en su hoja, por los títulos del formato («3.6.4 CRONOGRAMA…» en la columna C)."""
    ini = []
    for f in range(1, ws.max_row + 1):
        m = re.match(r'\s*(\d(?:\.\d+)+)', str(ws.cell(f, 3).value or ''))
        if m and m.group(1) in titulos and m.group(1) not in [n for n, _ in ini]:
            ini.append((m.group(1), f))
    return {n: (f, ini[i + 1][1] - 1 if i + 1 < len(ini) else ws.max_row) for i, (n, f) in enumerate(ini)}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = Base(XLSX)
    secciones = escribir_instructivo()
    titulos = {s['id']: s['titulo'] for s in secciones}
    # Los activos de cada hoja de apoyo también tienen su texto: el de los numerales que contiene.
    for cod, hoja, titulo, _ in ANEXOS:
        propios = [n for n in NUMERALES if n[2] == cod]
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
        faltan = libres - {c['celda'] for c in cs}
        assert not faltan, (hoja, 'celdas de ingreso sin campo', sorted(faltan)[:20])
        return cs

    campos = lista(PRINCIPAL, aspectos())
    anexos = {'hojas': []}
    for cod, hoja, titulo, f in ANEXOS:
        cs = lista(hoja, (f(base.wb[hoja]) if f is poblacion else f()) if f else [], cod)
        usadas = list(dict.fromkeys(c['seccion'] for c in cs))
        propios = [n[0] for n in NUMERALES if n[2] == cod]
        bloques = sorted({*usadas, *propios, *[a for u in usadas for a in (padre_de(u, titulos),) if a]}, key=orden)
        # Filas de cada numeral: así la revisión dice de qué numeral es un control o un error de fórmula de estas hojas.
        fs = filas_de_numerales(base.wb[hoja], titulos)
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
