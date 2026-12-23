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
INSTRUCTIVO = SALIDA.parents[1] / 'texto' / '2_INSTRUCTIVO_FTE_SANEAMIENTO_RURAL_MVCS.txt'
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


# Los sistemas van en el orden del formato rural: agua, saneamiento básico (UBS), alcantarillado, tratamiento.
SISTEMAS = ['Agua potable', 'Saneamiento básico (UBS)', 'Alcantarillado sanitario', 'Tratamiento de aguas residuales']
UTM = lambda e, n: {e: ('Coordenadas UTM: Este', 't'), n: ('Coordenadas UTM: Norte', 't')}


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
    out += [('D39', '1.3.C', 'Localización 1', 'Departamento', 't'), ('G39', '1.3.C', 'Localización 1', 'Provincia', 't'),
            ('K39', '1.3.C', 'Localización 1', 'Distrito', 't')]
    out += tabla('1.3.C', [(39, 42)], {'N': ('Centro poblado', 't'), 'R': ('Ubigeo del centro poblado (10 dígitos)', 't')},
                 lambda k, f: f'Localización {k}')
    out.append(('C45', '1.3.C', 'Otros centros poblados que interviene el proyecto (si son más de cuatro; del mismo distrito)', '', 't'))
    return out


# ---------------------------------------------------------------- II. Identificación
def area():
    zona = 'zona geográfica (Costa, Sierra, Selva Baja o Selva Alta)'
    out = [('AF12', '2.1.1', f'Área de estudio: {zona}', '', 't'), ('AF20', '2.1.2', f'Área de influencia: {zona}', '', 't')]
    out += [(f'X{19 + k}', '2.1.2', f'Área de influencia, centro poblado {k}: localidad o sector (cuando corresponda)', '', 't') for k in range(1, 5)]
    out.append(('C26', '2.1.2', 'Otras localizaciones del área de influencia o de estudio que no entran en el cuadro (más de cuatro)', '', 't'))
    out += tabla('2.1.3', [(32, 35)], {'N': ('Tipo de suelo', 't'), 'Q': ('Altitud (m.s.n.m.)', 'n'), 'U': ('Temperatura (°C)', 't'),
                                       'W': ('Precipitación (mm)', 't'), 'Z': ('Humedad (%)', 't'), 'AD': ('Fuente de información', 't')},
                 lambda k, f: f'Centro poblado {k} (el de la localización {k} de 1.3)')
    out += tabla('2.1.4', [(40, 47)], {
        'C': ('Nombre de la fuente de agua', 't'), 'I': ('Fecha de aforo', 'f'), 'K': ('Q aforado (l/s)', 'n'),
        'L': ('Q mínimo estimado (l/s)', 'n'), 'M': ('Cota referencial (m.s.n.m.)', 'n'), **UTM('O', 'Q'),
        'T': ('Uso actual', 't'), 'W': ('¿Cuenta con libre disponibilidad? (SI/NO)', 't'),
        'X': ('Documento de libre disponibilidad', 't'), 'AB': ('Calidad del agua (parámetros que superan los LMP)', 't')},
        lambda k, f: f'Fuente de agua {k}')
    out.append(('O50', '2.1.4', '¿El análisis de las fuentes determina que se necesita tratamiento? (SI/NO)', '', 't'))
    out += tabla('2.1.5', [(56, 61)], {
        'C': ('Peligro', 't'), 'G': ('¿Hay antecedentes de ocurrencia? (SI/NO)', 't'), 'H': ('Frecuencia', 't'), 'L': ('Intensidad', 't'),
        'O': ('Grado de peligro', 't'), 'S': ('¿Hay información de cambios futuros o nuevos peligros? (Si/No)', 't'),
        'T': ('Características de los cambios o los nuevos peligros', 't')}, lambda k, f: f'Peligro {k}')
    return out


def up_agua():
    out = tabla('2.2.1', [(11, 26)], {
        'E': ('Servicio', 't'), 'L': ('Unidad Productora (sistema)', 't'), 'Q': ('Código de la UP (si el Sector lo definió)', 't'),
        **UTM('T', 'U'), 'W': ('Centro poblado, localidad o sector que atiende la UP', 't'),
        'AA': ('¿En Área Natural Protegida o zona de amortiguamiento? (SI/NO)', 't'), 'AE': ('¿En zona de restos arqueológicos? (SI/NO)', 't'),
        'AH': ('¿Zona inundable? (SI/NO)', 't')}, lambda k, f: f'Unidad productora {k}')
    out += tabla('2.2.2.A', [(33, 37)], {
        'L': ('N.° de fuentes hídricas de la UP', 'n'), 'N': ('Tipo de fuente hídrica', 't'), 'Q': ('Nombre de las fuentes hídricas', 't'),
        'AA': ('Tipo de sistema de agua potable', 't')}, lambda k, f: f'UP de agua potable {k} (la de la fila {k} de 2.2.1)')
    cols = {'C': ('Activo del sistema de agua potable', 't'), 'H': ('Unidad física: U.M.', 't'), 'I': ('Unidad física: cantidad', 'n'),
            'K': ('Dimensión física: U.M.', 't'), 'L': ('Dimensión física: cantidad', 'n'), 'M': ('Antigüedad (años)', 'n'), 'N': ('Estado', 't'),
            'O': ('¿Operativo? (Si/No)', 't'), 'Q': ('Nombre del lugar donde se ubica', 't'),
            'T': ('¿Documento que acredite la disponibilidad del terreno?', 't'), **UTM('V', 'X'), 'Z': ('Descripción del estado actual', 't')}
    for n, t in ((1, (44, 52)), (2, (67, 86))):
        out += tabla(f'2.2.2.B.{n}', [t], cols, lambda k, f, n=n: f'UP de agua {n} · Activo {k}')
    out += tabla('2.2.3.A', [(160, 163)], {
        'C': ('Nombre de la UP (centro poblado o localidad)', 't'), 'J': ('¿Presencia de nivel freático? (Si/No)', 't'), 'M': ('¿Zona inundable? (Si/No)', 't'),
        'N': ('Tasa de percolación (min/cm)', 'n'), 'P': ('Características del suelo', 't')}, lambda k, f: f'UP de saneamiento básico {k}')
    cols = {'C': ('Tipo de sistema de saneamiento básico', 't'), 'K': ('Cantidad', 'n'), 'M': ('Material', 't'), 'O': ('Antigüedad (años)', 'n'),
            'Q': ('Estado', 't'), 'S': ('¿Cuántas se encuentran operativas?', 'n'), 'X': ('Diagnóstico del estado actual', 't')}
    for n, a in enumerate((168, 173, 178, 183), 1):
        out += tabla(f'2.2.3.B.{n}', [(a, a + 3)], cols, lambda k, f, n=n: f'{n}.º centro poblado con letrinas o UBS · Tipo {k}')
    return out


def up_saneamiento():
    act = lambda k, f: f'Activo {k}'
    suelo = {'H': ('Tipo de suelo', 't'), 'I': ('¿Presencia de nivel freático? (SI/NO)', 't'), 'J': ('¿Presencia de falla geológica? (SI/NO)', 't'),
             'K': ('Antigüedad (años)', 'n'), 'L': ('¿Operativo? (SI/NO)', 't'), 'M': ('Estado', 't'), **UTM('N', 'O'), 'P': ('Descripción del estado actual', 't')}
    out = tabla('2.2.4.A', [(11, 14)], {'C': ('Unidad productora', 't'), 'E': ('Centro poblado', 't'), 'F': ('Capacidad de diseño (l/s)', 'n'),
                                        'G': ('Volumen de producción (l/s)', 'n'), **suelo}, lambda k, f: f'UP de alcantarillado {k}')
    cols = {'C': ('Activo de la UP', 't'), 'F': ('Unidad física: U.M.', 't'), 'G': ('Unidad física: cantidad', 'n'), 'H': ('Dimensión física: U.M.', 't'),
            'I': ('Dimensión física: cantidad', 'n'), 'J': ('Antigüedad (años)', 'n'), 'K': ('¿Operativo? (SI/NO)', 't'), 'L': ('Estado', 't'),
            'M': ('¿Documento que acredite la disponibilidad del terreno?', 't'), **UTM('N', 'O'), 'P': ('Descripción del estado actual', 't')}
    out += tabla('2.2.4.B.1', [(20, 29)], cols, act) + tabla('2.2.4.B.2', [(31, 40)], cols, act)
    out += tabla('2.2.5.A', [(47, 50)], {
        'C': ('Tipo de tratamiento', 't'), 'D': ('Opción tecnológica de tratamiento', 't'), 'E': ('Centro poblado', 't'),
        'F': ('Capacidad de diseño (l/s)', 'n'), 'G': ('Volumen tratado (l/s)', 'n'), **suelo}, lambda k, f: f'Planta o sistema de tratamiento {k}')
    out += tabla('2.2.5.B', [(55, 58)], {
        'C': ('Nombre del cuerpo receptor', 't'), 'E': ('Centro poblado', 't'), 'F': ('Volumen de agua residual vertida', 'n'),
        'G': ('Volumen de agua residual tratada', 'n'), 'H': ('¿Las aguas vertidas cumplen los LMP? (SI/NO)', 't'),
        'I': ('¿Las aguas vertidas cumplen los ECA? (SI/NO)', 't'), **UTM('J', 'K'), 'L': ('Descripción del estado actual', 't')},
        lambda k, f: f'Cuerpo receptor {k}')
    cols = {**cols, 'F': ('Capacidad: U.M.', 't'), 'G': ('Capacidad: cantidad', 'n')}  # aquí el formato no dice «Unidad física»
    return out + tabla('2.2.5.C', [(64, 70)], cols, act)


def peligros():
    out = tabla('2.2.6', [(10, 15)], {'G': ('Grado de exposición bajo: marcar X', 't'), 'I': ('Grado de exposición medio: marcar X', 't'),
                                      'K': ('Grado de exposición alto: marcar X', 't'), 'M': ('UP expuesta al peligro', 't')},
                lambda k, f: f'Peligro {k} (el de la fila {k} de 2.1.5)')
    out += tabla('2.2.7', [(23, 38)], {
        'I': ('Factor de fragilidad: tipo de construcción', 't'), 'K': ('Factor de fragilidad: aplicación de normas de construcción', 't'),
        'M': ('Factor de resiliencia: capacidad de los operadores para responder ante un evento natural', 't'),
        'O': ('Factor de resiliencia: capacidad de respuesta de la organización ante una contingencia', 't'),
        'Q': ('Factor de resiliencia: capacidad financiera de la entidad para la respuesta', 't'),
        'S': ('Factor de resiliencia: existencia de recursos financieros para la respuesta', 't')},
        lambda k, f: f'Grado de vulnerabilidad de la unidad productora {k} de 2.2.1')
    return out


def gestion():
    cols = {'C': ('Unidad productora (sistema)', 't'), 'E': ('Operador del servicio', 't'), 'F': ('¿Cuenta con un plan operativo? (SI/NO)', 't'),
            'G': ('¿Dispone de personal, materiales y equipos? (SI/NO)', 't'), 'H': ('Cobertura del servicio (%)', 'p'), 'I': ('Costo de O&M (S/ por mes)', 'n'),
            'J': ('Cuota familiar (S/ por mes)', 'n'), 'K': ('¿Cuenta con subsidio? (SI/NO)', 't'), 'L': ('Conexiones existentes: domésticas', 'n'),
            'M': ('Conexiones existentes: comerciales', 'n'), 'N': ('Conexiones existentes: estatales', 'n'), 'O': ('Conexiones existentes: sociales', 'n'),
            'Q': ('Restricciones o limitaciones para la operación y mantenimiento', 't')}
    out = []
    for n, a in enumerate((12, 17, 22, 27), 1):
        out += tabla(f'2.2.8.A.{n}', [(a, a + 3)], cols, lambda k, f, n=n: f'Centro poblado {n} · Sistema {k}')
    out += filas('2.2.8.B', {35: 'Continuidad: población con agua por red pública las 24 horas y 7 días a la semana (personas)',
                             36: 'Calidad: viviendas con cloro residual ≥ 0.5 mg/l en el agua'}, {c: (f'Centro poblado {k}', 'n') for k, c in enumerate('EFGH', 1)})
    cols = {'G': ('Mantenimiento preventivo que realiza el operador', 't'), 'H': ('Mantenimiento correctivo que realiza el operador', 't'),
            'I': ('Frecuencia del mantenimiento realizado', 't'), 'J': ('Fecha del último mantenimiento realizado', 'f'), 'K': ('Acciones de mantenimiento realizado', 't')}
    for s, t in ((1, (44, 63)), (2, (65, 84))):
        out += tabla(f'2.2.8.C.1.{s}', [t], {'C': ('Componente (Producción o Distribución)', 't'), 'E': ('Activo que recibe mantenimiento', 't'), **cols}, lambda k, f, s=s: f'UP de agua {s} · Activo {k}')
    for s, a in enumerate((90, 96, 102, 108), 1):
        out += tabla(f'2.2.8.C.2.{s}', [(a, a + 4)], {'C': ('Tipo de Unidad Básica de Saneamiento', 't'), **cols}, lambda k, f, s=s: f'{s}.º centro poblado con letrinas o UBS · Tipo {k}')
    for sec, t in (('3.1', (118, 127)), ('3.2', (129, 138)), ('4.1', (144, 150)), ('4.2', (152, 158))):
        out += tabla(f'2.2.8.C.{sec}', [t], {'C': ('Activo que recibe mantenimiento', 't'), **cols}, lambda k, f, sec=sec: f'{"Alcantarillado" if sec[0] == "3" else "Tratamiento de aguas residuales"} {sec[2]} · Activo {k}')
    return out


SISTEMAS_CAUSAS = {'F': 'infraestructura del sistema de agua potable', 'J': 'infraestructura del sistema de saneamiento básico (UBS)',
                   'N': 'infraestructura del sistema de alcantarillado sanitario', 'R': 'infraestructura del sistema de tratamiento de aguas residuales',
                   'V': 'gestión de los servicios'}


def poblacion(ws):
    out = [('N11', '2.3.1.A', 'Año base de la información (año 0)', '', 'n')]
    out += [('L20', '2.3.1.A', 'N.° de instituciones educativas (unidades: locales, no alumnos)', 'Valor', 'n'),
            ('L21', '2.3.1.A', 'N.° de otras instituciones estatales o sociales usuarias (unidades: locales, no personas)', 'Valor', 'n'),
            ('L22', '2.3.1.A', 'Tasa de crecimiento poblacional (% anual)', 'Valor', 'p')]
    out += [(f'N{f}', '2.3.1.A', re.sub(r'\s+', ' ', ws[f'C{f}'].value).strip(), 'Fuente', 't') for f in range(14, 23)]
    out += tabla('2.3.1.B', [(27, 30)], {'H': ('Población (personas)', 'n'), 'J': ('Viviendas (unidades)', 'n'),
                                         'L': ('Ingreso promedio mensual familiar (S/)', 'n'), 'N': ('Fuente de información', 't')},
                 lambda k, f: f'Centro poblado {k} (el de la localización {k} de 1.3)')
    out += filas('2.3.1.C', {38 + i: f'Acarreo de agua: {p}' for i, p in enumerate(['madre', 'padre', 'hijos mayores', 'hijos menores'])},
                 {'F': ('Tiempo de acarreo por viaje (min)', 'n'), 'H': ('N.° de viajes por día', 'n'), 'J': ('N.° de baldes por viaje', 'n'),
                  'L': ('Capacidad del balde (litros)', 'n')})
    for s, r, que in (('2.3.2.A', 51, 'agua potable'), ('2.3.2.B', 61, 'saneamiento (UBS o alcantarillado)')):
        out += tabla(s, [(r, r + 3)], {'L': ('Población con acceso al servicio', 'n'), 'R': ('Viviendas con conexión o acceso al servicio', 'n')},
                     lambda k, f, que=que: f'{que[0].upper()}{que[1:]}, centro poblado {k}')
    out += tabla('2.3.3', [(71, 77)], {'C': ('Involucrado', 't'), 'G': ('Posición', 't'), 'J': ('Interés', 't'), 'N': ('Estrategia', 't'), 'R': ('Compromiso', 't')},
                 lambda k, f: f'Involucrado {k}')
    out.append(('F82', '2.4.A', 'Problema central', '', 't'))
    for c, s in SISTEMAS_CAUSAS.items():
        out.append((f'{c}85', '2.4.B', f'Encabezado de la columna de causas: {s}', '', 't'))
        out.append((f'{c}87', '2.4.B', f'Causa directa: {s}', '', 't'))
        out += [(f'{c}{f}', '2.4.B', f'Causa indirecta {f - 89}: {s}', '', 't') for f in range(90, 94)]
    out += [('F95', '2.4.B', 'Efectos directos', '', 't'), ('F101', '2.5.1', 'Objetivo central', '', 't')]
    for c, s in SISTEMAS_CAUSAS.items():
        out.append((f'{c}105', '2.5.2', f'Medio de primer nivel: {s}', '', 't'))
        out += [(f'{c}{f}', '2.5.2', f'Medio fundamental {f - 107}: {s}', '', 't') for f in range(108, 112)]
    out.append(('F113', '2.5.2', 'Fin específico', '', 't'))
    for n, r in ((1, 118), (2, 121)):
        out += filas(f'2.5.3.{n}', {r + i: f'Fila {i + 1}' for i in range(3)},
                     {'D': (f'Servicio · alternativa {n}', 't'), 'J': (f'Nombre de la UP · alternativa {n}', 't'),
                      'P': (f'Descripción de la alternativa (acciones) · alternativa {n}', 't')})
    out.append(('C128', '2.5.4', 'Análisis de las alternativas posibles y, si solo se plantea una, el sustento', '', 't'))
    brecha = 'Contribución del proyecto al cierre de la brecha (d), no mayor que la brecha (c)'
    return out + [
        ('S139', '2.6.1', 'Cobertura de agua potable: personas sin acceso que atiende el proyecto', brecha, 'n'),
        ('S140', '2.6.1', 'Cobertura de saneamiento (alcantarillado u otra disposición de excretas): personas sin acceso que atiende el proyecto', brecha, 'n'),
        ('S144', '2.6.2', 'Calidad, cloro residual: viviendas que pasarán a tener cloro residual ≥ 0.5 mg/l', brecha, 'n'),
        ('S146', '2.6.2', 'Calidad, continuidad: personas que pasarán a tener agua las 24 horas y 7 días a la semana', brecha, 'n')]


# ---------------------------------------------------------------- III. Formulación
def anio(k):
    return 'Año base' if k == 0 else f'Año {k - 1}'


def demanda():
    out = [('F8', '3.1', 'Fase de ejecución (meses, incluido el expediente técnico)', '', 'n')]
    sin, con = 'Sin proyecto', 'Con proyecto'
    out.append(('J25', '3.2.1.A', 'Cobertura de agua potable (% de la población)', con, 'p'))
    nom = {26: ('Cobertura de disposición sanitaria de excretas, UBS (% de la población)', 'p'), 27: ('Cobertura de alcantarillado sanitario (% de la población)', 'p'),
           28: ('Dotación domiciliaria (l/hab/día)', 'n'), 29: ('Dotación estatal, consumo de una institución educativa (l/día)', 'n'),
           30: ('Regulación para el volumen de almacenamiento (%)', 'p'), 31: ('Demanda máxima diaria: coeficiente K1', 'n'),
           32: ('Demanda máxima horaria: coeficiente K2', 'n'), 33: ('Pérdidas de agua (%)', 'p'), 34: ('N.° de horas de servicio al día', 'n'),
           35: ('N.° de horas de bombeo al día', 'n'), 36: ('N.° de horas de reserva', 'n'), 37: ('Factor de contribución al sistema de alcantarillado (%)', 'p')}
    for f, (r, t) in nom.items():
        out.append((f'H{f}', '3.2.1.A', r, sin, t))
        if f != 29:  # con proyecto sale del cuadro de instituciones
            out.append((f'J{f}', '3.2.1.A', r, con, t))
    out += tabla('3.2.1.B', [(15, 17)], {'N': ('Institución educativa (nivel: inicial, primaria, secundaria…)', 't'), 'P': ('N.° de instituciones', 'n'),
                                         'Q': ('Cantidad de alumnos', 'n'), 'R': ('Consumo (l por alumno por día)', 'n')}, lambda k, f: f'Institución {k}')
    out += [(f'I{74 + k}', '3.2.3', f'UBS para otras conexiones (instituciones; no viviendas) · {anio(k)}', '', 'n') for k in range(22)]
    return out + [(f'I{103 + k}', '3.2.4', f'Alcantarillado, otras conexiones (instituciones; no viviendas) · {anio(k)}', '', 'n') for k in range(22)]


def oferta():
    cols = {'H': ('Capacidad actual', 'n'), 'J': ('Oferta optimizada (igual o mayor que la actual)', 'n')}
    agua = ['Fuente (l/s)', 'Captación (l/s)', 'Línea de impulsión (l/s)', 'Planta de tratamiento de agua (l/s)', 'Línea de conducción (l/s)',
            'Volumen de almacenamiento, reservorio (m3)', 'Línea de aducción (l/s)', 'Red de distribución (l/s)', 'Conexiones domiciliarias de agua (unidades)']
    san = ['UBS totales (unidades)', 'Conexiones domiciliarias de alcantarillado (unidades)', 'Volumen de tratamiento de aguas residuales (m3/día)']
    return filas('3.3.1', {11 + i: r for i, r in enumerate(agua)}, cols) + filas('3.3.2', {25 + i: r for i, r in enumerate(san)}, cols)


def alternativa():
    out = []
    for i, s in enumerate(SISTEMAS):
        sec = f'3.5.1.{"ABCD"[i]}'
        out.append((f'G{10 + 3 * i}', sec, f'{s}: factores empleados para elegir la localización', '', 't'))
        out.append((f'N{10 + 3 * i}', sec, f'{s}: planteamiento técnico de la alternativa', '', 't'))
        out += [(f'G{10 + 3 * i + j}', sec, f'{s}: factores empleados para elegir {a}', '', 't') for j, a in ((1, 'el tamaño'), (2, 'la tecnología'))]
    cols = {'C': ('Naturaleza de acción', 't'), 'E': ('Activo', 't'), 'G': ('Tipo de factor productivo', 't'),
            'I': ('Unidad física: U.M.', 't'), 'J': ('Unidad física: cantidad', 'n'), 'K': ('Dimensión física: U.M.', 't'),
            'L': ('Dimensión física: cantidad', 'n'), 'M': ('Tipo de tecnología', 't'),
            'O': ('Documento de disponibilidad de terreno o de arreglo institucional', 't')}
    for n, (tipo, t) in enumerate(((29, (30, 49)), (50, (51, 69)), (70, (71, 77))), 1):
        out.append((f'C{tipo}', f'3.5.2.A.{n}', f'Sistema de agua potable {n}: tipo de sistema (gravedad o bombeo, con o sin tratamiento)', '', 't'))
        out += tabla(f'3.5.2.A.{n}', [t], cols, lambda k, f, n=n: f'Sistema de agua potable {n} · Activo {k}')
    for s, ts in (('B', ((83, 87), (89, 93), (95, 99), (101, 105))), ('C', ((111, 120), (122, 131))), ('D', ((137, 143), (145, 150)))):
        for n, t in enumerate(ts, 1):
            de = {'B': 'UBS del centro poblado', 'C': 'Alcantarillado', 'D': 'Tratamiento de aguas residuales'}[s] + f' {n}'
            out += tabla(f'3.5.2.{s}.{n}', [t], cols, lambda k, f, de=de: f'{de} · Activo {k}')
    return out + tabla('3.5.2.E', [(155, 156)], {c: cols[c] for c in 'CEGIJKL'}, lambda k, f: f'Componente social {k}')


# Sistema: letra, nombre, fila del total, filas de 3.6.1, filas de 3.6.3 y fila(s) de fechas de 3.6.4.
SERV_INV = [('A', SISTEMAS[0], 11, (12, 29), (93, 110), (156, 156)), ('B', SISTEMAS[1], 30, (31, 41), (111, 121), (175, 175)),
            ('C', SISTEMAS[2], 42, (43, 53), (122, 132), (187, 187)), ('D', SISTEMAS[3], 54, (55, 60), (133, 138), (199, 199)),
            ('E', 'Intangibles', 61, (62, 65), (139, 142), (206, 209))]
INDIRECTOS = [(69, 144, 212, 'Elaboración del expediente técnico'), (70, 145, 213, 'Supervisión del expediente técnico'),
              (72, 147, 215, 'Supervisión de la obra'), (73, 148, 216, 'Supervisión del componente social'),
              (74, 149, 217, 'Gestión del proyecto'), (75, 150, 218, 'Liquidación')]


def inversion():
    out = [('O9', '3.6.1.G', 'Gastos generales (% del costo de inversión)', '', 'p'), ('P9', '3.6.1.G', 'Utilidad (% del costo de inversión; solo por contrata)', '', 'p'),
           ('R9', '3.6.1.G', 'Impuestos, IGV (% del subtotal; solo por contrata)', '', 'p')]
    cols = {'D': ('Naturaleza de acción', 't'), 'F': ('Activo', 't'), 'H': ('Unidad', 't'), 'I': ('Metrado', 'n'), 'J': ('Costo unitario (S/)', 'n')}
    ROTULO = {'A': 'Agua potable', 'B': 'UBS', 'C': 'Alcantarillado', 'D': 'Tratamiento de aguas residuales', 'E': 'Intangibles'}
    comp = lambda s: lambda k, f: f'{ROTULO[s]} · Activo {k}'
    for s, nom, tot, t, *_ in SERV_INV:
        if s != 'E':
            out += [(f'L{tot}', f'3.6.1.{s}', f'{nom}: mitigación de impacto ambiental, total del sistema (S/)', '', 'n'),
                    (f'M{tot}', f'3.6.1.{s}', f'{nom}: flete, total del sistema (S/)', '', 'n')]
        out += tabla(f'3.6.1.{s}', [t], cols, comp(s))
    out += filas('3.6.1.F', {f: r for f, _, _, r in INDIRECTOS}, {c: cols[c] for c in 'HIJ'})
    out += [('S78', '3.6.1.F', 'Costo de control concurrente (S/; no entra en la evaluación social)', '', 'n'),
            ('K91', '3.6.3.G', 'Periodicidad de los cronogramas (Mensual, Bimestral o Trimestral)', '', 't')]
    per = {c: (f'Meta física ejecutada · Periodo {k}', 'n') for k, c in enumerate('KLMNOPQR', 1)}
    fechas = {'I': ('Fecha de inicio', 'f'), 'J': ('Fecha de término', 'f')}
    # Los cuatro sistemas tienen una sola fecha de inicio y de término; los intangibles, una por fila.
    for s, nom, _, _, t, fin in SERV_INV:
        if s == 'E':
            out += tabla('3.6.3.E', [t], {**fechas, **per}, comp('E')) + tabla('3.6.4.E', [fin], fechas, comp('E'))
            continue
        out += [(f'{c}{t[0]}', f'3.6.3.{s}', f'{nom}: {n.lower()} de la ejecución física', '', 'f') for c, (n, _) in fechas.items()]
        out += tabla(f'3.6.3.{s}', [t], per, comp(s))
        out += [(f'{c}{fin[0]}', f'3.6.4.{s}', f'{nom}: {n.lower()} de la ejecución financiera', '', 'f') for c, (n, _) in fechas.items()]
    out += filas('3.6.3.F', {f: r for _, f, _, r in INDIRECTOS}, {**fechas, **per})
    return out + filas('3.6.4.F', {f: r for _, _, f, r in INDIRECTOS}, fechas)


RUBROS = ['Mano de obra calificada', 'Mano de obra semicalificada', 'Mano de obra no calificada', 'Herramientas', 'Materiales', 'Insumos',
          'Consumo de energía eléctrica']


def oym():
    def cols(costo):
        return {'E': ('Unidad de medida', 't'), 'F': ('Con proyecto: cantidad', 'n'), costo: ('Con proyecto: costo unitario (S/)', 'n'),
                'I': ('Con proyecto: frecuencia anual', 'n'), 'L': ('Sin proyecto: cantidad', 'n'), 'M': ('Sin proyecto: costo unitario (S/)', 'n'),
                'N': ('Sin proyecto: frecuencia anual', 'n')}
    out = []
    for sec, a, que, c in (('3.7.1.A', 13, 'Administración y operación', 'G'), ('3.7.1.B', 23, 'Mantenimiento rutinario', 'G'), ('3.7.1.C', 30, 'Mantenimiento periódico', 'G'),
                           ('3.7.2.A', 100, 'Mantenimiento rutinario de 1 UBS', 'H'), ('3.7.2.B', 107, 'Mantenimiento periódico de 1 UBS', 'H'),
                           ('3.7.2.D', 123, 'Operación', 'H'), ('3.7.2.E', 131, 'Mantenimiento rutinario', 'H'), ('3.7.2.F', 138, 'Mantenimiento periódico', 'H')):
        out += filas(sec, {a + i: f'{que}: {RUBROS[i].lower()}' for i in range(7 if a == 13 else 6)}, cols(c))
        if a == 30:
            out += [('F42', '3.7.1.D', 'Requerimiento de hipoclorito de calcio (kg por m3 de agua; dosis de 1.5 mg/l en el reservorio)', '', 'n'),
                    ('F43', '3.7.1.D', 'Precio del hipoclorito (S/ por kg)', '', 'n')]
        if a == 107:
            out += [('J114', '3.7.2.C', 'Cantidad de UBS', 'Con proyecto', 'n'), ('O114', '3.7.2.C', 'Cantidad de UBS', 'Sin proyecto', 'n')]
    return out


# ---------------------------------------------------------------- IV. Evaluación
def beneficio():
    out = [('O24', '4.1.2.A', 'Valor social del tiempo en el ámbito rural, propósito laboral (S/ por hora; Anexo N.° 11)', '', 'n'),
           ('O25', '4.1.2.A', 'Factor de corrección para propósito no laboral, adultos (Anexo N.° 11)', '', 'n'),
           ('O26', '4.1.2.A', 'Factor de corrección para propósito no laboral, menores (Anexo N.° 11)', '', 'n')]
    out += [(f'H{33 + i}', '4.1.2.B', f'Valor social del tiempo de quien acarrea (S/ por hora): {p}', '', 'n')
            for i, p in enumerate(['madre', 'padre', 'hijos mayores', 'hijos menores'])]
    return out + [(f'K{43 + k}', '4.1.2.C', f'Beneficios adicionales debidamente sustentados (S/ por año) · Año {k}', '', 'n') for k in range(1, 21)]


def precios_sociales():
    out = []
    rub = ['bienes transables', 'bienes no transables', 'mano de obra calificada', 'mano de obra semicalificada', 'mano de obra no calificada', 'combustible']
    for s, nom, a in (('A', SISTEMAS[0], 12), ('B', SISTEMAS[1], 20), ('C', SISTEMAS[2], 28), ('D', SISTEMAS[3], 36), ('E', 'Capacitaciones (intangibles)', 44)):
        out += filas(f'4.2.1.{s}', {a + i: f'{nom}: {r}' for i, r in enumerate(rub)},
                     {'G': ('Costo total a precios de mercado (S/ con IGV)', 'n'), 'J': ('Factor de corrección', 'n')})
    out += filas('4.2.1.F', {52: 'Estudio definitivo', 53: 'Supervisión', 54: 'Gestión del proyecto', 55: 'Liquidación'}, {'J': ('Factor de corrección', 'n')})
    monto = 'costo total a precios de mercado (S/ con IGV)'
    for sec, a, que in (('4.3.1.A', 76, 'Administración y operación'), ('4.3.1.B', 85, 'Mantenimiento rutinario'), ('4.3.1.C', 92, 'Mantenimiento periódico'),
                        ('4.3.2.A', 163, 'Mantenimiento rutinario de 1 UBS'), ('4.3.2.B', 170, 'Mantenimiento periódico de 1 UBS'),
                        ('4.3.2.C', 185, 'Operación'), ('4.3.2.D', 193, 'Mantenimiento rutinario'), ('4.3.2.E', 200, 'Mantenimiento periódico')):
        for i, r in enumerate(rub):  # la mano de obra (filas 3 a 5) viene de 3.7 por fórmula
            if i in (0, 1, 5):
                out.append((f'E{a + i}', sec, f'{que}: {r}', f'Con proyecto: {monto}', 'n'))
            out.append((f'G{a + i}', sec, f'{que}: {r}', 'Con proyecto: factor de corrección', 'n'))
            if i in (0, 1, 5):
                out.append((f'M{a + i}', sec, f'{que}: {r}', f'Sin proyecto: {monto}', 'n'))
            out.append((f'N{a + i}', sec, f'{que}: {r}', 'Sin proyecto: factor de corrección', 'n'))
        if a == 92:
            out.append(('H105', '4.3.1.D', 'Factor de corrección del precio del hipoclorito', '', 'n'))
    return out


def evaluacion():
    out = [('Q13', '4.4.1', 'Tasa social de descuento (8 %, Anexo N.° 11): evaluación costo-beneficio del agua potable', '', 'p'),
           ('K46', '4.4.2', 'Tasa social de descuento (8 %, Anexo N.° 11): evaluación costo-efectividad del saneamiento', '', 'p')]
    nom = {76: ('Monto de inversión total a precio de mercado (S/)', 'n'), 78: ('Monto de inversión total a precio social (S/)', 'n'),
           80: ('Valor actual neto social, VAN (S/)', 'n'), 82: ('Tasa interna de retorno social, TIR (%)', 'p'), 84: ('Índice costo-efectividad, ICE (S/ por habitante)', 'n')}
    for c, s, n in (('J', 'A', 2), ('L', 'B', 3)):
        out += [(f'{c}{f}', f'4.4.3.{s}', r, f'Alternativa {n}', t) for f, (r, t) in nom.items()]
    return out + [('K92', '4.5', 'Costo per cápita de agua potable: tipo de fuente del proyecto', '', 't'),
                  ('K93', '4.5', 'Costo per cápita de saneamiento básico: tecnología de las UBS del proyecto', '', 't')]


def sostenibilidad():
    out = [('F11', '4.6.1', 'Factor de incumplimiento en el pago de la cuota familiar (%; morosidad)', '', 'p'), ('F12', '4.6.1', 'N.° de usuarios exonerados del pago', '', 'n'),
           ('G39', '4.6.1', 'Entidad responsable que asume el subsidio (solo si la cuota supera la capacidad de pago)', '', 't'),
           ('J39', '4.6.1', 'Documento que acredita el subsidio (solo si la cuota supera la capacidad de pago)', '', 't'),
           ('C45', '4.6.2', 'Nombre de la organización a cargo de la operación y mantenimiento', '', 't')]
    mod = ['Administración directa', 'Administración indirecta, por contrata', 'Administración indirecta, asociación público privada (APP)',
           'Administración indirecta, núcleo ejecutor', 'Administración indirecta, Ley 29230 (obras por impuestos)']
    fue = ['Recursos ordinarios', 'Recursos directamente recaudados', 'Recursos por operaciones oficiales de crédito', 'Donaciones y transferencias', 'Recursos determinados']
    out += [(f'H{51 + i}', '4.7.A', f'Modalidad de ejecución: {m}. Marcar X si es la elegida.', '', 't') for i, m in enumerate(mod)]
    out += [(f'O{51 + i}', '4.7.B', f'Fuente de financiamiento: {m}. Marcar X si corresponde.', '', 't') for i, m in enumerate(fue)]
    out += tabla('4.8', [(61, 64)], {
        'C': ('Tipo de riesgo (operacional, contexto de cambio climático, mercado, financiero, legal…)', 't'), 'F': ('Descripción del riesgo', 't'),
        'I': ('Probabilidad de ocurrencia (baja, media o alta)', 't'), 'K': ('Impacto (bajo, moderado o mayor)', 't'), 'M': ('Medidas de mitigación', 't')},
        lambda k, f: f'Riesgo {k}')
    out += [(f'E{68 + k}', '4.9.A', f'Durante la ejecución, impacto negativo {k}', '', 't') for k in (1, 2, 3)]
    out.append(('I69', '4.9.A', 'Durante la ejecución: medidas de mitigación', '', 't'))
    return out + filas('4.9.B', {72 + k: f'Durante el funcionamiento, impacto {k}' for k in (1, 2, 3)},
                       {'E': ('Impacto negativo', 't'), 'I': ('Medidas de mitigación', 't'), 'N': ('Costo (S/)', 'n')})


def marco_logico():
    obj = {9: 'Fin', 10: 'Propósito', **{10 + i: f'Componente {i} ({s})' for i, s in enumerate([*(x[0].lower() + x[1:] for x in SISTEMAS), 'gestión de los servicios'], 1)}}
    out = [(f'J{f}', '4.10.A', f'{r}: indicadores', '', 't') for f, r in obj.items()]
    out += tabla('4.10.B', [(16, 31)], {'D': ('Acción', 't'), 'J': ('Indicador (meta y costo)', 't')}, lambda k, f: f'Acción {k}')
    return out + [('C35', '4.11', 'Conclusiones y recomendaciones', '', 't')]


# Código, hoja, título, función. «Flujo de Costos a PM» (3.8) no se llena: está para que la revisión siga sus fórmulas.
ANEXOS = [
    ('AREA', 'Área de Estudio e Influencia', 'Área de estudio y área de influencia (2.1)', area),
    ('UPAP', 'UP Agua Potable - UBS', 'Unidades productoras y diagnóstico del agua potable y las UBS (2.2.1 a 2.2.3)', up_agua),
    ('UPAS', 'UP Alcantarillado', 'Diagnóstico del alcantarillado y del tratamiento de aguas residuales (2.2.4 y 2.2.5)', up_saneamiento),
    ('PELI', 'Exposición de UP a Peligros', 'Exposición y vulnerabilidad de la UP frente a los peligros (2.2.6 y 2.2.7)', peligros),
    ('GEST', 'Diagnóstico Gestión Operativa', 'Diagnóstico de la gestión operativa del servicio (2.2.8)', gestion),
    ('POBL', 'Diagnóstico de Población', 'Población, problema, planteamiento del proyecto y brecha (2.3 a 2.6)', poblacion),
    ('DEMA', 'Estimación de Demanda', 'Horizonte de evaluación y estimación de la demanda (3.1 y 3.2)', demanda),
    ('OFER', 'Estimación de Oferta-Brecha', 'Estimación de la oferta y balance oferta-demanda (3.3 y 3.4)', oferta),
    ('ALTE', 'Alternativa Técnica', 'Descripción de la alternativa técnica (3.5)', alternativa),
    ('INVE', 'Costos de Inversión', 'Costos de inversión y cronogramas (3.6)', inversion),
    ('OYM', 'Costos de O&M', 'Costos de operación y mantenimiento (3.7)', oym),
    ('FLUJ', 'Flujo de Costos a PM', 'Flujo de costos incrementales a precios de mercado (3.8; se calcula solo)', None),
    ('BENE', 'Beneficios Sociales', 'Beneficios sociales (4.1)', beneficio),
    ('PSOC', 'Costos a Precios Sociales', 'Costos a precios sociales (4.2 y 4.3)', precios_sociales),
    ('EVAL', 'Evaluación Social', 'Indicadores de rentabilidad social y costo per cápita (4.4 y 4.5)', evaluacion),
    ('SOST', 'Sostenibilidad', 'Sostenibilidad, modalidad, riesgos e impacto ambiental (4.6 a 4.9)', sostenibilidad),
    ('MML', 'Matriz ML', 'Matriz del marco lógico, conclusiones y anexos (4.10 a 4.12)', marco_logico),
]

# Numerales del formato con su texto en el instructivo: id, título, hoja (None = la principal), filas (solo la hoja
# principal) y patrón de su línea. El instructivo rural numera distinto que el formato en 3.6, 3.7, 4.2 y 4.3: el patrón
# busca el título que corresponde (p. ej. el «3.6.2 Cronograma de ejecución física» del instructivo es el 3.6.3 del formato).
N = lambda nid, titulo, hoja='', f1=0, f2=0, pat=None: (nid, titulo, hoja, f1, f2, pat or (re.escape(nid) + r'\s+\S'))
NUMERALES = [
    N('1', 'Aspectos generales', None, 4, 60, r'I\. Aspectos Generales'),
    N('1.1', 'Institucionalidad', None, 6, 19), N('1.2', 'Responsabilidad funcional y tipología del proyecto', None, 21, 25),
    N('1.3', 'Nombre del proyecto', None, 27, 45), N('1.4', 'Alineamiento y contribución al cierre de una brecha prioritaria', None, 47, 54),
    N('2', 'Identificación', 'AREA', pat=r'II\. Identificaci'), N('2.1', 'Área de estudio y área de influencia', 'AREA'),
    N('2.2', 'Diagnóstico de la unidad productora de los servicios de saneamiento', 'UPAP'), N('2.2.1', 'Identificación de la unidad productora del servicio', 'UPAP'),
    N('2.2.2', 'Diagnóstico de la UP del sistema de agua potable', 'UPAP'), N('2.2.3', 'Diagnóstico de la UP del sistema de saneamiento básico', 'UPAP'),
    N('2.2.4', 'Diagnóstico de la UP del sistema de alcantarillado sanitario', 'UPAS'), N('2.2.5', 'Diagnóstico de la UP del sistema de tratamiento de aguas residuales', 'UPAS'),
    N('2.2.6', 'Exposición de la UP frente a los peligros identificados', 'PELI'), N('2.2.7', 'Vulnerabilidad por factores de fragilidad y resiliencia', 'PELI'),
    N('2.2.8', 'Diagnóstico de la gestión operativa del servicio', 'GEST'),
    N('2.3', 'Diagnóstico de la población del área de influencia', 'POBL'), N('2.3.1', 'Características de la población del área de influencia', 'POBL'),
    N('2.3.2', 'Población con y sin acceso al servicio actual', 'POBL'), N('2.3.3', 'Diagnóstico de involucrados', 'POBL'),
    N('2.4', 'Problema central, causas y efectos', 'POBL'), N('2.5', 'Planteamiento del proyecto', 'POBL'), N('2.5.1', 'Objetivo del proyecto', 'POBL'),
    N('2.5.2', 'Medios fundamentales y fines', 'POBL'), N('2.5.3', 'Planteamiento de alternativas de solución', 'POBL'),
    N('2.6', 'Aporte al cierre de brecha del servicio y vinculación al indicador', 'POBL'), N('2.6.1', 'Brecha de cobertura', 'POBL'), N('2.6.2', 'Brecha de calidad', 'POBL'),
    N('3', 'Formulación', 'DEMA', pat=r'III\. Formulaci'), N('3.1', 'Horizonte de evaluación', 'DEMA'), N('3.2', 'Estimación de la demanda', 'DEMA'),
    N('3.2.1', 'Parámetros y supuestos para la proyección de la demanda de agua y alcantarillado', 'DEMA'), N('3.2.2', 'Estimación de la demanda de agua potable', 'DEMA'),
    N('3.2.3', 'Estimación de la demanda de disposición sanitaria de excretas', 'DEMA'),
    N('3.3', 'Estimación de la oferta', 'OFER'), N('3.3.1', 'Oferta de agua potable', 'OFER'), N('3.4', 'Balance oferta - demanda', 'OFER'),
    N('3.5', 'Descripción de la alternativa técnica', 'ALTE'), N('3.5.1', 'Análisis técnico de la alternativa seleccionada', 'ALTE'), N('3.5.2', 'Metas físicas de los sistemas', 'ALTE'),
    N('3.6', 'Costos de inversión', 'INVE'), N('3.6.1', 'Costos de inversión a precios de mercado', 'INVE'),
    N('3.6.3', 'Cronograma de ejecución física', 'INVE', pat=r'3\.6\.2\s+Cronograma'), N('3.6.4', 'Cronograma de ejecución financiera', 'INVE', pat=r'3\.6\.3\s+Cronograma'),
    N('3.7', 'Costos de operación y mantenimiento', 'OYM'), N('3.7.3', 'Costos incrementales de operación y mantenimiento', 'OYM', pat=r'3\.7\.1\s+Costos incrementales'),
    N('3.8', 'Flujo de costos a precios de mercado', 'FLUJ'),
    N('4', 'Evaluación social', 'BENE', pat=r'IV\. Evaluaci'), N('4.1', 'Beneficios sociales', 'BENE'),
    N('4.1.1', 'Estimación de la curva de demanda de agua para nuevos y antiguos usuarios', 'BENE'),
    N('4.2', 'Costos sociales', 'PSOC'), N('4.2.1', 'Costos de inversión a precios sociales', 'PSOC'),
    N('4.3', 'Costos de operación y mantenimiento a precios sociales', 'PSOC', pat=r'4\.2\.2\s+Costos de operaci'),
    N('4.3.3', 'Costos incrementales de operación y mantenimiento a precios sociales', 'PSOC', pat=r'4\.3\s+FLUJO'),
    N('4.4', 'Estimación de indicadores de rentabilidad social', 'EVAL'), N('4.4.1', 'Evaluación social costo-beneficio del agua potable', 'EVAL'),
    N('4.4.2', 'Evaluación social costo-efectividad del saneamiento', 'EVAL'), N('4.5', 'Costo per cápita según componente', 'EVAL'),
    N('4.6', 'Sostenibilidad', 'SOST'), N('4.6.1', 'Estimación preliminar de la cuota familiar', 'SOST'), N('4.6.2', 'Responsable de la operación y mantenimiento del proyecto', 'SOST'),
    N('4.7', 'Modalidad de ejecución y fuente de financiamiento', 'SOST'), N('4.8', 'Gestión integral de los riesgos', 'SOST'), N('4.9', 'Impacto ambiental', 'SOST'),
    N('4.10', 'Resumen del proyecto: matriz del marco lógico', 'MML'), N('4.11', 'Conclusiones y recomendaciones', 'MML'), N('4.12', 'Anexos', 'MML'),
]
# Numerales del formato que el instructivo explica dentro de otro que no es su padre.
TEXTO_DE = {'3.2.4': '3.2.3', '3.3.2': '3.3.1', '4.1.2': '4.1.1', '4.2.2': '4.2.1'}
_S = [s[0].lower() + s[1:] for s in SISTEMAS]
# Partes de un numeral (una por cuadro, sistema o alternativa): id, título, filas en la hoja principal. Su texto es
# el del numeral que las contiene (o el de TEXTO_DE). Los numerales que el instructivo no titula van aquí, con su padre.
PARTES = [
    ('1.1.A', 'Institucionalidad: Unidad Formuladora (UF)', 8, 13), ('1.1.B', 'Institucionalidad: Unidad Ejecutora de Inversiones (UEI) recomendada', 15, 19),
    ('1.3.A', 'Nombre del proyecto', 27, 29), ('1.3.B', 'Naturaleza y objeto de intervención', 30, 35), ('1.3.C', 'Localización', 36, 45),
    ('2.1.1', 'Área de estudio'), ('2.1.2', 'Área de influencia'), ('2.1.3', 'Características físicas y geográficas que influirán en el diseño, la demanda y los costos'),
    ('2.1.4', 'Disponibilidad del recurso hídrico en el área de estudio'), ('2.1.5', 'Peligros que pueden ocurrir en el área de estudio'),
    ('2.2.2.A', 'Fuentes hídricas de cada UP de agua potable'), *[(f'2.2.2.B.{n}', f'Situación actual: activos de la UP de agua potable {n} (la {n}.ª de 2.2.2 A)') for n in (1, 2)],
    ('2.2.3.A', 'Saneamiento básico: características del área donde se ubica la UP'), *[(f'2.2.3.B.{n}', f'Letrinas y UBS que existen hoy en el {n}.º centro poblado con letrinas o UBS') for n in (1, 2, 3, 4)],
    ('2.2.4.A', 'Alcantarillado: área donde se ubica la UP e identificación del sistema'), *[(f'2.2.4.B.{n}', f'Situación actual: activos de la UP de alcantarillado {n}') for n in (1, 2)],
    ('2.2.5.A', 'Tratamiento de aguas residuales: área de la UP y tipo de tratamiento'), ('2.2.5.B', 'Características del cuerpo receptor'), ('2.2.5.C', 'Situación actual: activos de la UP de tratamiento'),
    ('2.2.8.A', 'Gestión actual de los servicios'), *[(f'2.2.8.A.{n}', f'Gestión actual de los servicios en el centro poblado {n}') for n in (1, 2, 3, 4)],
    ('2.2.8.B', 'Continuidad y calidad del servicio de agua potable'), ('2.2.8.C', 'Mantenimiento de las UP de los servicios'),
    ('2.2.8.C.1', 'Mantenimiento: sistema de agua potable'), *[(f'2.2.8.C.1.{n}', f'Mantenimiento: activos de la UP de agua potable {n}') for n in (1, 2)],
    ('2.2.8.C.2', 'Mantenimiento: sistema de saneamiento básico'), *[(f'2.2.8.C.2.{n}', f'Mantenimiento de las letrinas o UBS del {n}.º centro poblado con letrinas o UBS') for n in (1, 2, 3, 4)],
    ('2.2.8.C.3', 'Mantenimiento: sistema de alcantarillado sanitario'), *[(f'2.2.8.C.3.{n}', f'Mantenimiento: activos de la UP de alcantarillado {n}') for n in (1, 2)],
    ('2.2.8.C.4', 'Mantenimiento: sistema de tratamiento de aguas residuales'), *[(f'2.2.8.C.4.{n}', f'Mantenimiento: activos de la UP de tratamiento {n}') for n in (1, 2)],
    ('2.3.1.A', 'Población: información general'), ('2.3.1.B', 'Información por centro poblado'), ('2.3.1.C', 'Tiempo y volumen de acarreo de agua'),
    ('2.3.2.A', 'Población con y sin acceso al servicio de agua potable'), ('2.3.2.B', 'Población con y sin acceso al servicio de saneamiento'),
    ('2.4.A', 'Problema central'), ('2.4.B', 'Causas y efectos'), ('2.5.3.1', 'Descripción de la alternativa 1'), ('2.5.3.2', 'Descripción de la alternativa 2'),
    ('2.5.4', 'Análisis de las alternativas posibles y sustento si es una sola'),
    ('3.2.1.A', 'Parámetros de la demanda sin y con proyecto'), ('3.2.1.B', 'Consumo de las instituciones educativas'), ('3.2.4', 'Estimación de la demanda de alcantarillado'),
    ('3.3.2', 'Oferta de saneamiento básico, alcantarillado y tratamiento de aguas residuales'),
    ('3.4.1', 'Balance oferta - demanda de agua potable'), ('3.4.2', 'Balance oferta - demanda de disposición sanitaria de excretas'), ('3.4.3', 'Balance oferta - demanda de alcantarillado y tratamiento'),
    *[(f'3.5.1.{s}', f'Análisis técnico: {t}') for s, t in zip('ABCD', _S)],
    *[(f'3.5.2.{s}', f'Metas físicas: {t}') for s, t in zip('ABCDE', [*_S, 'componente social'])],
    *[(f'3.5.2.A.{n}', f'Metas físicas: sistema de agua potable {n}') for n in (1, 2, 3)], *[(f'3.5.2.B.{n}', f'Metas físicas: UBS del centro poblado {n}') for n in (1, 2, 3, 4)],
    *[(f'3.5.2.C.{n}', f'Metas físicas: sistema de alcantarillado {n}') for n in (1, 2)], *[(f'3.5.2.D.{n}', f'Metas físicas: sistema de tratamiento {n}') for n in (1, 2)],
    ('3.6.2', 'Costos de inversión a precios de mercado según tipo de servicio'),
    *[(f'{n}.{s}', f'{que}: {t}') for n, que in (('3.6.1', 'Costo de inversión'), ('3.6.3', 'Cronograma físico'), ('3.6.4', 'Cronograma financiero'))
      for s, t in zip('ABCDEF', [*_S, 'intangibles', 'estudio definitivo, supervisión, gestión y liquidación' + (' (y control concurrente)' if n == '3.6.1' else '')])],
    ('3.6.1.G', 'Porcentajes de gastos generales, utilidad e IGV'), ('3.6.3.G', 'Periodicidad de los cronogramas'),
    ('3.7.1', 'Costos de operación y mantenimiento del servicio de agua potable'), ('3.7.2', 'Costos de mantenimiento de los servicios de saneamiento'),
    ('3.7.1.A', 'O&M de agua potable: administración y operación'), ('3.7.1.B', 'O&M de agua potable: mantenimiento rutinario'), ('3.7.1.C', 'O&M de agua potable: mantenimiento periódico'),
    ('3.7.1.D', 'O&M de agua potable: costos variables (hipoclorito)'), ('3.7.2.A', 'Saneamiento básico: mantenimiento rutinario de 1 UBS'), ('3.7.2.B', 'Saneamiento básico: mantenimiento periódico de 1 UBS'),
    ('3.7.2.C', 'Saneamiento básico: cantidad de UBS'), ('3.7.2.D', 'O&M de alcantarillado y tratamiento: operación'), ('3.7.2.E', 'O&M de alcantarillado y tratamiento: mantenimiento rutinario'),
    ('3.7.2.F', 'O&M de alcantarillado y tratamiento: mantenimiento periódico'),
    ('4.1.2', 'Estimación de los beneficios de los nuevos y antiguos usuarios'), ('4.1.2.A', 'Parámetros de evaluación social: valor del tiempo'),
    ('4.1.2.B', 'Valor social del tiempo de los no conectados'), ('4.1.2.C', 'Beneficios adicionales por año'),
    *[(f'4.2.1.{s}', f'Inversión a precios sociales: {t}') for s, t in zip('ABCDEF', [*_S, 'capacitaciones (intangibles)', 'estudio definitivo, supervisión, gestión y liquidación'])],
    ('4.2.2', 'Costos de inversión a precios sociales por tipo de servicio'),
    ('4.3.1', 'O&M del agua potable a precios sociales'), ('4.3.1.A', 'O&M social del agua: administración y operación'), ('4.3.1.B', 'O&M social del agua: mantenimiento rutinario'),
    ('4.3.1.C', 'O&M social del agua: mantenimiento periódico'), ('4.3.1.D', 'O&M social del agua: hipoclorito'), ('4.3.2', 'O&M del saneamiento a precios sociales'),
    ('4.3.2.A', 'O&M social de 1 UBS: mantenimiento rutinario'), ('4.3.2.B', 'O&M social de 1 UBS: mantenimiento periódico'),
    ('4.3.2.C', 'O&M social de alcantarillado y tratamiento: operación'), ('4.3.2.D', 'O&M social de alcantarillado y tratamiento: mantenimiento rutinario'),
    ('4.3.2.E', 'O&M social de alcantarillado y tratamiento: mantenimiento periódico'),
    ('4.4.3', 'Resumen de indicadores de rentabilidad social'), ('4.4.3.A', 'Resumen de indicadores (Alternativa 2)'), ('4.4.3.B', 'Resumen de indicadores (Alternativa 3)'),
    ('4.7.A', 'Modalidad de ejecución'), ('4.7.B', 'Fuente de financiamiento'),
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
        texto_de = next((TEXTO_DE[i] for i in (nid, *antecesores(nid)) if i in TEXTO_DE), None) or padre_de(nid, por_id)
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
