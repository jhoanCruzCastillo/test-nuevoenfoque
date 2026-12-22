"""Genera la plantilla FTE Carreteras Interurbanas (MTC, R.M. N° 936-2023-MTC/01) a partir de su ficha en
blanco (base.xlsx, ver preparar_base.py) y del instructivo.

Salida (en esta carpeta):
  campos.json     campos de la hoja principal «Ficha Estandar» (numerales 1 a 24)
  secciones.json  numerales de la hoja principal con sus filas, y los de las hojas de apoyo (sin filas)
  anexos.json     hojas de apoyo que se llenan: A2.Demanda, P1.Ejes Equivalentes, B. Situación de la UP,
                  C. Costos, D1.Evaluación (C-E), E1.Evaluación (B-C)
  instructivo/    texto del instructivo por numeral (y por hoja de apoyo)

Los campos se declaran aquí uno por uno (celda, numeral, rótulo): el formato no marca sus celdas de ingreso
(ninguna hoja venía protegida) y sus rótulos están en celdas sueltas. El script comprueba que cada campo esté
desbloqueado y sin fórmula en base.xlsx, y toma su celda combinada y su lista desplegable de la base.

Uso:  python -I conocimiento/plantillas/fte-mtc-carreteras/generar.py   (requiere openpyxl)
"""
import json
import re
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())
import openpyxl  # noqa: E402
from openpyxl.utils import get_column_letter, range_boundaries  # noqa: E402
from openpyxl.utils.cell import column_index_from_string, coordinate_from_string  # noqa: E402

SALIDA = Path(__file__).resolve().parent
BASE = SALIDA.parent.parent
XLSX = SALIDA / 'base.xlsx'
INSTRUCTIVO = BASE / 'texto/2_INSTRUCTIVO_FTE_CARRETERAS_MTC.txt'
PRINCIPAL = 'Ficha Estandar'

# ---------------------------------------------------------------- numerales de la hoja principal
# (id, título, fila inicial, fila final, patrón del título en el instructivo)
NUMERALES = [
    ('1', 'Nombre del proyecto', 15, 26, r'1\.\s+NOMBRE DEL PROYECTO'),
    ('1.1', 'Naturaleza de la intervención', 17, 18, r'1\.1\s+Naturaleza de la intervenci'),
    ('1.2', 'Enunciado del nombre del proyecto', 19, 22, r'1\.2\s+Enunciado del nombre'),
    ('1.3', 'Si el proyecto pertenece a un Programa de Inversión', 23, 26, r'1\.3\s+Si el proyecto pertenece'),
    ('2', 'Alineamiento y contribución al cierre de brechas prioritarias', 27, 44, r'2\.\s+ALINEAMIENTO Y CONTRIBUCI'),
    ('2.1', 'Responsabilidad funcional', 29, 37, r'2\.1\s+Responsabilidad Funcional'),
    ('2.2', 'Servicios públicos con brecha identificada y priorizada', 38, 39, r'2\.2\s+Servicios p'),
    ('2.3', 'Indicador de producto asociado a la brecha de servicios', 40, 41, r'2\.3\s+Indicador de producto'),
    ('2.4', 'Definición del servicio público', 42, 44, r'2\.4\s+Definici'),
    ('3', 'Institucionalidad', 45, 65, r'3\.\s+INSTITUCIONALIDAD'),
    ('4', 'Ubicación geográfica', 66, 75, r'4\.\s+UBICACI'),
    ('5', 'Diagnóstico de la Unidad Productora (UP)', 76, 94, r'5\.\s+DIAGN'),
    ('6', 'Diagnóstico de la población beneficiada y área de influencia', 95, 103, r'6\.\s+DIAGN'),
    ('7', 'Diagnóstico de otros agentes involucrados', 104, 112, r'7\.\s+DIAGN'),
    ('8', 'Problema central, causas y efectos', 113, 132, r'8\.\s+PROBLEMA CENTRAL'),
    ('9', 'Definición de los objetivos del proyecto', 133, 151, r'9\.\s+DEFINICI'),
    ('9.1', 'Objetivo', 135, 145, r'9\.1\s+Objetivo'),
    ('9.2', 'Medios fundamentales', 146, 151, r'9\.2\s+Medios Fundamentales'),
    ('10', 'Descripción de las alternativas de solución', 152, 161, r'10\.\s+DESCRIPCI'),
    ('11', 'Requerimientos técnicos, regulatorios y/o normativos', 162, 175, r'11\.\s+REQUERIMIENTOS'),
    ('12', 'Horizonte de evaluación', 176, 181, r'12\.\s+HORIZONTE'),
    ('13', 'Estudio de mercado del servicio público', 182, 206, r'13\.\s+ESTUDIO DE MERCADO'),
    ('13.1', 'Análisis de la demanda', 185, 191, r'13\.1\s+An'),
    ('13.2', 'Análisis de la oferta', 192, 200, r'13\.2\s+An'),
    ('13.3', 'Brecha oferta – demanda', 201, 206, r'13\.3\s+Brecha'),
    ('14', 'Análisis técnico de las alternativas', 207, 210, r'14\.\s+AN'),
    ('15', 'Costo del proyecto', 211, 270, r'15\.\s+COSTO DEL PROYECTO'),
    ('15.1', 'Costos de inversión', 213, 225, r'15\.1\s+Costos de inversi'),
    ('15.2', 'Cronograma de ejecución financiera', 226, 237, r'15\.2\s+Cronograma'),
    ('15.3', 'Cronograma de ejecución física', 238, 250, r'15\.3\s+Cronograma'),
    ('15.4', 'Costos de operación y mantenimiento con y sin proyecto', 251, 270, r'15\.4\s+Costos de operaci'),
    ('16', 'Criterio de decisión de inversión', 271, 273, r'16\.\s+CRITERIO'),
    ('17', 'Evaluación social', 274, 286, r'17\.\s+EVALUACI'),
    ('18', 'Sostenibilidad', 287, 323, r'18\.\s+SOSTENIBILIDAD'),
    ('18.1', 'Responsable de la operación y mantenimiento', 289, 291, r'18\.1\s+Responsable'),
    ('18.2', '¿Es la Unidad Ejecutora de Inversiones la responsable de la operación y mantenimiento?', 292, 302, r'18\.2\s+'),
    ('18.3', '¿El área donde se ubica el proyecto ha sido afectada por algún desastre?', 303, 323, r'18\.3\s+'),
    ('19', 'Modalidad de ejecución', 324, 332, r'19\.\s+MODALIDAD'),
    ('20', 'Tipo de fuente de financiamiento', 333, 339, r'20\.\s+TIPO DE FUENTE'),
    ('21', 'Impacto ambiental', 340, 350, r'21\.\s+IMPACTO AMBIENTAL'),
    ('22', 'Competencia en la que se enmarca el proyecto de inversión', 351, 354, r'22\.\s+COMPETENCIA'),
    ('23', 'Conclusiones y recomendaciones', 355, 359, r'23\.\s+CONCLUSIONES'),
    ('24', 'Resultado de la formulación y evaluación', 360, 365, r'24\.\s+RESULTADO'),
    ('25', 'Anexos que se adjuntan a la FTE', 366, 388, r'25\.\s+ANEXOS QUE'),
]
FIN_CUERPO = r'26\.\s+FIRMAS'
# Texto de las hojas de apoyo: (código, patrón de inicio, patrón de fin) en el instructivo.
TEXTO_ANEXOS = {
    'A2': [(r'Anexo N° 01: Pautas para el Estudio de Tr', r'Anexo N° 02: Reconocimiento en campo')],
    'P1': [(r'Anexo N° 03: Contenido m', r'Anexo N° 04: Estructura de Presupuesto')],
    'B': [(r'Anexo N° 03: Contenido m', r'Anexo N° 04: Estructura de Presupuesto')],
    'C': [(r'Anexo N° 04: Estructura de Presupuesto', r'Anexo N° 05: Actas'), (r'15\.1\s+Costos de inversi', r'15\.4\s+Costos de operaci')],
    'D1': [(r'16\.\s+CRITERIO', r'17\.2\s+Beneficio')],
    'E1': [(r'16\.\s+CRITERIO', r'17\.1\s+Costo - Eficiencia'), (r'17\.2\s+Beneficio', r'18\.\s+SOSTENIBILIDAD')],
}

# ---------------------------------------------------------------- campos de la hoja principal
# (celda, numeral, rótulo, encabezado de columna, tipo) — tipo: 'n' número, 't' texto, None: la lista de la base.
CAUSAS = {119: ('Deficiente infraestructura vial', 'Inadecuadas condiciones del pavimento'),
          120: ('Deficiente infraestructura vial', 'Inadecuadas condiciones del puente'),
          121: ('Deficiente infraestructura vial', 'Inadecuadas obras de arte y drenaje'),
          122: ('Deficiente infraestructura vial', 'Limitadas actividades de conservación vial'),
          123: ('Deficiente seguridad vial', 'Inadecuada geometría vial'),
          124: ('Deficiente seguridad vial', 'Inadecuada señalización')}
EFECTOS = {127: ('Dificultad en la articulación de mercados locales y regionales', 'Bajos ingresos y pérdidas económicas de la población'),
           128: ('Dificultad en la articulación de mercados locales y regionales', 'Deficiente acceso de servicios básicos'),
           129: ('Limitada circulación vehicular', 'Aumento de los costos asociados al transporte'),
           130: ('Limitada circulación vehicular', 'Incremento de los tiempos de viaje'),
           131: ('Limitada circulación vehicular', 'Incremento de los accidentes de tránsito')}
TRAMOS_153 = {243: 'Tramo 01 – carretera', 244: 'Tramo 01 – puente', 245: 'Tramo 02 – carretera',
              246: 'Tramo 02 – puente', 247: 'Tramo 03 – carretera', 248: 'Tramo 03 – puente'}
PELIGROS_FILAS = range(309, 323)
ETAPAS = {343: 'Ejecución', 344: 'Ejecución', 345: 'Ejecución', 346: 'Funcionamiento', 347: 'Funcionamiento', 348: 'Funcionamiento'}


def campos_principal(ws):
    c = []
    a = c.append
    a(('F17', '1.1', 'Naturaleza de la intervención del proyecto.', '', None))
    a(('G23', '1.3', '¿El proyecto pertenece a un Programa de Inversión? (SI o NO).', '', None))
    a(('G25', '1.3', 'Nombre del Programa de Inversión al que pertenece el proyecto (solo si 1.3 es SI).', '', 't'))
    a(('M25', '1.3', 'Código del Programa de Inversión (solo si 1.3 es SI).', 'Cod. Prog.', 't'))
    a(('E33', '2.1', 'Grupo funcional según la red vial que se interviene (064 nacional, 065 departamental, 066 vecinal).', 'Grupo funcional', None))
    for (fila, org, que) in [(48, 'OPMI', 'entidad'), (49, 'OPMI', 'nombre de la OPMI (unidad orgánica a la que pertenece)'), (50, 'OPMI', 'responsable'),
                             (53, 'Unidad Formuladora (UF)', 'entidad'), (54, 'Unidad Formuladora (UF)', 'nombre de la UF (unidad orgánica a la que pertenece)'), (55, 'Unidad Formuladora (UF)', 'responsable'),
                             (58, 'Unidad Ejecutora de Inversiones (UEI)', 'entidad'), (59, 'Unidad Ejecutora de Inversiones (UEI)', 'nombre de la UEI (unidad orgánica a la que pertenece)'), (60, 'Unidad Ejecutora de Inversiones (UEI)', 'responsable'),
                             (63, 'Unidad Ejecutora Presupuestal (UEP)', 'entidad'), (64, 'Unidad Ejecutora Presupuestal (UEP)', 'nombre de la UEP')]:
        a((f'H{fila}', '3', f'{org}: {que}.', org, 't'))
    cols4 = {'C': ('departamento', None), 'D': ('provincia', None), 'E': ('distrito', None), 'F': ('región geográfica (costa, sierra o selva)', None),
             'G': ('coordenadas geográficas (latitud y longitud, WGS84)', 't'), 'H': ('centro poblado', 't'), 'I': ('ubigeo (indicar si es de departamento, provincia o distrito)', 't')}
    for fila, punto in [(69, 'origen'), (70, 'destino')]:
        for col, (que, tipo) in cols4.items():
            a((f'{col}{fila}', '4', f'Punto de {punto} del proyecto: {que}.', que, tipo))
    a(('B81', '5', 'Tramo – denominación de la vía según el Registro Nacional de Carreteras (RENAC) del SINAC.', 'Tramo - Denominación de la vía', 't'))
    a(('C86', '5', 'Longitud de la vía a intervenir, en kilómetros.', 'Longitud (km)', 'n'))
    a(('C89', '5', 'Progresiva de inicio del tramo (km+metros, p. ej. 0+000).', 'Progresiva (inicio de tramo)', 't'))
    a(('C91', '5', 'Progresiva de fin del tramo (km+metros, p. ej. 12+400).', 'Progresiva (fin de tramo)', 't'))
    a(('C93', '5', 'Código de la UP (código de la ruta en el RENAC).', 'Código de la UP', 't'))
    a(('D99', '6', 'Población beneficiaria directa (cantidad de habitantes).', 'Cantidad', 'n'))
    for i, fila in enumerate(range(107, 112), 1):
        for col, que, tipo in [('B', 'nombre del involucrado', 't'), ('D', 'ámbito del participante', None), ('E', 'entidad a la que pertenece', 't'),
                               ('G', 'posición (cooperante, beneficiario, oponente o perjudicado)', None), ('I', 'intereses', 't'), ('K', 'contribución', 't')]:
            a((f'{col}{fila}', '7', f'Involucrado {i}: {que}.', que, tipo))
    for fila, (directa, indirecta) in CAUSAS.items():
        a((f'J{fila}', '8', f'Causa indirecta «{indirecta}» (causa directa: {directa}): marcar X si aplica.', 'Marcar', None))
    for fila, (directo, indirecto) in EFECTOS.items():
        a((f'J{fila}', '8', f'Efecto indirecto «{indirecto}» (efecto directo: {directo}): marcar X si aplica.', 'Marcar', None))
    a(('F144', '9.1', 'Costo de operación vehicular acumulado anual sin proyecto (S/).', 'Magnitud sin proyecto', 'n'))
    a(('G144', '9.1', 'Costo de operación vehicular acumulado anual con proyecto (S/).', 'Magnitud con proyecto', 'n'))
    for fila, medio in [(148, 'Mejoramiento o recuperación del pavimento'), (149, 'Adecuación y/o dotación de obras de arte y drenaje'), (150, 'Adecuación y/o dotación de la señalización')]:
        a((f'I{fila}', '9.2', f'Medio fundamental «{medio}»: marcar X si aplica.', 'Marcar', None))
    a(('C155', '10', 'Descripción de la alternativa de solución 1.', 'Descripción', 't'))
    a(('C157', '10', 'Descripción de la alternativa de solución 2 (vacío si solo hay una alternativa).', 'Descripción', 't'))
    a(('B161', '10', 'Sustento técnico de por qué hay una sola alternativa de solución (solo si no hay alternativa 2).', '', 't'))
    for fila in range(165, 171):
        doc = str(ws[f'B{fila}'].value or '').strip()
        a((f'E{fila}', '11', f'Documento a gestionar en la fase de ejecución «{doc}»: marcar X si aplica.', 'Marque con (X)', None))
    a(('C170', '11', 'Otro documento a gestionar en la fase de ejecución (especificar cuál).', 'Otros (Señale)', 't'))
    a(('B173', '11', 'Normas técnicas relacionadas con el proyecto.', 'Normas técnicas relacionadas', 't'))
    a(('F180', '12', 'Número de años del horizonte de evaluación.', '', None))
    a(('L182', '13', 'Número de tramos del proyecto (clasificados por demanda).', 'Nro de Tramos', None))
    a(('B208', '14', 'Análisis técnico de las alternativas (relación de las alternativas técnicas con las de solución, según el Anexo N° 03 y la hoja B).', '', 't'))
    a(('G226', '15.2', 'Periodicidad del cronograma de ejecución financiera (mensual, bimensual o trimestral).', 'Periodicidad', None))
    a(('G238', '15.3', 'Periodicidad del cronograma de ejecución física (la misma del cronograma financiero).', 'Periodicidad', None))
    for fila, tramo in TRAMOS_153.items():
        for k, col in enumerate('FGHIJKLMNOPQ', 1):
            a((f'{col}{fila}', '15.3', f'Avance físico de {tramo} en el periodo {k}, como fracción de su meta (0.25 = 25 %; cada fila suma 1 = 100 %).', f'Periodo {k}', 'n'))
    a(('D272', '16', 'Metodología de evaluación social (Costo/Eficiencia si el IMDA con proyecto al año 0 es ≤ 200 veh/día; Beneficio/Costo si es mayor).', '', None))
    a(('H283', '17', 'Línea de corte de la alternativa 2 (S/ por km a precios sociales, hoja D2 según la región, el IMDA y la solución técnica de la alternativa 2).', 'Alternativa 2', 'n'))
    a(('B290', '18.1', 'Responsable de la operación y mantenimiento del proyecto (entidad y código SIAF) y explicación.', '', 't'))
    a(('B293', '18.2', '¿Es la Unidad Ejecutora de Inversiones la responsable de la operación y mantenimiento? (SÍ, NO o PARCIALMENTE).', '', None))
    for i, fila in enumerate(range(297, 301), 1):
        for col, que in [('B', 'documento'), ('D', 'entidad / organización'), ('F', 'compromiso')]:
            a((f'{col}{fila}', '18.2', f'Documento de compromiso de operación y mantenimiento {i}: {que}.', que, 't'))
    a(('B304', '18.3', '¿El área donde se ubica el proyecto ha sido afectada por algún desastre? (SÍ, NO o PARCIALMENTE).', '', None))
    for fila in PELIGROS_FILAS:
        peligro = str(ws[f'B{fila}'].value or '').strip().rstrip('.:')
        for col, que, tipo in [('C', 'ocurrencia (SI o NO)', None), ('D', 'nivel', None), ('E', 'probabilidad de ocurrencia', None),
                               ('F', 'medida de reducción de riesgo en el contexto de cambio climático', 't')]:
            a((f'{col}{fila}', '18.3', f'Peligro «{peligro}»: {que}.', que, tipo))
    for fila in range(327, 332):
        a((f'G{fila}', '19', f'Modalidad de ejecución «{str(ws[f"C{fila}"].value).strip()}»: marcar X si es la elegida.', 'Elegir modalidad (X)', None))
    for fila in range(334, 339):
        a((f'G{fila}', '20', f'Fuente de financiamiento «{str(ws[f"C{fila}"].value).strip()}»: marcar X si aplica.', '', None))
    a(('H340', '21', '¿El proyecto cuenta con clasificación ambiental? (SI o NO).', 'El Proyecto cuenta con Clasificación Ambiental', None))
    for fila, etapa in ETAPAS.items():
        i = fila - (343 if etapa == 'Ejecución' else 346) + 1
        for col, que, tipo in [('C', 'impacto negativo', 't'), ('D', 'medida de prevención, control y/o mitigación', 't'), ('E', 'medio de verificación del cumplimiento', 't'),
                               ('G', 'frecuencia de ejecución', 't'), ('H', 'costo (S/)', 'n')]:
            a((f'{col}{fila}', '21', f'Etapa de {etapa.lower()}, impacto {i}: {que}.', que, tipo))
    a(('J352', '22', 'La Unidad Formuladora declara que el proyecto es competencia de su nivel de gobierno: SI (marcar X).', 'SI', None))
    a(('L352', '22', 'La Unidad Formuladora declara que el proyecto NO es competencia de su nivel de gobierno (marcar X; requiere el convenio del texto de abajo).', 'NO', None))
    a(('B357', '23', 'Conclusiones y recomendaciones.', '', 't'))
    a(('D362', '24', 'Resultado de la formulación y evaluación: VIABLE (marcar X).', 'VIABLE', None))
    a(('D364', '24', 'Resultado de la formulación y evaluación: NO VIABLE (marcar X).', 'NO VIABLE', None))
    return c


# ---------------------------------------------------------------- hojas de apoyo
def anexo_a2(ws):
    c = []
    a = c.append
    a(('C8', 'A2.1', 'Estación de conteo: provincia.', 'Provincia', None))
    a(('C9', 'A2.1', 'Estación de conteo: distrito.', 'Distrito', None))
    a(('F16', 'A2.2', 'Conteo de tráfico: mes en que se hizo.', 'Mes', 't'))
    a(('H16', 'A2.2', 'Conteo de tráfico: año en que se hizo.', 'Año', 'n'))
    dias = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
    for fila in range(18, 37):
        veh = str(ws[f'B{fila}'].value).strip()
        for k, col in enumerate('CDEFGHI'):
            a((f'{col}{fila}', 'A2.2', f'Conteo de tráfico, total del día {dias[k]}: vehículos «{veh}».', dias[k].capitalize(), 'n'))
    a(('C57', 'A2.3', 'Factor de corrección estacional (FCE) de vehículos ligeros (hoja A3, peaje más cercano).', 'F.C.E. ligeros', 'n'))
    a(('C58', 'A2.3', 'Factor de corrección estacional (FCE) de vehículos pesados (hoja A3, peaje más cercano).', 'F.C.E. pesados', 'n'))
    a(('I163', 'A2.4', '¿Existe vía alterna? (NO o SI).', '¿Existe vía alterna?', None))
    a(('C165', 'A2.4', 'Tráfico generado: porcentaje del tráfico normal (alrededor de 10 %; no más de 30 % sin sustento).', '% de tráfico', None))
    for fila in range(211, 230):
        veh = str(ws[f'B{fila}'].value).strip()
        for k in range(21):
            col = get_column_letter(3 + k)
            a((f'{col}{fila}', 'A2.5', f'Tráfico desviado de la vía alterna, año {k}: vehículos «{veh}» por día (solo si hay vía alterna; si no la hay, queda vacío).', f'Año {k}', 'n'))
    return c


def anexo_p1(ws):
    return [('C3', 'P1.1', 'Número de calzadas.', 'Número de Calzadas', None),
            ('F3', 'P1.1', 'Número de sentidos.', 'Nro de Sentidos', None),
            ('K3', 'P1.1', 'Número de carriles por sentido.', 'Nro de Carriles - Sentido', None),
            ('K6', 'P1.1', 'Tipo de pavimento para el cálculo de ejes equivalentes (Flexible o Rígido).', 'Tipo de pavimento', None)]


def anexo_b(ws):
    c = [('C6', 'B.1', 'Estado actual de la vía (resultado de la visita de campo).', 'Estado Actual', 't'),
         ('C7', 'B.1', 'Velocidad de diseño (km/h).', 'Velocidad de Diseño', 't')]
    for fila in list(range(13, 26)) + list(range(27, 36)):
        rot = str(ws[f'B{fila}'].value or '').strip()
        if not rot or rot.isupper():
            continue  # títulos (ALINEAMIENTO HORIZONTAL…)
        tipo = None if fila == 29 else 't'
        c.append((f'C{fila}', 'B.2', f'{rot}: situación sin proyecto.', 'Situación SIN PROYECTO', tipo))
        c.append((f'D{fila}', 'B.2', f'{rot}: situación con proyecto.', 'Situación CON PROYECTO', tipo))
    return c


def anexo_c(ws):
    c = []
    for alt, cols, bl in [(1, ('E', 'F', 'H', 'I', 'J', 'D', 'B', 'C', 'G'), ('C.1', 'C.2', 'C.3')),
                          (2, ('P', 'Q', 'S', 'T', 'U', 'O', 'B', 'N', 'R'), ('C.4', 'C.5', 'C.6'))]:
        lon, cant, dim, pu, tot, mant, nat, act, um = cols
        for t, (fl, ini) in enumerate([(9, 10), (20, 21), (31, 32)], 1):
            c.append((f'{lon}{fl}', bl[0], f'Alternativa {alt}, tramo {t}: longitud (km).', 'Longitud (km)', 'n'))
            for k in range(10):
                fila = ini + k
                naturaleza = str(ws[f'B{10 + k}'].value or '').strip()
                activo = str(ws[f'{act}{fila}'].value or '').strip()
                unidad = str(ws[f'{um}{fila}'].value or '').strip()
                pre = f'Alternativa {alt}, tramo {t}, {naturaleza.lower()} de «{activo}»'
                c.append((f'{cant}{fila}', bl[0], f'{pre}: cantidad de unidades físicas.', 'Unidad física – cantidad', 'n'))
                c.append((f'{dim}{fila}', bl[0], f'{pre}: dimensión física en {unidad}.', f'Dimensión física – cantidad ({unidad})', 'n'))
                c.append((f'{pu}{fila}', bl[0], f'{pre}: precio unitario (soles por {unidad}).', 'Precio unitario (soles/UM)', 'n'))
        for fila, que in [(45, 'gastos generales'), (46, 'utilidad'), (50, 'supervisión'), (51, 'expediente técnico'), (52, 'gestión del proyecto'), (53, 'liquidación')]:
            c.append((f'{tot}{fila}', bl[1], f'Alternativa {alt}: {que} (S/).', que.capitalize(), 'n'))
        for fila, que in [(68, 'mantenimiento periódico sin proyecto'), (69, 'mantenimiento rutinario con proyecto (anual)'), (70, 'mantenimiento periódico con proyecto (cada 3 años)')]:
            c.append((f'{mant}{fila}', bl[2], f'Alternativa {alt}: costo de {que}, a precios de mercado (S/ por km).', 'Precios de mercado S/ por km', 'n'))
    return c


def anexo_d1(ws):
    return [('E7', 'D1.1', 'Alternativa 1: valor residual (10 % afirmado o estabilizado, 25 % asfalto, 35 % concreto; Tabla 8 del instructivo).', 'Valor residual', None),
            ('K7', 'D1.2', 'Alternativa 2: valor residual (10 % afirmado o estabilizado, 25 % asfalto, 35 % concreto).', 'Valor residual', None)]


def anexo_e1(ws):
    c = []
    for alt, (r5, r14), bl, extra in [(1, ('BCDE', 'BCDE'), ('E1.1', 'E1.2'), [('N4', 'tipo de cambio (soles por dólar) para los COV en $/veh-km', 'T.C.', 'n'),
                                                                               ('K13', 'recorrido reducido por el tráfico desviado (km; 0 si no corresponde)', 'Recorrido reducido', 'n')]),
                                      (2, ('RSTU', 'RSTU'), ('E1.3', 'E1.4'), [('AA13', 'recorrido reducido por el tráfico desviado (km; 0 si no corresponde)', 'Recorrido reducido', 'n')])]:
        for fila, sit in [(5, 'sin proyecto'), (14, 'con proyecto')]:
            for col, que in zip(r5, ['región', 'orografía', 'superficie de rodadura', 'estado']):
                c.append((f'{col}{fila}', bl[0], f'Alternativa {alt}, situación {sit}: {que} de la vía (para el COV de la hoja E2).', que.capitalize(), None))
        for celda, que, col, tipo in extra:
            c.append((celda, bl[0], f'Alternativa {alt}: {que}.', col, tipo))
        vr = 'E100' if alt == 1 else 'U100'
        c.append((vr, bl[1], f'Alternativa {alt}: valor residual (10 % afirmado o estabilizado, 25 % asfalto, 35 % concreto).', 'Valor residual', None))
    return c


ANEXOS = [
    {'codigo': 'A2', 'hoja': 'A2.Demanda', 'titulo': 'Hoja A2. Demanda: estudio de tráfico (conteo, factores de corrección, tráfico generado y desviado)',
     'bloques': [('A2.1', 'Ubicación de la estación de conteo'), ('A2.2', 'Resultados del conteo de tráfico por día y tipo de vehículo'),
                 ('A2.3', 'Factores de corrección estacional'), ('A2.4', 'Tráfico generado'), ('A2.5', 'Tráfico desviado (de una vía alterna)')],
     'campos': anexo_a2},
    {'codigo': 'P1', 'hoja': 'P1.Ejes Equivalentes', 'titulo': 'Hoja P1. Ejes equivalentes (EE)',
     'bloques': [('P1.1', 'Parámetros para los ejes equivalentes')], 'campos': anexo_p1},
    {'codigo': 'B', 'hoja': 'B. Situación de la UP', 'titulo': 'Hoja B. Situación de la UP: estado situacional y características sin y con proyecto',
     'bloques': [('B.1', 'Condiciones iniciales del proyecto'), ('B.2', 'Características de la vía sin y con proyecto')], 'campos': anexo_b},
    {'codigo': 'C', 'hoja': 'C. Costos', 'titulo': 'Hoja C. Costos: costo de inversión y de mantenimiento por alternativa',
     'bloques': [('C.1', 'Alternativa 1: metas físicas y costos directos por tramo'), ('C.2', 'Alternativa 1: gastos generales, utilidad y otros costos'),
                 ('C.3', 'Alternativa 1: costos de mantenimiento referenciales'), ('C.4', 'Alternativa 2: metas físicas y costos directos por tramo'),
                 ('C.5', 'Alternativa 2: gastos generales, utilidad y otros costos'), ('C.6', 'Alternativa 2: costos de mantenimiento referenciales')],
     'campos': anexo_c},
    {'codigo': 'D1', 'hoja': 'D1.Evaluación (C-E)', 'titulo': 'Hoja D1. Evaluación costo-eficiencia (IMDA con proyecto ≤ 200 veh/día)',
     'bloques': [('D1.1', 'Alternativa 1: parámetros de evaluación'), ('D1.2', 'Alternativa 2: parámetros de evaluación')], 'campos': anexo_d1},
    {'codigo': 'E1', 'hoja': 'E1.Evaluación (B-C)', 'titulo': 'Hoja E1. Evaluación beneficio-costo (IMDA con proyecto > 200 veh/día)',
     'bloques': [('E1.1', 'Alternativa 1: características de la vía y tipo de cambio'), ('E1.2', 'Alternativa 1: valor residual'),
                 ('E1.3', 'Alternativa 2: características de la vía'), ('E1.4', 'Alternativa 2: valor residual')], 'campos': anexo_e1},
]


# ---------------------------------------------------------------- lectura de la base
class Base:
    def __init__(self, ruta):
        self.wb = openpyxl.load_workbook(ruta)
        self.nombres = {n: d.attr_text for n, d in self.wb.defined_names.items()}

    def rango_de(self, ws, celda):
        col, fila = coordinate_from_string(celda)
        ci = column_index_from_string(col)
        for r in ws.merged_cells.ranges:
            c1, r1, c2, r2 = range_boundaries(str(r))
            if c1 <= ci <= c2 and r1 <= fila <= r2:
                assert (c1, r1) == (ci, fila), f'{ws.title}!{celda} está dentro de {r} y no es su primera celda'
                return str(r), r2, c2
        return celda, fila, ci

    def valores(self, ref, ws):
        ref = self.nombres.get(ref, ref)
        m = re.match(r"^(?:'?(.+?)'?!)?\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$", ref)
        if not m:
            return None
        hoja = self.wb[m.group(1)] if m.group(1) else ws
        c1, r1 = column_index_from_string(m.group(2)), int(m.group(3))
        c2, r2 = (column_index_from_string(m.group(4)), int(m.group(5))) if m.group(4) else (c1, r1)
        out = []
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                v = hoja.cell(r, c).value
                if v not in (None, ''):
                    out.append(fmt(v))
        return out

    def validacion(self, ws, celda):
        for dv in ws.data_validations.dataValidation:
            if celda not in dv.sqref:
                continue
            f1 = (dv.formula1 or '').strip()
            if dv.type == 'list':
                if f1.startswith('"'):
                    return {'tipo': 'lista', 'valores': [x.strip() for x in f1.strip('"').split(',') if x.strip()]}
                if re.search(r'INDIRECT|OFFSET', f1, re.I):
                    # Provincia y distrito: la lista depende de lo elegido antes y la unión de todas las posibles
                    # (196 provincias, 1 874 distritos) es demasiado larga; se piden como texto (como en fte-adp).
                    # Con una lista vacía la propuesta y la revisión rechazaban cualquier valor.
                    return {'tipo': 'texto', 'detalle': 'Texto: el nombre tal como en la lista desplegable de la celda, que depende de lo elegido antes (departamento → provincia → distrito)'}
                vals = self.valores(f1, ws)
                if vals is not None:
                    return {'tipo': 'lista', 'valores': vals}
            if dv.type in ('decimal', 'whole'):
                return {'tipo': 'numero', 'detalle': 'Número' + (' entero' if dv.type == 'whole' else '') + (f' entre {dv.formula1} y {dv.formula2}' if dv.formula2 else '')}
        return None


def fmt(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip()


def campo(base, ws, celda, seccion, etiqueta, columna, tipo, hoja=None, codigo=None):
    c = ws[celda]
    assert c.protection.locked is False, f'{ws.title}!{celda} está bloqueada en la base'
    assert not (isinstance(c.value, str) and c.value.startswith('=')), f'{ws.title}!{celda} tiene fórmula'
    rango, fila_fin, col_fin = base.rango_de(ws, celda)
    col, fila = coordinate_from_string(celda)
    val = base.validacion(ws, celda)
    if val is None and tipo == 'n':
        val = {'tipo': 'numero', 'detalle': 'Número'}
    if (codigo, celda) in (('E1', 'E100'), ('E1', 'U100')):
        # Lista de porcentajes («10%,25%,35%»): la celda guarda la fracción.
        val = {'tipo': 'lista', 'valores': ['0.1', '0.25', '0.35'], 'ayuda': 'en la celda se elige 10 %, 25 % o 35 %; se guarda como 0.1, 0.25 o 0.35'}
    if val and val['tipo'] == 'lista' and not val['valores'] and not val.get('ayuda'):
        val = None
    fila_texto = ' '.join(re.sub(r'\s+', ' ', str(ws.cell(fila, k).value)).strip() for k in range(1, column_index_from_string(col))
                          if isinstance(ws.cell(fila, k).value, str) and not ws.cell(fila, k).value.startswith('='))[:200]
    out = {'celda': celda, 'rango': rango, 'fila': fila, 'col': column_index_from_string(col), 'filaFin': fila_fin, 'colFin': col_fin,
           'seccion': seccion, 'etiqueta': etiqueta, 'columna': columna, 'fila_texto': fila_texto,
           'ejemplo': fmt(c.value) if c.value not in (None, '') else '', 'validacion': val,
           'id': f'{codigo}!{celda}' if codigo else celda}
    if hoja:
        out['hoja'] = hoja
    return out


# ---------------------------------------------------------------- instructivo
LIMPIAR = [r'^\s*Instructivo de la Ficha T[eé]cnica Est[aá]ndar para la\s*$', r'^\s*Formulaci[oó]n y Evaluaci[oó]n de Proyectos de\s*$',
           r'^\s*Inversi[oó]n en Carreteras Interurbanas(?: V\.2)?\s*$', r'^\s*P[aá]gina \d+ de 62\s*$', r'^_{10,}\s*$']


def limpio(lineas):
    out = []
    for l in lineas:
        l = l.replace('\f', '').rstrip()
        if any(re.match(p, l) for p in LIMPIAR):
            continue
        if not l.strip() and (not out or not out[-1].strip()):
            continue
        out.append(l)
    # Sin sangría: en Markdown 4 espacios al inicio harían un bloque de código (las tablas pierden su alineación
    # a la izquierda, pero conservan sus columnas separadas por espacios).
    return '\n'.join(l.strip() for l in out).strip()


def buscar(lineas, patron, desde=0):
    for i in range(desde, len(lineas)):
        if re.match(r'^\s*' + patron, lineas[i]) and '.....' not in lineas[i]:  # no el índice
            return i
    raise SystemExit(f'no se encontró en el instructivo: {patron}')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = Base(XLSX)
    ws = base.wb[PRINCIPAL]
    lineas = INSTRUCTIVO.read_text(encoding='utf-8').split('\n')
    # el cuerpo empieza en el segundo «I. ASPECTOS GENERALES» (el primero es el índice)
    inicio = buscar(lineas, r'I\.\s+ASPECTOS GENERALES', buscar(lineas, r'SIGLAS Y ABREVIATURAS'))
    pos, desde = [], inicio
    for (nid, _, _, _, pat) in NUMERALES:
        i = buscar(lineas, pat, desde)
        pos.append(i)
        desde = i + 1
    fin = buscar(lineas, FIN_CUERPO, desde)
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    secciones = []
    for k, (nid, titulo, f1, f2, _) in enumerate(NUMERALES):
        hasta = pos[k + 1] if k + 1 < len(pos) else fin
        texto = limpio(lineas[pos[k] + 1:hasta])  # sin la línea del título (va en el encabezado)
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{texto}\n', encoding='utf-8')
        padre = nid.rsplit('.', 1)[0] if '.' in nid else None
        secciones.append({'id': nid, 'titulo': titulo, 'padre': padre, 'archivo': archivo, 'caracteres': len(texto), 'filaIni': f1, 'filaFin': f2})
    for a in ANEXOS:
        partes = []
        for ini, fin_p in TEXTO_ANEXOS[a['codigo']]:
            i = buscar(lineas, ini, inicio)
            j = buscar(lineas, fin_p, i + 1)
            partes.append(limpio(lineas[i:j]))
        texto = '\n\n'.join(partes)
        archivo = f'instructivo/{a["codigo"]}.md'
        (SALIDA / archivo).write_text(f'# {a["titulo"]}\n\n{texto}\n', encoding='utf-8')
        secciones.append({'id': a['codigo'], 'titulo': a['titulo'], 'padre': None, 'archivo': archivo, 'caracteres': len(texto), 'filaIni': 0, 'filaFin': 0})

    campos = [campo(base, ws, *x) for x in campos_principal(ws)]
    ids = [c['id'] for c in campos]
    assert len(ids) == len(set(ids)), 'campos repetidos en la hoja principal'
    anexos = {'hojas': []}
    for a in ANEXOS:
        h = base.wb[a['hoja']]
        cs = [campo(base, h, *x, hoja=a['hoja'], codigo=a['codigo']) for x in a['campos'](h)]
        assert len({c['id'] for c in cs}) == len(cs), ('campos repetidos', a['codigo'])
        anexos['hojas'].append({'codigo': a['codigo'], 'hoja': a['hoja'], 'titulo': a['titulo'],
                                'bloques': [{'id': i, 'titulo': t} for i, t in a['bloques']], 'campos': cs, 'tablas': []})

    escribir = lambda nombre, datos: (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    escribir('campos.json', campos)
    escribir('secciones.json', secciones)
    escribir('anexos.json', anexos)
    sin_regla = [c['id'] for c in campos if not c['validacion'] and c['etiqueta'].endswith('marcar X si aplica.')]
    assert not sin_regla, ('casillas sin lista X/-', sin_regla)
    print(f'campos.json: {len(campos)} campos de la hoja principal')
    for h in anexos['hojas']:
        print(f'  {h["codigo"]} {h["hoja"]}: {len(h["campos"])} campos')
    print(f'secciones.json: {len(secciones)} numerales; instructivo/: {len(secciones)} archivos')


if __name__ == '__main__':
    main()
