"""Genera campos.json, secciones.json, anexos.json e instructivo/*.md de la FTE «Infraestructura de Riego» (MIDAGRI,
R.M. N° 0044-2021-MIDAGRI) a partir de la ficha en blanco (base.xlsx, ver preparar_base.py) y del instructivo oficial.

Lee el XML del libro (no openpyxl: pierde las validaciones x14 y los controles). El motor es el de fte-adp.

Qué es un campo
  - Toda celda desbloqueada, sin fórmula y vacía de una fila y columna visibles (la de arriba a la izquierda si está
    combinada). La alternativa 3 está oculta en la base y no entra.
  - Casillas y botones de opción: su celda enlazada (columnas XFA:XFD), con el texto de la casilla como rótulo.
    Valen VERDADERO o FALSO.
  - Conclusiones y recomendaciones: las celdas de texto que se llenan, con su encabezado de fábrica.
  Nunca una celda con fórmula.

Numerales: la hoja principal es «DATOS GENERALES» (sección 1); las demás hojas son anexos con su código. En las hojas
numeradas, el numeral de cada campo es el del FORMATO («2.01», «11.03»…); en las hojas de cálculo (balance hídrico,
gestión del riesgo…) los grupos de filas están en BLOQUES. El instructivo oficial es un escaneo que numera distinto
varias secciones: se usa su texto depurado (instructivo_fuente.md), ya con la numeración del formato.

Uso:
  python generar.py              escribe los archivos
  python generar.py --ver S11    además imprime los campos de esa hoja (código o «1» para la principal)
"""
import json
import os
import re
import sys
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(AQUI, 'base.xlsx')
INSTRUCTIVO = os.path.join(AQUI, 'instructivo_fuente.md')

XFA = 16381
MAX_LISTA = 90  # una lista más larga (provincias, distritos…) se pide como texto
PRINCIPAL = 'DATOS GENERALES'

# hoja → código de anexo, número de sección del formato y título
HOJAS = [
    dict(hoja='DATOS GENERALES', codigo=None, n=1, titulo='Datos generales'),
    dict(hoja='AREA DE ESTUDIO', codigo='S2', n=2, titulo='Área de estudio'),
    dict(hoja='UNIDAD PRODUCTORA', codigo='S3', n=3, titulo='Unidad productora'),
    dict(hoja='INVOLUCRADOS', codigo='S4', n=4, titulo='Involucrados'),
    dict(hoja='PROBLEMA-OBJETIVO', codigo='S5', n=5, titulo='Problema y objetivo'),
    dict(hoja='HORIZONTE DE EVALUACIÓN', codigo='S6', n=6, titulo='Horizonte de evaluación'),
    dict(hoja='BRECHA DE SERVICIO', codigo='S7', n=7, titulo='Brecha del servicio'),
    dict(hoja='ANALISIS TÉCNICO', codigo='S8', n=8, titulo='Análisis técnico'),
    dict(hoja='GESTIÓN', codigo='S9', n=9, titulo='Gestión del proyecto'),
    dict(hoja='SOSTENIBILIDAD', codigo='S10', n=10, titulo='Sostenibilidad'),
    dict(hoja='COSTO TOTAL', codigo='S11', n=11, titulo='Costo del proyecto'),
    dict(hoja='EVALUACION SOCIAL', codigo='S12', n=12, titulo='Evaluación social'),
    dict(hoja='MARCO LOGICO', codigo='S13', n=13, titulo='Marco lógico'),
    dict(hoja='CONCLUSIONES', codigo='S14', n=14, titulo='Conclusiones y recomendaciones'),
    dict(hoja='Protocolo final', codigo='PRO', n=None, titulo='Protocolo de evaluación de la ficha técnica'),
    dict(hoja='ReporteBalance', codigo='BAL', n=None, titulo='Balance hídrico (demanda y oferta de agua)'),
    dict(hoja='Evaluacion_economicaAnexo', codigo='VNP', n=None, titulo='Valor neto de la producción agrícola a precios sociales'),
    dict(hoja='Informacion', codigo='FUE', n=None, titulo='Gestión del riesgo: fuentes de información sobre peligros'),
    dict(hoja='Area de Impacto', codigo='IMP', n=None, titulo='Gestión del riesgo: área de impacto de cada peligro'),
    dict(hoja='Caracterizacion', codigo='CAR', n=None, titulo='Gestión del riesgo: caracterización de peligros'),
    dict(hoja='Vulnerabilidad', codigo='VUL', n=None, titulo='Gestión del riesgo: vulnerabilidad sin proyecto'),
    dict(hoja='Vulnerabilidad_AT', codigo='VAT', n=None, titulo='Gestión del riesgo: vulnerabilidad con proyecto'),
    dict(hoja='MRR MACC (COSTOS)', codigo='MRR', n=None, titulo='Medidas de reducción de riesgos y de adaptación al cambio climático'),
    dict(hoja='Resumen', codigo='RES', n=None, titulo='Gestión del riesgo: resumen'),
]

# Títulos de los numerales del formato (y de las hojas de cálculo).
TITULOS = {
    '1': 'Datos generales',
    '1.01': 'Institucionalidad',
    '1.02': 'Responsabilidad funcional y tipología del proyecto de inversión',
    '1.03': 'Nombre del proyecto de inversión',
    '1.04': 'Alineamiento y contribución al cierre de una brecha prioritaria',
    '2': 'Área de estudio',
    '2.01': 'Localización del área de estudio del proyecto',
    '2.02': 'Localización del área de influencia del proyecto',
    '2.03': 'Croquis con la ubicación de los beneficiarios y de los elementos de la Unidad Productora',
    '2.04': 'Análisis de las características (físicas, accesibilidad, disponibilidad de servicios, insumos) del área de estudio',
    '2.05': 'Peligros que pueden ocurrir en el área de estudio',
    '2.06': 'Caracterización de peligros en el área de estudio',
    '3': 'Unidad productora',
    '3.01': 'Nombre de la Unidad Productora',
    '3.02': 'Código de la Unidad Productora',
    '3.03': 'Localización geográfica de la Unidad Productora',
    '3.04': 'Información general de la Unidad Productora',
    '3.05': 'Diagnóstico de procesos de la Unidad Productora',
    '3.06': 'Diagnóstico de los activos de la UP',
    '3.07': 'Prácticas de mantenimiento de la UP',
    '3.08': 'Evolución de la producción de servicio provisto a los usuarios',
    '3.09': 'Exposición de la UP frente a los peligros identificados',
    '3.10': 'Vulnerabilidad de la UP por factores de fragilidad y resiliencia',
    '3.11': 'Estimación de daños y pérdidas',
    '3.12': 'Mapa de peligros de la UP y su área de influencia',
    '4': 'Involucrados',
    '4.01': 'Descripción de la población afectada',
    '4.02': 'Descripción de otros involucrados',
    '4.03': 'Matriz de involucrados',
    '4.04': 'Percepción de riesgo por los pobladores',
    '5': 'Problema y objetivo',
    '5.01': 'Definición del problema, sus causas y efectos',
    '5.02': 'Definición de los objetivos del proyecto',
    '5.03': 'Descripción de las alternativas de solución al problema',
    '6': 'Horizonte de evaluación',
    '6.01': 'Horizonte de evaluación',
    '7': 'Brecha del servicio',
    '7.01': 'Definición y caracterización del servicio',
    '7.02': 'Análisis de la demanda del servicio',
    '7.03': 'Proyección de la demanda del servicio',
    '7.04': 'Estimación de la oferta optimizada (sin proyecto)',
    '7.05': 'Proyección de la oferta del servicio',
    '7.06': 'Brecha del servicio (balance oferta optimizada sin proyecto – demanda con proyecto)',
    '8': 'Análisis técnico',
    '8.01': 'Análisis de tamaño',
    '8.02': 'Análisis de localización',
    '8.03': 'Análisis de tecnología',
    '8.04': 'Identificación de medidas de reducción del riesgo de desastres',
    '8.05': 'Resumen de las alternativas técnicas',
    '8.06': 'Metas físicas de los activos que se buscan crear o intervenir con el proyecto',
    '8.07': 'Análisis de exposición de los activos del proyecto',
    '8.08': 'Análisis de vulnerabilidad con proyecto',
    '8.09': 'Riesgo residual, daños y pérdidas del proyecto de inversión',
    '9': 'Gestión del proyecto',
    '9.01': 'Plan de implementación',
    '9.02': 'Modalidad de ejecución del proyecto',
    '9.03': 'Requerimientos institucionales y normativos en la fase de Ejecución y la fase de Funcionamiento',
    '9.04': 'Entidad u órgano que estará a cargo de la operación y mantenimiento',
    '9.05': 'Fuente de financiamiento',
    '10': 'Sostenibilidad',
    '10.01': 'Sostenibilidad financiera: tarifa, ingresos y cobertura de la operación y mantenimiento',
    '10.02': 'Descripción de la capacidad institucional en la sostenibilidad del proyecto',
    '10.03': 'Gestión integral de los riesgos',
    '11': 'Costo del proyecto',
    '11.01': 'Costo de ejecución física de las acciones',
    '11.02': 'Costos de operación y mantenimiento con y sin proyecto',
    '11.03': 'Cronograma de inversión de metas financieras',
    '11.04': 'Cronograma de metas físicas',
    '12': 'Evaluación social',
    '12.01': 'Beneficios sociales',
    '12.02': 'Costos sociales',
    '12.03': 'Flujo de beneficios y costos a precios sociales',
    '12.04': 'Indicadores de rentabilidad social',
    '12.05': 'Análisis de sensibilidad',
    '13': 'Marco lógico',
    '13.01': 'Matriz de marco lógico',
    '14': 'Conclusiones y recomendaciones',
    '14.01': 'Conclusiones',
    '14.02': 'Recomendaciones',
}
TITULOS.update({h['codigo']: h['titulo'] for h in HOJAS if h['n'] is None and h['codigo'] != 'PRO'})

# Filas de la hoja principal por numeral (no tiene encabezados numerados).
FILAS_PRINCIPAL = [('1.01', 1, 24), ('1.02', 25, 39), ('1.03', 40, 47), ('1.04', 48, 200)]
ENCABEZADO_CORREGIDO = {('AREA DE ESTUDIO', 'B32'): '2.03'}  # su encabezado pasa de 200 caracteres
# Grupos de filas de las hojas de cálculo: hoja → [(id, fila_ini, fila_fin, título)]
BLOQUES = {
    'ReporteBalance': [
        ('BAL.1', 1, 47, 'Fuente de agua, punto de captación y caudal disponible'),
        ('BAL.2', 48, 72, 'Evapotranspiración potencial (ETo)'),
        ('BAL.3', 73, 94, 'Precipitación efectiva'),
        ('BAL.4', 95, 144, 'Cédula de cultivos sin y con proyecto'),
        ('BAL.5', 145, 161, 'Eficiencias, horas y frecuencia de riego'),
        ('BAL.6', 162, 260, 'Factores de cultivo (Kc) del estudio'),
    ],
    'Evaluacion_economicaAnexo': [
        ('VNP.SP', 1, 111, 'Costos, rendimientos y precios sin proyecto'),
        ('VNP.CP', 112, 400, 'Costos, rendimientos y precios con proyecto'),
    ],
}
TITULOS.update({k: t for bs in BLOQUES.values() for k, _, _, t in bs})

EXCLUIR = {}
COLUMNAS_FUERA = {}
# Alternativa de los bloques que el formato no rotula con «ALTERNATIVA N»: hoja → [(fila_ini, fila_fin, n)]
ALT_FILAS = {
    'PROBLEMA-OBJETIVO': [(104, 113, 1), (114, 123, 2)],
    'ANALISIS TÉCNICO': [(59, 63, 1), (64, 68, 2)],
}

# Rótulos que el formato arma con fórmulas (vacíos en la ficha en blanco) o que quedan lejos de la celda.
# Cada ajuste vale para las filas [a, b] y para las mismas filas desplazadas (la alternativa 2 repite el bloque).
#   fila:    rótulo de la fila. {k} = n.º de fila dentro del rango; {auto} = el rótulo leído de la hoja;
#            {a} y {b} = su primera y su última parte; {blk} = n.º de bloque cuando hay «paso» o «matriz»;
#            {j} = posición dentro del bloque cuando hay «matriz».
#   paso:    (base, tamaño) bloques con una fila de título, que no se rotula.   matriz: (base, tamaño) bloques seguidos.
#   cols:    columna → encabezado.   serie: (col_ini, col_fin, texto con {k}, {k0} o {k5}) para columnas numeradas.
#   filaCols: columna → rótulo de la fila (dos listas independientes puestas lado a lado).
#   valid:   columna → 'texto' o 'numero': regla de la celda cuando la del formato confunde.
# Las metas de 8.06 (que salen de 5.03) se reparten por su naturaleza: «Implementación» va a la tabla Intangibles y el
# resto a la tabla Infraestructura, cada una en el orden de 8.06.
ACC_INFRA = 'Tabla Infraestructura · fila {k}: la {k}.ª meta de 8.06 de infraestructura o equipos (las de «Implementación» no van en esta tabla)'
ACC_INTAN = 'Tabla Intangibles · fila {k}: la {k}.ª meta de 8.06 de naturaleza «Implementación» (contando solo las de «Implementación»)'
MRR_INFRA = 'Medida de reducción del riesgo o de mitigación ambiental {k} (infraestructura)'
MRR_INTAN = 'Medida de reducción del riesgo o de mitigación ambiental {k} (intangibles)'
COLS_MRR = {'B': 'Naturaleza de la acción', 'E': 'Activo', 'J': 'Unidad física · Cantidad', 'L': 'Dimensión física · Cantidad (ml)', 'M': 'Costo unitario (S/)'}
OM_SOCIAL = {'C': 'Composición porcentual del costo', 'E': 'Factor de corrección a precios sociales'}
PELIGRO = '{}.º peligro marcado SI en 2.05'
FRAGIL = {'F': 'Fragilidad por tipo de construcción · descripción', 'J': 'Fragilidad por tipo de construcción · calificación (0 baja, 1 media, 2 alta)',
          'K': 'Fragilidad por mantenimiento · descripción', 'P': 'Fragilidad por mantenimiento · calificación (0 baja, 1 media, 2 alta)'}
RESIL = {'D': 'Resiliencia por capacidades del operador · descripción', 'I': 'Resiliencia por capacidades del operador · calificación (2 alta, 1 media, 0 baja)',
         'J': 'Resiliencia por organización para la respuesta · descripción', 'P': 'Resiliencia por organización para la respuesta · calificación (2 alta, 1 media, 0 baja)'}
CON_MRR = {'D': 'Medida (MRR o MACC)', 'L': 'Elemento del riesgo que reduce', 'N': 'Peligro (como en 2.05)', 'P': 'Costo (S/)'}
MES = {c: f'Kc mensual del cultivo en {m}' for c, m in zip('BCDEFGHIJKLM', ('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'setiembre', 'octubre', 'noviembre', 'diciembre'))}
ETO = {
    'D': 'Dato mensual 1: evaporación en mm/día (tanque), temperatura media °C (Hargreaves), temperatura mínima °C (Penman-Monteith) o ETo en mm/día (ETo del estudio)',
    'E': 'Dato mensual 2: coeficiente del tanque (tanque), humedad relativa % (Hargreaves) o temperatura máxima °C (Penman-Monteith)',
    'F': 'Dato mensual 3: solo Penman-Monteith, humedad relativa %',
    'G': 'Dato mensual 4: solo Penman-Monteith, velocidad del viento en km/día',
    'H': 'Dato mensual 5: solo Penman-Monteith, horas de sol por día',
}
EFICIENCIA = {'C': 'Situación actual (sin proyecto)', 'I': 'Situación futura (con proyecto)'}


def vnp(filas, que, sit):
    return dict(filas=filas, fila=f'{que} · {sit} · cultivo {{k}} (el de la fila {{k}} de la cédula {sit})', cols={'C': 'Año 1 (el formato lo repite en los demás años)'}, valid={'C': 'numero'})


def fuente(filas, texto):
    return dict(filas=filas, fila=texto, cols=dict.fromkeys('BEG', ''))


AJUSTES = {
    'DATOS GENERALES': [
        dict(filas=(58, 58), fila='Contribución al cierre de brecha', cols={'M': 'Valor (número de sistemas de riego que el proyecto mejora; lo usual es 1)'}, valid={'M': 'numero'}),
    ],
    'AREA DE ESTUDIO': [
        dict(filas=(37, 37), fila='Fuente de información del croquis del área de estudio', cols={'G': ''}),
        dict(filas=(54, 54), fila='Accesibilidad y dinámica económica del área de estudio', cols={'B': ''}),
        dict(filas=(60, 69), filaCols={'B': 'Servicio público {k}', 'H': 'Servicio público {k}', 'P': 'Recurso o insumo {k}', 'V': 'Recurso o insumo {k}'}, cols={'B': 'Servicio público', 'H': 'Descripción', 'P': 'Recurso o insumo que hay en la zona para el proyecto', 'V': 'Descripción'}),
        dict(filas=(90, 105), fila='Peligro {auto}', cols={'G': '¿Puede afectar a la Unidad Productora? (SI/NO)', 'I': 'Fuente de información revisada', 'Q': '¿Requiere más información de campo?'}),
    ],
    'UNIDAD PRODUCTORA': [
        dict(filas=(14, 14), fila='Nombre de la Unidad Productora', cols={'F': ''}),
        dict(filas=(16, 16), fila='Código de la Unidad Productora (si el sector lo definió)', cols={'J': ''}),
        dict(filas=(23, 25), cols={'O': 'Coordenadas · Este', 'Q': 'Coordenadas · Norte'}),
        dict(filas=(31, 31), fila='Información general de la Unidad Productora', valid={c: 'numero' for c in 'BEFHI'}, cols={'B': 'Área bajo riego (ha)', 'E': 'Número de usuarios', 'F': 'Tarifa actual (S/ por m3)', 'G': 'Resolución que aprueba la tarifa', 'H': 'Caudal (m3/s)', 'I': 'Longitud (km)'}),
        dict(filas=(39, 39), fila='Proceso Captación/Derivación', cols={'M': 'Situación actual'}),
        dict(filas=(40, 40), fila='Proceso Conducción', cols={'M': 'Situación actual'}),
        dict(filas=(41, 41), fila='Proceso Distribución', cols={'M': 'Situación actual'}),
        *[dict(filas=fs, fila=t, cols={'E': 'Activo', 'G': 'Norma técnica del sector', 'I': '¿Cumple con los estándares de calidad del sector? (Si/No)', 'J': 'Estado situacional', 'O': 'Acciones correctivas'})
          for fs, t in (((48, 52), 'Activo de Captación/Derivación {k}'), ((53, 56), 'Activo de Conducción {k}'), ((57, 60), 'Activo de Distribución {k}'), ((61, 61), 'Activo intangible de Gestión'))],
        dict(filas=(66, 66), fila='¿Se dispone de un plan operativo aprobado?'),
        dict(filas=(68, 68), fila='Documento que aprueba el plan operativo (si la respuesta fue Sí)', cols={'B': ''}),
        dict(filas=(73, 85), fila='Mantenimiento del activo de la fila {k} de 3.06 (el formato trae aquí su nombre)', cols={'G': 'Fecha del último mantenimiento'}),
        dict(filas=(91, 91), fila='Volumen de agua para riego provisto en los últimos cinco años (metros cúbicos por año)', serie=('F', 'J', 'Año -{k5}'), valid={c: 'numero' for c in 'FGHIJ'}),
        dict(filas=(96, 131), matriz=(96, 6), fila='Activo expuesto {blk} · ' + PELIGRO.format('{j}'), cols={'B': 'Elemento o activo expuesto {blk} (nombre)', 'F': 'Exposición (Si/No)', 'G': '¿Es posible disminuir la exposición? (Si/No)', 'I': 'Comentario'}),
        dict(filas=(163, 198), matriz=(163, 6), fila='Daños y pérdidas · ' + PELIGRO.format('{blk}') + ' · activo expuesto {j} de 3.09', cols={'G': 'Tramo', 'J': 'Total', 'K': 'Daños y pérdidas'}),
        dict(filas=(204, 206), cols={'E': 'Mapa de peligros · fuente de información', 'N': 'Activo expuesto {k} del mapa de peligros', 'Q': 'Activo expuesto {k} del mapa · coordenada Este', 'S': 'Activo expuesto {k} del mapa · coordenada Norte'}, fila=''),
    ],
    'INVOLUCRADOS': [
        dict(filas=(16, 16), fila='Población afectada por el problema (los futuros beneficiarios)', cols={'B': 'Total de la población afectada (habitantes)', 'E': 'Tipo de población', 'K': 'Fuente de información'}, valid={'B': 'numero'}),
        dict(filas=(22, 22), fila='Otros involucrados: población distinta de la afectada (ej. el total de habitantes del distrito)', cols={'B': 'Total de la población (habitantes)', 'E': 'Tipo de población', 'K': 'Fuente de información'}, valid={'B': 'numero'}),
        dict(filas=(30, 39), fila='Agente involucrado {k}', cols={'B': 'Agente involucrado (nombre, de la lista)', 'E': 'Posición'}),
        dict(filas=(44, 49), fila='Percepción del ' + PELIGRO.format('{k}'), cols={'B': 'Cantidad de encuestados (total)', 'H': 'Percepción del riesgo por los pobladores'}, valid={'B': 'numero'}),
        dict(filas=(53, 53), fila='Percepción de riesgo · análisis de los resultados', cols={'B': ''}),
    ],
    'PROBLEMA-OBJETIVO': [
        dict(filas=(22, 24), fila='Causa directa 1', cols={'B': 'Causa directa (de la lista)', 'F': 'Sustento (evidencias)', 'J': 'Causa indirecta 1.{k}'}),
        dict(filas=(25, 27), fila='Causa directa 2', cols={'B': 'Causa directa (de la lista)', 'F': 'Sustento (evidencias)', 'J': 'Causa indirecta 2.{k}'}),
        dict(filas=(37, 39), fila='Efecto directo 1', cols={'B': 'Efecto directo (de la lista)', 'F': 'Sustento del efecto directo (evidencias)', 'J': 'Efecto indirecto 1.{k}', 'N': 'Sustento del efecto indirecto 1.{k}'}),
        dict(filas=(40, 42), fila='Efecto directo 2', cols={'B': 'Efecto directo (de la lista)', 'F': 'Sustento del efecto directo (evidencias)', 'J': 'Efecto indirecto 2.{k}', 'N': 'Sustento del efecto indirecto 2.{k}'}),
        dict(filas=(56, 73), matriz=(56, 3), fila='Acción a {blk}.{j} (medio fundamental {blk}, el de la {blk}.ª causa indirecta)', cols={'G': 'Naturaleza de la acción', 'I': 'Activo'}),
        dict(filas=(104, 113), desplazos=(0, 10), fila='Acciones de la alternativa, fila {k}', cols={'B': 'Descripción de la alternativa', 'F': 'Acción excluyente (Ae) · código, ej. «a 1.1»', 'J': 'Acción independiente (Ai) · código, ej. «a 6.1»', 'N': 'Acción complementaria (Ac) · código, ej. «a 2.1»'}),
    ],
    'HORIZONTE DE EVALUACIÓN': [
        dict(filas=(17, 17), fila='Años de ejecución del proyecto (con los estudios definitivos)', cols={'H': 'Alternativa 1', 'J': 'Alternativa 2'}, valid={'H': 'numero', 'J': 'numero'}),
        dict(filas=(24, 24), fila='Vida útil de diseño de la infraestructura (años)', cols={'H': 'Alternativa 1', 'J': 'Alternativa 2'}, valid={'H': 'numero', 'J': 'numero'}),
        dict(filas=(26, 26), fila='Tiempo que durará la demanda por el servicio (años)', cols={'H': 'Alternativa 1', 'J': 'Alternativa 2'}, valid={'H': 'numero', 'J': 'numero'}),
    ],
    'BRECHA DE SERVICIO': [
        dict(filas=(43, 44), fila='Oferta optimizada · activo 1 (Estructura de Captación)', cols={'I': 'Acción de optimización {k}', 'L': 'Capacidad optimizada (Hm3 al año)'}, valid={'L': 'numero'}),
        dict(filas=(45, 46), fila='Oferta optimizada · activo 2 (si el documento da otro)', cols={'D': 'Activo', 'G': 'Capacidad actual (Hm3 al año)', 'I': 'Acción de optimización {k}', 'L': 'Capacidad optimizada (Hm3 al año)'}, valid={'G': 'numero', 'L': 'numero'}),
    ],
    'ANALISIS TÉCNICO': [
        *[dict(filas=fs, fila=t, cols={'E': 'Activo', 'G': 'Tipo de tecnología', 'I': 'Factor que condiciona la tecnología 1', 'J': 'Factor que condiciona la tecnología 2', 'K': 'Factor que condiciona la tecnología 3', 'L': 'Sustento'})
          for fs, t in (((34, 36), 'Tecnología de captación/derivación {k}'), ((37, 39), 'Tecnología de conducción {k}'), ((40, 43), 'Tecnología de distribución {k}'))],
        dict(filas=(49, 49), fila='Medidas de reducción del riesgo de desastres del proyecto', cols={'B': ''}),
        dict(filas=(59, 63), desplazos=(0, 5), fila='Resumen de la alternativa técnica', cols={'D': 'Tamaño', 'F': 'Localización', 'H': 'Tecnología {k}', 'J': 'Resultado final', 'L': 'Características relevantes del diseño técnico preliminar', 'N': 'Documentos que respaldan el diseño técnico preliminar'}),
        dict(filas=(89, 106), desplazos=(0, 37), fila='Meta física {k}: la {k}.ª acción de la alternativa en 5.03 (primero las excluyentes, luego las independientes y luego las complementarias)', cols={
            'I': 'Unidad física · Cantidad (número de estructuras o actividades)', 'K': 'Dimensión física · Cantidad (en la unidad del activo: ml o und)'}),
        dict(filas=(239, 274), matriz=(239, 6), fila='Exposición con proyecto · activo {blk} de 3.09 · ' + PELIGRO.format('{j}'), cols={'F': 'Exposición (Si/No)', 'G': '¿Se puede cambiar a una localización con menos exposición? (Si/No)', 'I': 'Comentario'}),
        dict(filas=(310, 345), matriz=(310, 6), fila='Daños y pérdidas con proyecto · ' + PELIGRO.format('{blk}') + ' · activo {j} de 3.09', cols={'G': 'Tramo', 'J': 'Total', 'K': 'Daños y pérdidas'}),
    ],
    'GESTIÓN': [
        dict(filas=(15, 15), fila='Duración de la fase de Ejecución', cols={'D': 'Años', 'E': 'Meses'}),
        dict(filas=(21, 26), fila='Expediente técnico o documento equivalente · {auto}'),
        dict(filas=(28, 33), fila='Supervisión · {auto}'),
        dict(filas=(35, 45), fila='Ejecución · {auto}'),
        dict(filas=(64, 68), fila='Fase de Formulación y Evaluación · {auto}', cols={'H': 'Estado situacional'}),
        dict(filas=(70, 74), fila='Fase de Ejecución · {auto}', cols={'H': 'Estado situacional'}),
        dict(filas=(78, 78), fila='Entidad u órgano a cargo de la operación y mantenimiento', cols={'B': ''}),
    ],
    'SOSTENIBILIDAD': [
        dict(filas=(20, 20), fila='Tarifa con proyecto', cols={'E': 'Tarifa que se cobrará a los usuarios (S/ por m3)'}, valid={'E': 'numero'}),
        dict(filas=(33, 33), fila='Análisis del flujo de caja: grado de autosostenibilidad', cols={'B': ''}),
        dict(filas=(50, 58), fila='Riesgo {k}', cols={'B': 'Tipo de riesgo', 'E': 'Descripción del riesgo', 'H': 'Probabilidad de ocurrencia', 'J': 'Impacto', 'L': 'Medidas de mitigación'}),
    ],
    'COSTO TOTAL': [
        dict(filas=(21, 29), desplazos=(0, 90), fila=ACC_INFRA, cols={'M': 'Costo unitario por unidad de la dimensión física (S/)'}),
        dict(filas=(31, 36), desplazos=(0, 90), fila=MRR_INFRA, cols=COLS_MRR),
        dict(filas=(41, 43), desplazos=(0, 90), cols={'M': 'Infraestructura · costos indirectos e impuestos · monto a precios de mercado (S/)'}),
        dict(filas=(54, 74), desplazos=(0, 90), fila=ACC_INTAN, cols={'M': 'Costo unitario por unidad física (S/)'}),
        dict(filas=(76, 81), desplazos=(0, 90), fila=MRR_INTAN, cols=COLS_MRR),
        dict(filas=(86, 88), desplazos=(0, 90), cols={'M': 'Intangibles · costos indirectos e impuestos · monto a precios de mercado (S/)'}),
        dict(filas=(96, 100), desplazos=(0, 90), cols={'M': 'Otros costos de inversión · monto a precios de mercado (S/)'}),
        dict(filas=(410, 410), desplazos=(0, 26), fila='Fecha prevista de inicio de operaciones (mes y año)', cols={'G': ''}),
        dict(filas=(417, 420), desplazos=(0, 26), fila='SIN PROYECTO · MANTENIMIENTO · {b}', serie=('F', 'O', 'Monto anual en soles · Año {k}')),
        dict(filas=(422, 422), desplazos=(0, 26), fila='SIN PROYECTO · OPERACIÓN · {b}', serie=('F', 'O', 'Monto anual en soles · Año {k}')),
        dict(filas=(424, 427), desplazos=(0, 26), fila='CON PROYECTO · MANTENIMIENTO · {b}', serie=('F', 'O', 'Monto anual en soles · Año {k}')),
        dict(filas=(429, 429), desplazos=(0, 26), fila='CON PROYECTO · OPERACIÓN · {b}', serie=('F', 'O', 'Monto anual en soles · Año {k}')),
        dict(filas=(515, 517), desplazos=(0, 74), cols={'F': 'Cronograma de inversión'}),
        dict(filas=(524, 532), desplazos=(0, 74), fila=ACC_INFRA, serie=('I', 'P', 'Cronograma de inversión, monto en soles · Periodo {k}')),
        dict(filas=(534, 539), desplazos=(0, 74), fila=MRR_INFRA, serie=('I', 'P', 'Cronograma de inversión, monto en soles · Periodo {k}')),
        dict(filas=(541, 561), desplazos=(0, 74), fila=ACC_INTAN, serie=('I', 'P', 'Cronograma de inversión, monto en soles · Periodo {k}')),
        dict(filas=(563, 568), desplazos=(0, 74), fila=MRR_INTAN, serie=('I', 'P', 'Cronograma de inversión, monto en soles · Periodo {k}')),
        dict(filas=(573, 576), desplazos=(0, 74), serie=('D', 'K', 'Cronograma de otros costos, monto en soles · Periodo {k}')),
        dict(filas=(584, 584), desplazos=(0, 74), fila='Aporte de los beneficiarios (S/)', cols={'F': 'Monto de inversión financiado con aporte de los beneficiarios'}, valid={'F': 'numero'}),
        dict(filas=(818, 826), desplazos=(0, 54), fila=ACC_INFRA, serie=('J', 'Q', 'Cronograma de metas físicas, % de avance físico · Periodo {k}')),
        dict(filas=(828, 833), desplazos=(0, 54), fila=MRR_INFRA, serie=('J', 'Q', 'Cronograma de metas físicas, % de avance físico · Periodo {k}')),
        dict(filas=(835, 855), desplazos=(0, 54), fila=ACC_INTAN, serie=('J', 'Q', 'Cronograma de metas físicas, % de avance físico · Periodo {k}')),
        dict(filas=(857, 862), desplazos=(0, 54), fila=MRR_INTAN, serie=('J', 'Q', 'Cronograma de metas físicas, % de avance físico · Periodo {k}')),
    ],
    'EVALUACION SOCIAL': [
        dict(filas=(38, 176), paso=(37, 7), fila='Acción {blk} (la {blk}.ª acción con costo de 11.01) · {auto}', cols={'C': 'Composición porcentual del costo de la acción', 'E': 'Factor de corrección a precios sociales'}),
        dict(filas=(265, 267), fila='Mantenimiento incremental · Personal · {b}', cols=OM_SOCIAL),
        dict(filas=(269, 274), fila='Mantenimiento incremental · Bienes · {b}', cols=OM_SOCIAL),
        dict(filas=(276, 281), fila='Mantenimiento incremental · Servicios · {b}', cols=OM_SOCIAL),
        dict(filas=(283, 288), fila='Mantenimiento incremental · Otros · {b}', cols=OM_SOCIAL),
        dict(filas=(291, 296), fila='Operación incremental · Actividades de operación en general · {b}', cols=OM_SOCIAL),
    ],
    'MARCO LOGICO': [
        dict(filas=(24, 39), fila='Acción {k} del marco lógico (la meta física {k} de 8.06; el formato trae su nombre)', cols={'E': 'Indicadores'}),
    ],
    'ReporteBalance': [
        dict(filas=(4, 4), fila='Nombre de la fuente de agua (río, quebrada, laguna)', cols={'C': ''}),
        dict(filas=(6, 6), fila='Nombre de la unidad hidrográfica (cuenca)', cols={'D': ''}),
        dict(filas=(12, 12), fila='Punto de captación', cols={'B': 'Departamento', 'H': 'Provincia'}),
        dict(filas=(13, 13), fila='Punto de captación', cols={'B': 'Distrito', 'H': 'Localidad'}),
        dict(filas=(15, 15), fila='Punto de captación · coordenadas UTM WGS 84', cols={'F': 'Norte (m)', 'J': 'Este (m)'}, valid={'F': 'numero', 'J': 'numero'}),
        dict(filas=(20, 31), fila='Disponibilidad hídrica · {auto}', cols={'B': 'Caudal mensual al 75 % de persistencia (m3/s)'}, valid={'B': 'numero'}),
        dict(filas=(50, 50), fila='ETo · nombre de la estación climatológica', cols={'C': ''}, valid={'C': 'texto'}),
        dict(filas=(52, 52), fila='ETo · estación climatológica', cols={'B': 'Altitud (msnm)', 'F': 'Latitud sur en grados decimales (número positivo)', 'K': 'Longitud en grados decimales'}, valid=dict.fromkeys('BFK', 'numero')),
        dict(filas=(54, 54), fila='ETo · método de cálculo', cols={'D': ''}),
        dict(filas=(56, 56), fila='ETo · coeficiente empírico del tanque (solo método del tanque, si es el mismo todos los meses)', cols={'C': ''}, valid={'C': 'numero'}),
        dict(filas=(59, 70), fila='ETo · {auto}', cols=ETO, valid=dict.fromkeys('DEFGH', 'numero')),
        dict(filas=(75, 75), fila='Precipitación · nombre de la estación climatológica', cols={'C': ''}, valid={'C': 'texto'}),
        dict(filas=(77, 77), fila='Precipitación efectiva · método de cálculo', cols={'D': ''}),
        dict(filas=(80, 91), fila='Precipitación · {auto}', cols={'D': 'Precipitación mensual del estudio (mm)', 'J': 'Precipitación efectiva · parámetro del método'}, valid={'D': 'numero'}),
        dict(filas=(101, 111), filaCols={c: 'Cédula de cultivos sin proyecto · cultivo {k}' if c < 'G' else 'Cédula de cultivos con proyecto · cultivo {k}' for c in 'ADEGJK'}, cols={'A': 'Cultivo', 'D': 'Mes de siembra', 'E': 'Área (ha)', 'G': 'Cultivo', 'J': 'Mes de siembra', 'K': 'Área (ha)'}, valid={'E': 'numero', 'K': 'numero'}),
        dict(filas=(149, 149), fila='Eficiencia de conducción (%)', cols=EFICIENCIA),
        dict(filas=(151, 151), fila='Eficiencia de distribución (%)', cols=EFICIENCIA),
        dict(filas=(153, 153), fila='Eficiencia de aplicación (%)', cols=EFICIENCIA),
        dict(filas=(155, 155), fila='Horas de riego por día', cols=EFICIENCIA, valid={'C': 'numero', 'I': 'numero'}),
        dict(filas=(157, 157), fila='Frecuencia de riego (días)', cols=EFICIENCIA, valid={'C': 'numero', 'I': 'numero'}),
        dict(filas=(200, 214), fila='Kc del estudio · cultivo {k}', cols={'A': 'Nombre del cultivo (igual que en la cédula)', 'D': 'Kc inicial', 'E': 'Kc medio', 'F': 'Kc final', 'G': 'Días de la etapa inicial', 'H': 'Días de la etapa de desarrollo', 'I': 'Días de la etapa media', 'J': 'Días de la etapa de maduración'}, valid=dict.fromkeys('DEFGHIJ', 'numero')),
        dict(filas=(220, 230), fila='Kc mensual del estudio · sin proyecto · cultivo {k} de la cédula', cols=MES, valid=dict.fromkeys(MES, 'numero')),
        dict(filas=(235, 245), fila='Kc mensual del estudio · con proyecto · cultivo {k} de la cédula', cols=MES, valid=dict.fromkeys(MES, 'numero')),
    ],
    'Evaluacion_economicaAnexo': [
        vnp((18, 28), 'Costo de producción por hectárea (S/ por ha)', 'sin proyecto'),
        vnp((30, 40), 'Rendimiento por hectárea (kg por ha)', 'sin proyecto'),
        vnp((42, 52), 'Precio de venta en chacra (S/ por kg)', 'sin proyecto'),
        vnp((127, 137), 'Costo de producción por hectárea (S/ por ha)', 'con proyecto'),
        vnp((139, 149), 'Rendimiento por hectárea (kg por ha)', 'con proyecto'),
        dict(filas=(151, 161), fila='Precio de venta en chacra (S/ por kg) · con proyecto · cultivo {k} de la cédula con proyecto', cols={'N': 'Solo si el cultivo no estaba en la situación sin proyecto'}, valid={'N': 'numero'}),
    ],
    'Informacion': [
        fuente((32, 32), 'SIGRID (CENEPRED) · análisis de la información'), fuente((77, 77), 'IGP / Geoservidor MINAM · análisis de la información'),
        fuente((112, 112), 'SENAMHI, mapas hidrometeorológicos · análisis de la información'),
        *[x for i, r in enumerate((117, 143, 169, 195), 1) for x in (fuente((r, r), f'SENAMHI · nombre de la estación {i}'), fuente((r + 22, r + 22), f'SENAMHI · estación {i} · análisis de la información'))],
        fuente((251, 251), 'INGEMMET · análisis de la información'), fuente((286, 286), 'ANA · análisis de la información'),
        *[x for i, r in enumerate((296, 323, 350), 1) for x in (
            fuente((r, r), f'Otra fuente {i} · fuente de información (documento o entidad)'), fuente((r + 1, r + 1), f'Otra fuente {i} · peligro del que informa'),
            fuente((r + 3, r + 3), f'Otra fuente {i} · qué muestra el mapa o gráfico'), fuente((r + 23, r + 23), f'Otra fuente {i} · análisis de la información'))],
    ],
    'Area de Impacto': [x for i, r in enumerate(range(28, 169, 28), 1) for x in (
        fuente((r, r), 'Área de impacto del ' + PELIGRO.format(i) + ' · fuente de información'), fuente((r + 4, r + 4), 'Área de impacto del ' + PELIGRO.format(i) + ' · análisis del peligro'))],
    'Caracterizacion': [
        dict(filas=(15, 20), fila='Frecuencia del ' + PELIGRO.format('{k}'), cols={'D': 'Frecuencia promedio: cada cuántos años ocurre', 'F': 'Cantidad de veces que ocurriría en el horizonte de evaluación', 'K': 'Fuente de información'}, valid={'D': 'numero', 'F': 'numero'}),
        dict(filas=(33, 38), fila='Intensidad del ' + PELIGRO.format('{k}'), cols={'D': 'Tiempo que paralizaría el servicio', 'K': 'Fuente de información'}),
    ],
    'Vulnerabilidad': [
        dict(filas=(8, 43), matriz=(8, 6), fila='Sin proyecto · ' + PELIGRO.format('{blk}') + ' · activo expuesto {j} de 3.09', cols=FRAGIL),
        dict(filas=(51, 74), matriz=(51, 4), fila='Sin proyecto · resiliencia frente al ' + PELIGRO.format('{blk}'), cols=RESIL),
    ],
    'Vulnerabilidad_AT': [
        dict(filas=(10, 45), matriz=(10, 6), fila='Con proyecto · ' + PELIGRO.format('{blk}') + ' · activo expuesto {j} de 3.09', cols=FRAGIL),
        dict(filas=(53, 76), matriz=(53, 4), fila='Con proyecto · resiliencia frente al ' + PELIGRO.format('{blk}'), cols=RESIL),
    ],
    'MRR MACC (COSTOS)': [
        dict(filas=(7, 41), desplazos=(0, 54), paso=(6, 6), fila='Activo expuesto {blk} de 3.09 · medida {j}', cols=CON_MRR, valid={'N': 'texto', 'P': 'numero'}),
        dict(filas=(43, 47), desplazos=(0, 54), fila='Capacidades del personal de la UP ante el corte del servicio · medida {k}', cols=CON_MRR, valid={'N': 'texto', 'P': 'numero'}),
        dict(filas=(49, 53), desplazos=(0, 54), fila='Capacidades de los beneficiarios ante el corte del servicio · medida {k}', cols=CON_MRR, valid={'N': 'texto', 'P': 'numero'}),
    ],
    'Resumen': [
        *[dict(filas=(247 + 2 * i, 248 + 2 * i), fila=f'Activo expuesto {i + 1} de 3.09 · {{auto}}', cols={'I': 'Medida (MRR/MACC) que la mejora'}) for i in range(6)],
        dict(filas=(259, 264), fila='Resiliencia de la UP · capacidades', cols={'I': 'Medida (MRR/MACC) que la mejora {k}'}),
        dict(filas=(265, 268), fila='Resiliencia de la UP · organización', cols={'I': 'Medida (MRR/MACC) que la mejora {k}'}),
    ],
}
# Prosa que conserva su encabezado de fábrica.
CONCLUSIONES = {
    'B12': ('14.01', 'Atributo 1: cierre de brechas (escribe debajo del encabezado que trae la celda)'),
    'B13': ('14.01', 'Atributo 2: contribución al bienestar (escribe debajo del encabezado que trae la celda)'),
    'B14': ('14.01', 'Atributo 3: sostenibilidad (escribe debajo del encabezado que trae la celda)'),
    'B15': ('14.01', 'Juicio técnico sobre la información empleada (escribe debajo del encabezado que trae la celda)'),
    'B19': ('14.02', 'Recomendación 1: para el siguiente nivel de estudio'),
    'B20': ('14.02', 'Recomendación 2: aprobación y continuidad del proyecto'),
    'B21': ('14.02', 'Variables críticas del costo de inversión (escribe debajo del encabezado que trae la celda)'),
    'B22': ('14.02', 'Condiciones que podrían afectar la sostenibilidad (escribe debajo del encabezado que trae la celda)'),
    'B23': ('14.02', 'Otros aspectos (escribe debajo del encabezado que trae la celda)'),
}
ES_NUMERO = re.compile(r'\(S/\.?\)|· Cantidad|Área \(m2\)|Altitud|Temperatura|Humedad|Precipitación(?! · nombre)|Contribución al cierre')
NOTA = re.compile(r'^\s*(?:\(?\*+\)?|nota\b)', re.I)

ALT = re.compile(r'^\s*(?:ALTERNATIVA|ALT\.?)\s*(?:DE\s+SOLUCI[OÓ]N\s*)?(?:N[°º.]?\s*)?0?([1-4])\b', re.I)
PERIODO_FINAL = re.compile(r'^(?:periodo|año|mes|semestre|trimestre)\s+\d{1,2}$', re.I)
CON_ALT = re.compile(r'\balternativa\s*(?:n[°º.]?\s*)?\d|\balt\.?\s*\d', re.I)
CELDA = re.compile(r'<c\b([^>]*?)(?:/>|>(.*?)</c>)', re.S)
FILA = re.compile(r'<row\b([^>]*?)(?:/>|>(.*?)</row>)', re.S)


def col_num(letras):
    n = 0
    for ch in letras:
        n = n * 26 + ord(ch) - 64
    return n


def col_letra(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def partir(ref):
    m = re.match(r'\$?([A-Z]+)\$?(\d+)$', ref)
    return col_num(m.group(1)), int(m.group(2))


def desescapar(s):
    s = re.sub(r'_x([0-9A-Fa-f]{4})_', lambda m: chr(int(m.group(1), 16)), s)
    return s.replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'").replace('&amp;', '&')


def limpio(s, largo=220):
    s = re.sub(r'\s+', ' ', str(s)).strip(' : ')
    return s if len(s) <= largo else s[: largo - 1].rstrip() + '…'


class Libro:
    def __init__(self, ruta):
        self.z = zipfile.ZipFile(ruta)
        self.nombres = set(self.z.namelist())
        wb = self.leer('xl/workbook.xml')
        rels = self.leer('xl/_rels/workbook.xml.rels')
        destino = {re.search(r'\bId="([^"]+)"', m.group(0)).group(1): re.search(r'\bTarget="([^"]+)"', m.group(0)).group(1) for m in re.finditer(r'<Relationship\b[^>]*>', rels)}
        self.rutas = {}
        for m in re.finditer(r'<sheet\b([^>]*)/>', wb):
            t = destino[re.search(r'\br:id="([^"]+)"', m.group(1)).group(1)].lstrip('/')
            self.rutas[desescapar(re.search(r'\bname="([^"]*)"', m.group(1)).group(1))] = t if t.startswith('xl/') else 'xl/' + t
        self.definidos, self.locales = {}, {}
        orden = list(self.rutas)
        for m in re.finditer(r'<definedName\b([^>]*)>(.*?)</definedName>', wb, re.S):
            nombre = re.search(r'\bname="([^"]*)"', m.group(1)).group(1).upper()
            local = re.search(r'\blocalSheetId="(\d+)"', m.group(1))
            if local:
                self.locales[(orden[int(local.group(1))], nombre)] = desescapar(m.group(2))
            else:
                self.definidos[nombre] = desescapar(m.group(2))
        self.textos = []
        for si in re.finditer(r'<si>(.*?)</si>|<si/>', self.leer('xl/sharedStrings.xml'), re.S):
            cuerpo = re.sub(r'<rPh\b.*?</rPh>', '', si.group(1) or '', flags=re.S)
            self.textos.append(desescapar(''.join(re.findall(r'<t\b[^>]*>(.*?)</t>', cuerpo, re.S))))
        st = self.leer('xl/styles.xml')
        fmts = {int(m.group(1)): desescapar(m.group(2)) for m in re.finditer(r'<numFmt\b[^>]*numFmtId="(\d+)"[^>]*formatCode="([^"]*)"', st)}
        xfs = re.search(r'<cellXfs\b[^>]*>(.*?)</cellXfs>', st, re.S).group(1)
        self.libre, self.formato = [], []
        for x in re.finditer(r'<xf\b([^>]*?)(?:/>|>(.*?)</xf>)', xfs, re.S):
            self.libre.append(bool(re.search(r'<protection\b[^>]*\blocked="(?:0|false)"', x.group(2) or '')))
            n = int((re.search(r'\bnumFmtId="(\d+)"', x.group(1)) or [0, 0])[1])
            self.formato.append(self.clase_formato(n, fmts.get(n, '')))
        self._hojas = {}
        self.memo = {}

    def leer(self, n):
        return self.z.read(n).decode('utf-8', 'replace')

    @staticmethod
    def clase_formato(n, codigo):
        c = re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', '', codigo).lower()
        if n in (9, 10) or '%' in c:
            return 'porcentaje'
        if 14 <= n <= 22 or 45 <= n <= 47 or re.search(r'yy|dd|mmm', c):
            return 'fecha'
        if n in (1, 2, 3, 4, 37, 38, 39, 40, 41, 42, 43, 44) or re.search(r'[#0]', c):
            return 'numero'
        return ''

    def hoja(self, nombre):
        if nombre not in self._hojas:
            self._hojas[nombre] = Hoja(self, nombre)
        return self._hojas[nombre]


class Hoja:
    def __init__(self, libro, nombre):
        self.libro, self.nombre, self.ruta = libro, nombre, libro.rutas[nombre]
        xml = self.xml = libro.leer(self.ruta)
        self.protegida = bool(re.search(r'<sheetProtection\b[^>]*\bsheet="(?:1|true)"', xml))
        self.celdas = {}  # (fila, col) → dict(s, v, f, t)
        self.ocultas = set()
        self.max_fila = 0
        for mf in FILA.finditer(xml):
            n = int(re.search(r'\br="(\d+)"', mf.group(1)).group(1))
            self.max_fila = max(self.max_fila, n)
            if re.search(r'\bhidden="(?:1|true)"', mf.group(1)):
                self.ocultas.add(n)
            for mc in CELDA.finditer(mf.group(2) or ''):
                a, d = mc.group(1), mc.group(2) or ''
                ref = re.search(r'\br="([A-Z]+)\d+"', a).group(1)
                t = (re.search(r'\bt="(\w+)"', a) or [0, 'n'])[1]
                s = int((re.search(r'\bs="(\d+)"', a) or [0, 0])[1])
                v = None
                mv = re.search(r'<v>(.*?)</v>', d, re.S)
                if t == 'inlineStr':
                    v = desescapar(''.join(re.findall(r'<t\b[^>]*>(.*?)</t>', d, re.S)))
                elif mv:
                    crudo = mv.group(1)
                    if t == 's':
                        v = libro.textos[int(crudo)]
                    elif t in ('str', 'e'):
                        v = desescapar(crudo)
                    elif t == 'b':
                        v = 'VERDADERO' if crudo == '1' else 'FALSO'
                    else:
                        try:
                            v = float(crudo)
                        except ValueError:
                            v = crudo
                if v == '':
                    v = None
                mfo = re.search(r'<f\b[^>]*>(.*?)</f>', d, re.S)
                self.celdas[(n, col_num(ref))] = dict(s=s, v=v, f='<f' in d, t=t, ft=desescapar(mfo.group(1)) if mfo else '')
        self.cols_ocultas = set()
        for m in re.finditer(r'<col\b([^>]*)/>', xml):
            if re.search(r'\bhidden="(?:1|true)"', m.group(1)):
                a, b = int(re.search(r'\bmin="(\d+)"', m.group(1)).group(1)), int(re.search(r'\bmax="(\d+)"', m.group(1)).group(1))
                if b - a < 200:
                    self.cols_ocultas.update(range(a, b + 1))
        self.ancla = {}  # (fila, col) → (fila, col) de la celda de arriba a la izquierda de su combinación
        self.caja = {}  # ancla → (f1, c1, f2, c2)
        for m in re.finditer(r'<mergeCell\b[^>]*\bref="([A-Z]+\d+):([A-Z]+\d+)"', xml):
            (c1, f1), (c2, f2) = partir(m.group(1)), partir(m.group(2))
            if (f2 - f1 + 1) * (c2 - c1 + 1) > 20000:
                continue
            self.caja[(f1, c1)] = (f1, c1, f2, c2)
            for f in range(f1, f2 + 1):
                for c in range(c1, c2 + 1):
                    self.ancla[(f, c)] = (f1, c1)
        self.validaciones = self._validaciones()

    def _validaciones(self):
        out = {}

        def poner(sqref, regla):
            for rg in sqref.split():
                a, b = (rg.split(':') + [rg])[:2]
                (c1, f1), (c2, f2) = partir(a), partir(b)
                if (f2 - f1 + 1) * (c2 - c1 + 1) > 60000:
                    continue
                for f in range(f1, f2 + 1):
                    for c in range(c1, c2 + 1):
                        out.setdefault((f, c), regla)

        for m in re.finditer(r'<dataValidation\b([^>]*?)(?:/>|>(.*?)</dataValidation>)', self.xml, re.S):
            a, d = m.group(1), m.group(2) or ''
            sq = re.search(r'\bsqref="([^"]*)"', a)
            f1 = re.search(r'<formula1>(.*?)</formula1>', d, re.S)
            f2 = re.search(r'<formula2>(.*?)</formula2>', d, re.S)
            if sq:
                poner(sq.group(1), dict(tipo=(re.search(r'\btype="(\w+)"', a) or [0, ''])[1], f1=desescapar(f1.group(1)) if f1 else '', f2=desescapar(f2.group(1)) if f2 else '', op=(re.search(r'\boperator="(\w+)"', a) or [0, 'between'])[1]))
        for m in re.finditer(r'<x14:dataValidation\b([^>]*?)>(.*?)</x14:dataValidation>', self.xml, re.S):
            a, d = m.group(1), m.group(2)
            sq = re.search(r'<xm:sqref>(.*?)</xm:sqref>', d, re.S)
            f1 = re.search(r'<x14:formula1>\s*<xm:f>(.*?)</xm:f>', d, re.S)
            f2 = re.search(r'<x14:formula2>\s*<xm:f>(.*?)</xm:f>', d, re.S)
            if sq:
                poner(sq.group(1), dict(tipo=(re.search(r'\btype="(\w+)"', a) or [0, ''])[1], f1=desescapar(f1.group(1)) if f1 else '', f2=desescapar(f2.group(1)) if f2 else '', op=(re.search(r'\boperator="(\w+)"', a) or [0, 'between'])[1]))
        return out

    # ---- lectura
    def anc(self, f, c):
        return self.ancla.get((f, c), (f, c))

    def celda(self, f, c):
        return self.celdas.get(self.anc(f, c))

    def texto(self, f, c):
        """Texto de la celda (o de su combinación); '' si no tiene o es un número."""
        x = self.celda(f, c)
        if not x or x['v'] is None or x['t'] == 'e':
            return ''
        v = x['v']
        if isinstance(v, float):
            return ''
        v = str(v).strip()
        return '' if v in ('0', '-', 'FALSO', 'VERDADERO') or not re.search(r'[A-Za-zÁÉÍÓÚÑáéíóúñ]', v) else v

    def visible(self, f, c):
        return f not in self.ocultas and c not in self.cols_ocultas

    def rango(self, f, c):
        f1, c1, f2, c2 = self.caja.get((f, c), (f, c, f, c))
        return f1, c1, f2, c2


def valores_de_rango(libro, hoja, f):
    """Valores de un rango («'Hoja'!$A$1:$A$9») o de un nombre definido; None si no es ninguno de los dos."""
    f = f.strip().lstrip('=')
    clave = (hoja.nombre, f)
    if clave not in libro.memo:
        libro.memo[clave] = _valores_de_rango(libro, hoja, f)
    return libro.memo[clave]


def _valores_de_rango(libro, hoja, f):
    visto = set()
    while f.upper() in libro.definidos or (hoja.nombre, f.upper()) in libro.locales:
        if f.upper() in visto:
            return None
        visto.add(f.upper())
        f = libro.locales.get((hoja.nombre, f.upper()), libro.definidos.get(f.upper())).strip().lstrip('=')
    m = re.match(r"^(?:'?([^'!]+)'?!)?\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$", f)
    if not m:
        return None
    nombre = m.group(1) or hoja.nombre
    if nombre not in libro.rutas:
        return None
    h = libro.hoja(nombre)
    c1, f1 = col_num(m.group(2)), int(m.group(3))
    c2, f2 = (col_num(m.group(4)), int(m.group(5))) if m.group(4) else (c1, f1)
    vals = []
    for fi in range(f1, f2 + 1):
        for ci in range(c1, c2 + 1):
            x = h.celdas.get((fi, ci))
            if x and x['v'] is not None and x['t'] != 'e':
                v = x['v']
                # el literal exacto, con sus espacios: las fórmulas del formato buscan el texto tal cual
                v = str(int(v)) if isinstance(v, float) and v == int(v) else str(v)
                if v.strip() and v not in vals and v != '0':
                    vals.append(v)
    return vals


def lista_de(libro, hoja, regla):
    """(valores, depende): valores de una validación de lista. Con INDIRECTO (lista que depende de otra celda)
    devuelve la unión de todas las listas posibles y depende=True. (None, …) si no se puede leer."""
    f = regla['f1'].strip()
    if f.startswith('"') and f.endswith('"'):
        return [x.strip() for x in f[1:-1].split(',') if x.strip()], False
    directo = valores_de_rango(libro, hoja, f)
    if directo is not None:
        return (directo or None), False
    nombres = None
    m = re.match(r'^INDIRECT\(IF\(.*?,"([^"]+)","([^"]+)"\)\)$', f, re.S)
    if m:
        nombres = [m.group(1), m.group(2)]
    m = re.match(r"^INDIRECT\(VLOOKUP\([^,]+,('?[^,]+?'?!\$?[A-Z]+\$?\d+:\$?[A-Z]+\$?\d+),(\d+),FALSE\)(?:,TRUE)?\)$", f, re.S)
    if m:
        mm = re.match(r"^(.*!)\$?([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)$", m.group(1))
        col = col_letra(col_num(mm.group(2)) + int(m.group(2)) - 1)
        nombres = valores_de_rango(libro, hoja, f'{mm.group(1)}${col}${mm.group(3)}:${col}${mm.group(5)}') or []
    if nombres is None:
        return None, True
    clave = (hoja.nombre, 'union', tuple(nombres))
    if clave not in libro.memo:
        vals = {}
        for n in nombres:
            for v in valores_de_rango(libro, hoja, n) or []:
                vals.setdefault(v, 1)
        libro.memo[clave] = list(vals)
    return (libro.memo[clave] or None), True


CATALOGOS = {}
# botones cuyo rótulo está al lado, no en la celda donde se dibujan
OPCIONES = {('UNIDAD PRODUCTORA', 'XFA', 66): 'Sí: hay plan operativo de mantenimiento aprobado', ('UNIDAD PRODUCTORA', 'XFC', 66): 'No: no hay plan operativo de mantenimiento'}


def validacion_de(libro, hoja, f, c):
    x = hoja.celdas.get((f, c))
    regla = hoja.validaciones.get((f, c))
    if regla:
        if regla['tipo'] == 'list':
            vals, depende = lista_de(libro, hoja, regla)
            if vals and len(vals) <= MAX_LISTA:
                v = {'tipo': 'lista', 'valores': vals}
                if depende:
                    v['ayuda'] = 'las opciones que ofrece la celda dependen de lo elegido antes en la misma fila o numeral'
                return v
            if vals is None:
                return {'tipo': 'texto', 'detalle': 'Texto: una de las opciones de la lista desplegable de la celda, que el formato arma con lo llenado antes'}
            nombre = f'lista-{len(vals)}'  # la lista completa va una sola vez en anexos.json: el llenado ajusta a ella la tilde y las mayúsculas
            assert CATALOGOS.setdefault(nombre, vals) == vals, nombre
            return {'tipo': 'texto', 'detalle': f'Texto: una de las {len(vals)} opciones de la lista desplegable de la celda, escrita igual que en la lista', 'catalogo': nombre}
        if regla['tipo'] in ('whole', 'decimal'):
            entero = regla['tipo'] == 'whole'
            pct = bool(x) and libro.formato[x['s']] == 'porcentaje'
            if pct:
                return {'tipo': 'numero', 'detalle': 'Número en porcentaje (escribe el porcentaje como figura en el documento, ej. 0.85%)', 'porcentaje': True}
            return {'tipo': 'numero', 'detalle': 'Número entero' if entero else 'Número'}
        if regla['tipo'] == 'date':
            return {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}
        if regla['tipo'] == 'textLength':
            m = re.match(r'^\d+$', regla['f2'] or regla['f1'] or '')
            tope = int(m.group(0)) if m else None
            if tope and regla['op'] == 'lessThan':
                tope -= 1
            return {'tipo': 'texto', 'detalle': f'Texto de hasta {tope} caracteres'} if tope else None
    if x:
        clase = libro.formato[x['s']]
        if clase == 'porcentaje':
            return {'tipo': 'numero', 'detalle': 'Número en porcentaje (escribe el porcentaje como figura en el documento, ej. 0.85%)', 'porcentaje': True}
        if clase == 'fecha':
            return {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}
    return None


# ---------------------------------------------------------------- controles (casillas y botones de opción)
def controles_de(libro, hoja):
    """celda enlazada (fila, col) → dict(texto, fila, col) de la casilla o botón (fila y columna donde está dibujado)."""
    out = {}
    rels_ruta = re.sub(r'worksheets/([^/]+)$', r'worksheets/_rels/\1.rels', hoja.ruta)
    if rels_ruta not in libro.nombres:
        return out
    rels = libro.leer(rels_ruta)
    # Controles de formulario: el texto y la celda enlazada están en el VML.
    for m in re.finditer(r'\bTarget="([^"]*vmlDrawing[^"]*)"', rels):
        ruta = os.path.normpath(os.path.join(os.path.dirname(hoja.ruta), m.group(1))).replace('\\', '/')
        if ruta not in libro.nombres:
            continue
        for sh in re.finditer(r'<v:shape\b.*?</v:shape>', libro.leer(ruta), re.S):
            s = sh.group(0)
            link = re.search(r'<x:FmlaLink>(.*?)</x:FmlaLink>', s, re.S)
            anc = re.search(r'<x:Anchor>(.*?)</x:Anchor>', s, re.S)
            if not link or not anc:
                continue
            ref = link.group(1).replace('$', '').split('!')[-1]
            if not re.match(r'^[A-Z]+\d+$', ref):
                continue
            caja = re.search(r'<v:textbox\b.*?</v:textbox>', s, re.S)
            texto = limpio(desescapar(re.sub(r'<[^>]+>', ' ', caja.group(0)))) if caja else ''
            a = [int(x) for x in re.findall(r'-?\d+', anc.group(1))]
            c, f = partir(ref)
            tipo = (re.search(r'ObjectType="(\w+)"', s) or [0, ''])[1]
            out[(f, c)] = dict(texto=texto, fila=a[2] + 1, col=a[0] + 1, tipo=tipo)
    # Los ActiveX también salen en el VML (sin tipo): se sabe que son botones de opción por su nombre.
    for m in re.finditer(r'<control\b([^>]*)>\s*<controlPr\b([^>]*)>', hoja.xml, re.S):
        link = re.search(r'\blinkedCell="([^"]+)"', m.group(2))
        nombre = re.search(r'\bname="([^"]*)"', m.group(1))
        if link and nombre and re.match(r'^[A-Z]+\d+$', link.group(1).replace('$', '').split('!')[-1]):
            c, f = partir(link.group(1).replace('$', '').split('!')[-1])
            if (f, c) in out and nombre.group(1).lower().startswith('optionbutton'):
                out[(f, c)]['tipo'] = 'Radio'
    # ActiveX: la celda enlazada está en la hoja; el rótulo, en el binario del control.
    for m in re.finditer(r'<control\b([^>]*)>\s*<controlPr\b([^>]*)>(.*?)</controlPr>', hoja.xml, re.S):
        link = re.search(r'\blinkedCell="([^"]+)"', m.group(2))
        if not link:
            continue
        ref = link.group(1).replace('$', '').split('!')[-1]
        if not re.match(r'^[A-Z]+\d+$', ref):
            continue
        c, f = partir(ref)
        if (f, c) in out:
            continue
        de = re.search(r'<from>.*?<xdr:col>(\d+)</xdr:col>.*?<xdr:row>(\d+)</xdr:row>', m.group(3), re.S)
        rid = re.search(r'\br:id="([^"]+)"', m.group(1))
        texto = ''
        if rid:
            t = re.search(r'<Relationship\b[^>]*\bId="%s"[^>]*\bTarget="([^"]+)"' % re.escape(rid.group(1)), rels) or re.search(r'<Relationship\b[^>]*\bTarget="([^"]+)"[^>]*\bId="%s"' % re.escape(rid.group(1)), rels)
            if t:
                ruta = os.path.normpath(os.path.join(os.path.dirname(hoja.ruta), t.group(1))).replace('\\', '/')
                texto = rotulo_activex(libro, ruta)
        out[(f, c)] = dict(texto=texto, fila=int(de.group(2)) + 1 if de else f, col=int(de.group(1)) + 1 if de else 2, tipo='Radio')
    return out


def rotulo_activex(libro, ruta_xml):
    """Rótulo (Caption) de un control ActiveX: la cadena legible más larga de su binario que no sea el tipo de letra."""
    rels = re.sub(r'activeX/([^/]+)$', r'activeX/_rels/\1.rels', ruta_xml)
    if rels not in libro.nombres:
        return ''
    t = re.search(r'\bTarget="([^"]+\.bin)"', libro.leer(rels))
    if not t:
        return ''
    ruta = os.path.normpath(os.path.join(os.path.dirname(ruta_xml), t.group(1))).replace('\\', '/')
    if ruta not in libro.nombres:
        return ''
    datos = libro.z.read(ruta)
    cands = [m.group(0).decode('latin-1') for m in re.finditer(rb'[\x20-\x7e\xa0-\xff]{2,}', datos)]
    cands += [m.group(0).decode('utf-16-le', 'ignore') for m in re.finditer(rb'(?:[\x20-\x7e\xa0-\xff]\x00){2,}', datos)]
    fuera = re.compile(r'^(Calibri|Arial|Tahoma|Verdana|Times New Roman|Segoe UI|Cambria|Century Gothic|Microsoft Sans Serif|OptionButton\d*|CheckBox\d*|Forms\.|Embedded Object|OCXNAME|contents|CompObj|Microsoft Forms.*|Root Entry|\d+)', re.I)
    cands = [limpio(x) for x in cands if not fuera.match(x.strip()) and re.search(r'[A-Za-zÁÉÍÓÚáéíóúñ]', x)]
    return cands[0] if cands else ''


# ---------------------------------------------------------------- campos
class Extractor:
    def __init__(self, libro, info):
        self.libro, self.info = libro, info
        self.h = libro.hoja(info['hoja'])
        self.encabezados = self._encabezados()
        self.alt_filas = self._alternativas()
        self.campos = {}  # (fila, col) → campo
        self.fila_campos = {}

    def _encabezados(self):
        """[(fila, numeral)] de la hoja, por el texto «N.NN …» de sus celdas."""
        n = self.info['n']
        if self.info['hoja'] == PRINCIPAL or n is None:
            return []
        out = []
        for (f, c), x in sorted(self.h.celdas.items()):
            if c > 6 or not isinstance(x['v'], str) or f in self.h.ocultas:
                continue
            ref = f'{col_letra(c)}{f}'
            corr = ENCABEZADO_CORREGIDO.get((self.info['hoja'], ref))
            m = re.match(r'^\s*0?(\d{1,2})\.(\d{2})\.?\s+\S', x['v'])
            if corr:
                out.append((f, corr))
            elif m and int(m.group(1)) == n and len(x['v']) < 200:
                out.append((f, f'{n}.{m.group(2)}'))
        # un numeral repetido (subtítulos) se queda con la primera fila
        vistos, limpio_ = set(), []
        for f, k in out:
            if k not in vistos:
                vistos.add(k)
                limpio_.append((f, k))
        return limpio_

    def seccion(self, f):
        if self.info['hoja'] == PRINCIPAL:
            return next((k for k, a, b in FILAS_PRINCIPAL if a <= f <= b), '1.04')
        if self.info['n'] is None:
            return next((k for k, a, b, _ in BLOQUES.get(self.info['hoja'], ()) if a <= f <= b), self.info['codigo'])
        actual = self.encabezados[0][1] if self.encabezados else str(self.info['n'])
        for fila, k in self.encabezados:
            if fila <= f:
                actual = k
        return actual

    def fila_encabezado(self, f):
        """Fila del encabezado del numeral que contiene a f (0 si no hay)."""
        fila = 0
        for fe, _ in self.encabezados:
            if fe <= f:
                fila = fe
        return fila

    def _alternativas(self):
        """fila → [(col, n)]: alternativa vigente por fila, leída de los rótulos «ALTERNATIVA N» de la hoja."""
        h = self.h
        por_fila = {}
        for (f, c), x in h.celdas.items():
            if isinstance(x['v'], str) and c < 40 and f not in h.ocultas:
                m = ALT.match(x['v'])
                if m and len(x['v']) < 90:
                    por_fila.setdefault(f, []).append((c, int(m.group(1))))
        cortes = {f for f, _ in self.encabezados}
        out, actual = {}, []
        for f in range(1, h.max_fila + 1):
            if f in cortes:
                actual = []
            if f in por_fila:
                actual = sorted(por_fila[f])
            out[f] = actual
        return out

    def alternativa(self, f, c):
        for a, b, n in ALT_FILAS.get(self.info['hoja'], ()):
            if a <= f <= b:
                return n
        ctx = self.alt_filas.get(f) or []
        if not ctx:
            return None
        if len({n for _, n in ctx}) == 1:
            return ctx[0][1]
        n = ctx[0][1]
        for col, k in ctx:
            if col <= c:
                n = k
        return n

    # ---- rótulos
    def es_campo(self, f, c):
        return self.h.anc(f, c) in self.campos

    def rotulo_fila(self, f, c):
        h, partes, visto = self.h, [], set()
        for ci in range(c - 1, 0, -1):
            a = h.anc(f, ci)
            if a in visto or a in self.campos or ci in h.cols_ocultas:
                continue
            visto.add(a)
            t = h.texto(*a)
            if not t:
                continue
            partes.insert(0, limpio(t))
            if len(partes) >= 2 or len(t) >= 12:
                break
        return ' · '.join(partes)

    def rotulo_columna(self, f, c, fila_campos=None):
        """Encabezado sobre la celda: el texto más cercano hacia arriba que no sea el rótulo de otra fila de campos.
        Si antes hay una serie de números de encabezado (años, periodos), se añade."""
        h = self.h
        fila_campos = fila_campos if fila_campos is not None else self.fila_campos
        tope = self.fila_encabezado(f)
        _, c1, _, c2 = h.rango(f, c)
        visto, num = set(), None
        for fi in range(f - 1, max(tope, f - 80), -1):
            if fi in h.ocultas:
                continue
            a = h.anc(fi, c)
            if a in visto or a in self.campos:
                continue
            visto.add(a)
            af, ac = a
            x = h.celdas.get(a)
            t = h.texto(*a)
            if not t:
                if num is None and x and not x['f'] and isinstance(x['v'], float) and x['v'] == int(x['v']) and 0 <= x['v'] <= 60:
                    vecinos = [h.celdas.get((af, ac + d)) for d in (-1, 1)]
                    if any(y and not y['f'] and isinstance(y['v'], float) and abs(y['v'] - x['v']) == 1 for y in vecinos):
                        num = int(x['v'])
                continue
            if NOTA.match(t):
                continue
            _, bc1, _, bc2 = h.rango(*a)
            if any(k[1] > bc2 for k in fila_campos.get(af, ())):
                continue  # es el rótulo de una fila de campos, no un encabezado
            texto = limpio(t)
            for fj in range(af - 1, max(tope, af - 4), -1):  # segundo nivel: un rótulo más ancho justo encima
                b = h.anc(fj, c)
                if b in self.campos or b == a:
                    continue
                tb = h.texto(*b)
                if tb:
                    _, dc1, _, dc2 = h.rango(*b)
                    if dc2 - dc1 > bc2 - bc1 and len(tb) < 90 and not NOTA.match(tb) and not re.match(r'^\s*0?\d{1,2}\.\d{2}', tb) and not ALT.match(tb):
                        texto = f'{limpio(tb)} · {texto}'
                    break
            return f'{texto} · {num}' if num is not None else texto
        return ''

    def ajustar(self, f, c, fila_t, columna):
        """Aplica los AJUSTES de la hoja a los rótulos leídos."""
        letra = col_letra(c)
        for aj in AJUSTES.get(self.info['hoja'], ()):
            a, b = aj['filas']
            for d in aj.get('desplazos', (0,)):
                if not a + d <= f <= b + d:
                    continue
                k = f - (a + d) + 1
                partes = fila_t.split(' · ') if fila_t else ['']
                blk = j = ''
                if aj.get('matriz'):
                    base, paso = aj['matriz']
                    blk, j = (f - base - d) // paso + 1, (f - base - d) % paso + 1
                if aj.get('paso'):
                    base, paso = aj['paso']
                    blk, j = (f - base - d) // paso + 1, (f - base - d) % paso
                    if j == 0:
                        continue
                if letra in aj.get('filaCols', {}):
                    fila_t = aj['filaCols'][letra].format(k=k, blk=blk, j=j)
                if aj.get('fila') is not None:
                    fila_t = aj['fila'].format(k=k, auto=fila_t, a=partes[0], b=partes[-1], blk=blk, j=j).strip(' ·')
                if letra in aj.get('cols', {}):
                    columna = aj['cols'][letra].format(k=k, blk=blk, j=j)
                if aj.get('serie'):
                    ci, cf, texto = aj['serie']
                    if col_num(ci) <= c <= col_num(cf):
                        columna = texto.format(k=c - col_num(ci) + 1, k0=c - col_num(ci), k5=col_num(cf) - c + 1)
                return fila_t, columna
        return fila_t, columna

    def ejemplo(self, f, c):
        """Lo que trae la celda en la ficha en blanco (FALSO en las casillas, el encabezado de fábrica de una
        conclusión): la propuesta trata a la celda que lo conserva como vacía."""
        x = self.h.celdas.get((f, c))
        if not x or x['f'] or x['v'] in (None, ''):
            return ''
        return x['v']

    def validacion_forzada(self, f, c):
        """'texto' o 'numero' si un AJUSTE fija la regla de la celda (clave «valid»)."""
        letra = col_letra(c)
        for aj in AJUSTES.get(self.info['hoja'], ()):
            a, b = aj['filas']
            if letra in aj.get('valid', {}) and any(a + d <= f <= b + d for d in aj.get('desplazos', (0,))):
                return aj['valid'][letra]
        return None

    # ---- extracción
    def candidatos(self):
        h, hoja = self.h, self.info['hoja']
        fuera = EXCLUIR.get(hoja, set())
        cols_fuera = COLUMNAS_FUERA.get(hoja, set())
        out = []
        if hoja == 'CONCLUSIONES':
            return [(partir(r)[1], partir(r)[0]) for r in CONCLUSIONES]
        if not h.protegida:
            return []
        for (f, c), x in sorted(h.celdas.items()):
            if c >= XFA or x['f'] or not self.libro.libre[x['s']] or not h.visible(f, c):
                continue
            if h.anc(f, c) != (f, c) or x['v'] is not None:
                continue
            ref = f'{col_letra(c)}{f}'
            if ref in fuera or col_letra(c) in cols_fuera:
                continue
            out.append((f, c))
        return out

    def extraer(self):
        h, hoja, cod = self.h, self.info['hoja'], self.info['codigo']
        cands = self.candidatos()
        for k in cands:
            self.campos[k] = None
        fila_campos = self.fila_campos = {}
        for f, c in cands:
            fila_campos.setdefault(f, []).append((f, c))
        campos = []
        for f, c in cands:
            f1, c1, f2, c2 = h.rango(f, c)
            ref = f'{col_letra(c)}{f}'
            sec = self.seccion(f)
            if hoja == 'CONCLUSIONES':
                sec, etiqueta = CONCLUSIONES[ref]
                fila_t, columna = etiqueta, ''
            else:
                fila_t = self.rotulo_fila(f, c)
                columna = self.rotulo_columna(f, c, fila_campos)
                fila_t, columna = self.ajustar(f, c, fila_t, columna)
                alt = self.alternativa(f, c)
                if alt and not CON_ALT.search(f'{fila_t} {columna}'):
                    # el periodo o año va al final: el motor lo lee de la última parte («… · Periodo 3»)
                    partes = columna.split(' · ') if columna else []
                    if len(partes) > 1 and PERIODO_FINAL.match(partes[-1]):
                        columna = ' · '.join(partes[:-1] + [f'alternativa {alt}', partes[-1]])
                    else:
                        columna = f'{columna} · alternativa {alt}' if columna else f'alternativa {alt}'
                etiqueta = fila_t or columna or TITULOS.get(sec, sec)
            campo = {
                'celda': ref,
                'rango': ref if (f1, c1) == (f2, c2) else f'{ref}:{col_letra(c2)}{f2}',
                'fila': f,
                'col': c,
                'filaFin': f2,
                'colFin': c2,
                'seccion': sec,
                'etiqueta': limpio(etiqueta, 160),
                'columna': columna,
                'fila_texto': fila_t,
                'ejemplo': self.ejemplo(f, c),
                'validacion': validacion_de(self.libro, h, f, c),
                'id': f'{cod}!{ref}' if cod else ref,
            }
            forzada = self.validacion_forzada(f, c)
            if forzada:
                campo['validacion'] = None if forzada == 'texto' else {'tipo': 'numero', 'detalle': 'Número'}
            # Montos y cantidades que el formato deja sin regla de validación: son números.
            if campo['validacion'] is None and ES_NUMERO.search(f"{campo['etiqueta']} {campo['columna']}"):
                campo['validacion'] = {'tipo': 'numero', 'detalle': 'Número'}
            # celda de prosa con encabezado de fábrica: la propuesta escribe el texto debajo de él (propuesta.mjs)
            if 'debajo del encabezado' in campo['etiqueta'] and campo['ejemplo']:
                campo['encabezado'] = True
            if cod:
                campo['hoja'] = hoja
            self.campos[(f, c)] = campo
            campos.append(campo)
        campos += self.casillas()
        campos.sort(key=lambda x: (x['fila'], x['col']))
        return campos

    def casillas(self):
        h, hoja, cod = self.h, self.info['hoja'], self.info['codigo']
        out = []
        if not h.protegida:
            return out
        for (f, c), k in sorted(controles_de(self.libro, h).items()):
            x = h.celdas.get((f, c))
            if c < XFA or (x and x['f']) or k['fila'] in h.ocultas or f in h.ocultas:
                continue
            ff, cc = k['fila'], k['col']
            fila_t = self.rotulo_fila(ff, cc) or self.rotulo_fila(ff, cc + 1)
            fila_t, _ = self.ajustar(ff, cc, fila_t, '')
            alt = self.alternativa(ff, cc)
            marca = 'botón de opción' if k['tipo'] == 'Radio' else 'casilla'
            # sin texto propio, la opción es el rótulo de la celda donde está dibujada o el encabezado de su columna
            opcion = k['texto'] or limpio(h.texto(ff, cc)) or self.rotulo_columna(ff, cc)
            if (hoja, col_letra(c), f) in OPCIONES:
                opcion = OPCIONES[(hoja, col_letra(c), f)]
            if opcion.lower() == 'marcar':
                opcion = ''
            etiqueta = ' — '.join(x for x in [fila_t, f'{marca} «{opcion}»' if opcion else marca] if x)
            columna = f'{marca[0].upper()}{marca[1:]}{f" «{opcion}»" if opcion else ""} (VERDADERO = marcada)'
            if alt and not CON_ALT.search(f'{fila_t} {columna}'):
                columna += f' · alternativa {alt}'
            ref = f'{col_letra(c)}{f}'
            campo = {
                'celda': ref, 'rango': ref, 'fila': f, 'col': c, 'filaFin': f, 'colFin': c,
                'seccion': self.seccion(ff), 'etiqueta': limpio(etiqueta, 160), 'columna': columna, 'fila_texto': fila_t,
                'ejemplo': self.ejemplo(f, c), 'validacion': {'tipo': 'lista', 'valores': ['VERDADERO', 'FALSO'], 'ayuda': 'VERDADERO si la opción está marcada'},
                'id': f'{cod}!{ref}' if cod else ref, 'casilla': {'fila': ff, 'col': cc, 'tipo': marca},
            }
            if cod:
                campo['hoja'] = hoja
            out.append(campo)
        return out


# ---------------------------------------------------------------- instructivo
def partir_instructivo():
    """numeral → texto (instructivo_fuente.md: «## numeral» y su texto)."""
    with open(INSTRUCTIVO, encoding='utf-8') as fh:
        partes = re.split(r'^## (\S+)\s*$', fh.read(), flags=re.M)
    textos = {k: t.strip() for k, t in zip(partes[1::2], partes[2::2])}
    sobran = [k for k in textos if k not in TITULOS]
    assert not sobran, f'numerales del instructivo que no están en TITULOS: {sobran}'
    return textos


# ---------------------------------------------------------------- salida
def main():
    libro = Libro(BASE)
    ver = sys.argv[sys.argv.index('--ver') + 1] if '--ver' in sys.argv else None
    principal, anexos, resumen = [], [], []
    secciones_con_campos = set()
    for info in HOJAS:
        ex = Extractor(libro, info)
        campos = ex.extraer()
        for c in campos:
            secciones_con_campos.add(c['seccion'])
        resumen.append((info['hoja'], info['codigo'] or '(principal)', len(campos), sum(1 for c in campos if c.get('casilla')), ex.encabezados))
        if ver and ver in (info['codigo'], str(info['n'])):
            for c in campos:
                v = c['validacion']
                print(f"{c['id']:>12} | {c['seccion']:<6} | {c['etiqueta'][:70]:<70} | col: {c['columna'][:60]:<60} | {(v or {}).get('tipo', '')} {str((v or {}).get('valores', ''))[:50]}")
        if info['codigo'] is None:
            principal = campos
        else:
            if info['n'] is not None:
                ids = sorted({c['seccion'] for c in campos}, key=lambda k: [int(x) for x in k.split('.')])
                bloques = [{'id': k, 'titulo': TITULOS.get(k, k)} for k in ids]
            else:
                bloques = [{'id': k, 'titulo': t} for k, _, _, t in BLOQUES.get(info['hoja'], ())]
            anexos.append({'codigo': info['codigo'], 'hoja': info['hoja'], 'titulo': info['titulo'], 'bloques': bloques, 'campos': campos, 'tablas': []})

    # instructivo y secciones
    textos = partir_instructivo()
    os.makedirs(os.path.join(AQUI, 'instructivo'), exist_ok=True)
    for viejo in os.listdir(os.path.join(AQUI, 'instructivo')):
        if viejo.endswith('.md'):
            os.remove(os.path.join(AQUI, 'instructivo', viejo))
    secciones = []
    filas = {k: (a, b) for k, a, b in FILAS_PRINCIPAL}
    for k, titulo in TITULOS.items():
        padre = k.rsplit('.', 1)[0] if '.' in k else None
        if '.' in k and k not in secciones_con_campos and k not in textos:
            continue
        cuerpo = textos.get(k, '')
        archivo = None
        if cuerpo:
            archivo = f'instructivo/{k}.md'
            with open(os.path.join(AQUI, archivo), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(f'# {k} {titulo}\n\n{cuerpo}\n')
        ini, fin = filas.get(k, (1, 200) if k == '1' else (0, 0))
        secciones.append({'id': k, 'titulo': titulo, 'padre': padre, 'archivo': archivo, 'caracteres': len(cuerpo), 'filaIni': ini, 'filaFin': fin})

    def escribir(nombre, dato):
        with open(os.path.join(AQUI, nombre), 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(dato, fh, ensure_ascii=False, indent=1)
            fh.write('\n')

    escribir('campos.json', principal)
    escribir('secciones.json', secciones)
    escribir('anexos.json', {'hojas': anexos, 'catalogos': CATALOGOS})

    total = 0
    for hoja, cod, n, cas, enc in resumen:
        total += n
        print(f'{hoja:<26} {cod:<12} {n:>5} campos ({cas} casillas)  numerales: {", ".join(f"{k}@{f}" for f, k in enc)}')
    print(f'TOTAL {total} campos; {len(secciones)} numerales; instructivo: {sum(1 for s in secciones if s["archivo"])} archivos, {sum(s["caracteres"] for s in secciones):,} caracteres')
    sin = [k for k in TITULOS if k not in textos]
    if sin:
        print('numerales sin texto del instructivo:', sin)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
