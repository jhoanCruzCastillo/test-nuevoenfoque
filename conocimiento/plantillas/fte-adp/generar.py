"""Genera campos.json, secciones.json, anexos.json e instructivo/*.md de la FTE «Apoyo al Desarrollo Productivo
Agropecuario / Forestal Sostenible» (MIDAGRI) a partir de la ficha en blanco (base.xlsx, ver preparar_base.py)
y del instructivo oficial (conocimiento/texto/2_INSTRUCTIVO_FTE_ADP_MIDAGRI.txt).

Lee el XML del libro (no openpyxl: pierde las validaciones x14 y los controles).

Qué es un campo
  - Hojas protegidas: toda celda desbloqueada, sin fórmula y vacía de una fila y columna visibles (la de arriba
    a la izquierda si está combinada). Las alternativas 3 y 4 están ocultas en la base y no entran.
  - Casillas y botones de opción: su celda enlazada (columnas XFA:XFD), con el texto de la casilla como rótulo.
    Valen VERDADERO o FALSO.
  - Hojas sin proteger: por estructura. Valor neto de la producción (Agricola, Pecuaria, Forestal): el nombre de
    cada producto y el dato del año 1 de cada serie (los demás años son fórmulas). Conclusiones y Anexo 01: las
    celdas de texto que el instructivo pide llenar.
  Nunca una celda con fórmula.

Numerales: la hoja principal es «DATOS GENERALES» (sección 1); las demás hojas son anexos con su código, y el
numeral de cada campo es el del instructivo («2.01», «11.03»…), que se lee del encabezado que tiene encima en
su hoja. Así el instructivo de cada numeral acompaña a sus campos en cualquier hoja.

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
CONOCIMIENTO = os.path.normpath(os.path.join(AQUI, '..', '..'))
BASE = os.path.join(AQUI, 'base.xlsx')
INSTRUCTIVO = os.path.join(CONOCIMIENTO, 'texto', '2_INSTRUCTIVO_FTE_ADP_MIDAGRI.txt')

XFA = 16381
MAX_LISTA = 90  # una lista más larga (provincias, distritos, centros poblados) se pide como texto
PRINCIPAL = 'DATOS GENERALES'

# hoja → código de anexo, número de sección del instructivo y título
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
    dict(hoja='Anexo 01', codigo='AN1', n=None, titulo='Anexo 01. Datos del representante de los beneficiarios'),
    dict(hoja='Anexo 02', codigo='AN2', n=None, titulo='Anexo 02. Resumen del presupuesto de inversión'),
    dict(hoja='Protocolo final', codigo='PRO', n=None, titulo='Protocolo de evaluación de la ficha técnica'),
    dict(hoja='Agricola', codigo='AGR', n=None, titulo='Valor neto de la producción agrícola (sin y con proyecto)'),
    dict(hoja='Pecuaria', codigo='PEC', n=None, titulo='Valor neto de la producción pecuaria (sin y con proyecto)'),
    dict(hoja='Forestal', codigo='FOR', n=None, titulo='Valor neto de la producción forestal (sin y con proyecto)'),
]

# Títulos de los numerales (los del instructivo, que son los completos).
TITULOS = {
    '1': 'Datos generales',
    '1.01': 'Institucionalidad',
    '1.02': 'Responsabilidad funcional y tipología del proyecto de inversión',
    '1.03': 'Nombre del proyecto de inversión',
    '1.04': 'Alineamiento y contribución al cierre de una brecha prioritaria',
    '2': 'Área de estudio',
    '2.01': 'Localización del área de estudio del proyecto',
    '2.02': 'Localización del área de influencia del proyecto',
    '2.03': 'Croquis con la ubicación de los beneficiarios o los demandantes',
    '2.04': 'Análisis de las características (físicas, accesibilidad, disponibilidad de servicios e insumos) del área de estudio',
    '2.05': 'Peligros que pueden ocurrir en el área de estudio',
    '3': 'Unidad productora',
    '3.01': 'Nombre de la Unidad Productora',
    '3.02': 'Código de la unidad productora',
    '3.03': 'Localización geográfica de la Unidad Productora',
    '3.04': 'Diagnóstico de procesos de la Unidad Productora',
    '3.05': 'Diagnóstico de los activos de la UP',
    '3.06': 'Prácticas de mantenimiento de la UP',
    '3.07': 'Evolución de la producción de servicio provisto a los usuarios',
    '3.08': 'Exposición de la UP frente a los peligros identificados',
    '3.09': 'Vulnerabilidad por factores de fragilidad y resiliencia',
    '3.10': 'Mapa de peligros y su área de influencia',
    '4': 'Involucrados',
    '4.01': 'Descripción de la población afectada',
    '4.02': 'Descripción de otros involucrados',
    '4.03': 'Matriz de involucrados',
    '5': 'Problema y objetivo',
    '5.01': 'Definición del problema, sus causas y efectos',
    '5.02': 'Definición de los objetivos del proyecto',
    '5.03': 'Descripción de las alternativas de solución al problema',
    '6': 'Horizonte de evaluación',
    '6.01': 'Horizonte de evaluación',
    '7': 'Brecha del servicio',
    '7.01': 'Definición y caracterización del servicio o de la cartera de servicios',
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
    '9': 'Gestión del proyecto',
    '9.01': 'Plan de implementación',
    '9.02': 'Modalidad de ejecución del proyecto',
    '9.03': 'Requerimientos institucionales y normativos en la fase de Ejecución y la fase de Funcionamiento',
    '9.04': 'Entidad u órgano que estará a cargo de la operación y mantenimiento',
    '9.05': 'Fuente de financiamiento',
    '10': 'Sostenibilidad',
    '10.01': 'Descripción de la capacidad institucional en la sostenibilidad del proyecto',
    '10.02': 'Gestión integral de los riesgos',
    '11': 'Costo del proyecto',
    '11.01': 'Costo de ejecución física de las acciones',
    '11.02': 'Costos de operación y mantenimiento con y sin proyecto',
    '11.03': 'Cronograma de inversión de metas financieras',
    '11.04': 'Cronograma de metas físicas',
    '12': 'Evaluación social',
    '12.01': 'Beneficios sociales',
    '12.02': 'Costos sociales',
    '12.03': 'Flujos de beneficios y costos a precios sociales',
    '12.04': 'Indicadores de rentabilidad social',
    '12.05': 'Análisis de sensibilidad',
    '13': 'Marco lógico',
    '13.01': 'Matriz de marco lógico',
    '14': 'Conclusiones y recomendaciones',
    '14.01': 'Conclusiones',
    '14.02': 'Recomendaciones',
}

# Filas de la hoja principal por numeral (no tiene encabezados numerados).
FILAS_PRINCIPAL = [('1.01', 1, 24), ('1.02', 25, 39), ('1.03', 40, 47), ('1.04', 48, 200)]
# Encabezados de numeral que el formato rotula mal: (hoja, celda) → numeral
ENCABEZADO_CORREGIDO = {('MARCO LOGICO', 'B11'): '13.01'}

# Contadores de las macros (no son datos) y celdas que no se llenan.
EXCLUIR = {
    'AREA DE ESTUDIO': {'W16', 'W41', 'W74', 'K92', 'Y92', 'AM92', 'V114', 'B112'},  # B112: recuadro del croquis (imagen)
    'UNIDAD PRODUCTORA': {'P19', 'P36', 'B111'},  # B111: recuadro del mapa de peligros (imagen)
    'INVOLUCRADOS': {'F27'},
    'PROBLEMA-OBJETIVO': {'G20', 'P96'},
    'SOSTENIBILIDAD': {'N23'},
    # filas de título del protocolo (Identificación, Formulación, Evaluación): no llevan comentario
    'Protocolo final': {f'{c}{f}' for c in 'KLM' for f in (9, 19, 34)},
    # H584 y H658: celdas enlazadas a la casilla «¿El proyecto tiene aporte de los beneficiarios?»; el monto va en F584 y F658.
    'COSTO TOTAL': {'M30', 'M75', 'M120', 'M165', 'H584', 'H658'},
    # B18: «Procedencia de los beneficios», lista heredada de otra ficha (costos evitados por inundación);
    # O127 y O163: celdas sueltas sin rótulo.
    'EVALUACION SOCIAL': {'L14', 'B18', 'O127', 'O163'},
}
# Columnas de las alternativas 3 y 4 en hojas que las ponen lado a lado (el resto está oculto).
COLUMNAS_FUERA = {
    'HORIZONTE DE EVALUACIÓN': {'L', 'M', 'N', 'O'},
    # 9.01: el diagrama de barras (J:N) lo pinta el formato con las fechas de inicio y fin; no se llena.
    'GESTIÓN': {'J', 'K', 'L', 'M', 'N'},
}

# Alternativa de los bloques que el formato no rotula con «ALTERNATIVA N»: hoja → [(fila_ini, fila_fin, n)]
ALT_FILAS = {
    'PROBLEMA-OBJETIVO': [(99, 108, 1), (109, 118, 2)],
    'ANALISIS TÉCNICO': [(59, 63, 1), (64, 68, 2)],
}

# Rótulos que el formato arma con fórmulas (vacíos en la ficha en blanco) o que quedan lejos de la celda.
# Cada ajuste vale para las filas [a, b] y para las mismas filas desplazadas (la alternativa 2 repite el bloque).
#   fila:    rótulo de la fila. {k} = n.º de fila dentro del rango; {auto} = el rótulo leído de la hoja;
#            {a} y {b} = su primera y su última parte; {blk} = n.º de bloque cuando hay «paso».
#   cols:    columna → encabezado.   serie: (col_ini, col_fin, texto con {k} o {k0}) para columnas numeradas.
#   valid:   columna → 'texto' o 'numero': regla de la celda cuando la del formato confunde (una lista que depende
#            de otra celda y en la ficha en blanco muestra las opciones de otro caso; un monto con formato de %).
# El formato reparte las metas de 8.06 por su naturaleza: «Implementación» va a la tabla Intangibles y el resto
# («Adquisicion») a la tabla Infraestructura, cada una en el orden de 8.06.
ACC_INFRA = 'Tabla Infraestructura · fila {k}: la {k}.ª meta de 8.06 de naturaleza «Adquisicion» (las de «Implementación» no van en esta tabla)'
ACC_INTAN = 'Tabla Intangibles · fila {k}: la {k}.ª meta de 8.06 de naturaleza «Implementación» (contando solo las de «Implementación»)'
MRR_INFRA = 'Medida de reducción del riesgo o de mitigación ambiental {k} (infraestructura)'
MRR_INTAN = 'Medida de reducción del riesgo o de mitigación ambiental {k} (intangibles)'
COLS_MRR = {'B': 'Naturaleza de la acción', 'E': 'Activo', 'J': 'Unidad física · Cantidad', 'L': 'Dimensión física · Cantidad', 'M': 'Costo unitario (S/)'}
ES_NUMERO = re.compile(r'\(S/\.?\)|· Cantidad|Área \(m2\)|Altitud|Temperatura|Humedad|Precipitación|Contribución al cierre')
VNP_PRECIO_CON_PROYECTO = {'Agricola': (158,), 'Pecuaria': (158,), 'Forestal': (146,)}
OM_SOCIAL = {'C': 'Composición porcentual del costo', 'E': 'Factor de corrección a precios sociales', 'H': 'Composición porcentual del costo', 'J': 'Factor de corrección a precios sociales'}
AJUSTES = {
    'DATOS GENERALES': [
        dict(filas=(37, 37), fila='Tipología de proyecto', cols={'G': 'Tipología (de ella salen el servicio, el indicador de brecha y el nombre del proyecto)'}),
        dict(filas=(44, 44), fila='Nombre del proyecto · cadena productiva', cols={'P': 'Cadena productiva (el cultivo, la crianza o la especie forestal; el formato arma con ella el nombre: «Mejoramiento · servicio de … · cadena productiva · localización»)'}),
        dict(filas=(57, 57), fila='Tipo de proyecto que se formula', cols={'M': 'Tipo de proyecto (AGRICOLA o PECUARIO en la tipología agropecuaria; FORESTAL en la forestal)'}),
        dict(filas=(59, 59), fila='Contribución al cierre de brecha', cols={'M': 'Valor (cantidad de la unidad de medida del indicador: productores asistidos o hectáreas)'}),
    ],
    'UNIDAD PRODUCTORA': [
        dict(filas=(75, 75), fila='Producción del servicio provisto en los últimos cinco años (cantidad, en la unidad de medida que muestra la fila)', serie=('F', 'J', 'Año -{k5}')),
        dict(filas=(14, 14), fila='Nombre de la Unidad Productora', valid={'I': 'texto', 'O': 'texto', 'T': 'texto'}, cols={
            'F': 'Nombre de la UP · parte 1 de 4: tipo de entidad (lista)',
            'I': 'Nombre de la UP · parte 2 de 4 (lista que depende de la parte 1): si la parte 1 es Dirección Regional de Agricultura, Gerencia de Desarrollo Economico o Gerencia de Desarrollo Forestal, el DEPARTAMENTO (ej. «Ayacucho»); si es MIDAGRI, su programa o proyecto especial; si es Estación Experimental, SENASA o ATFFS, la sede',
            'O': 'Nombre de la UP · parte 3 de 4: solo si la parte 1 es Dirección Regional de Agricultura, la agencia agraria (ej. «AGENCIA AGRARIA HUANTA»); en los demás casos queda vacía',
            'T': 'Nombre de la UP · parte 4 de 4: solo si la parte 1 es Gerencia de Desarrollo Economico o Gerencia de Desarrollo Forestal, la municipalidad a la que pertenece, como en la lista (ej. «MUNICIPALIDAD DISTRITAL DE LURICOCHA», «MUNICIPALIDAD PROVINCIAL DE HUANTA»)'}),
        dict(filas=(22, 24), cols={'O': 'Coordenadas geográficas · Latitud', 'Q': 'Coordenadas geográficas · Longitud'}),
        dict(filas=(66, 69), fila='Mantenimiento del {k}.º activo de 3.05 (el de la fila {k} del diagnóstico de activos; el formato trae aquí su nombre)'),
    ],
    'INVOLUCRADOS': [
        dict(filas=(16, 16), fila='Población afectada por el problema (los futuros beneficiarios)', cols={'B': 'Total de la población afectada (personas)', 'E': 'Tipo de población', 'H': 'Unidad de medida (ej. Habitantes)', 'K': 'Fuente de información'}),
        dict(filas=(22, 22), fila='Otros involucrados: población distinta de la afectada (ej. el total de habitantes del distrito o del ámbito del proyecto)', cols={'B': 'Total de la población', 'E': 'Tipo de población', 'H': 'Unidad de medida (ej. Habitantes)', 'K': 'Fuente de información'}),
    ],
    'BRECHA DE SERVICIO': [
        # Los rótulos de estas filas los arma el formato según la tipología (en blanco salen los de la forestal).
        dict(filas=(25, 25), fila='Demanda del servicio (productores sin asistencia técnica, o sin intervención adecuada en la tipología forestal) · parámetros, supuestos considerados y fuentes de información', cols={'B': ''}),
        dict(filas=(37, 38), fila='Oferta del activo «Capacidad organizacional», en la unidad de medida del servicio (productores asistidos; hectáreas en la tipología forestal)'),
        dict(filas=(39, 40), fila='Oferta del activo «Módulos demostrativos», en la unidad de medida del servicio (si hoy no existen, queda vacío)'),
    ],
    'ANALISIS TÉCNICO': [
        dict(filas=(89, 118), desplazos=(0, 37), fila='Meta física {k}', cols={
            'B': 'Naturaleza de la acción', 'D': 'Activo (de él sale el factor de producción)', 'I': 'Unidad física · Cantidad',
            'K': 'Dimensión física · Cantidad (solo si el activo es de infraestructura: almacén, empacadora, vivero, cerco…, en metros; en equipos, módulos, vehículos e intangibles queda vacía)'}),
    ],
    'Anexo 02': [
        dict(filas=(5, 25), valid={'E': 'numero'}),
    ],
    'GESTIÓN': [
        dict(filas=(15, 15), desplazos=(0, 33), fila='Duración de la fase de Ejecución', cols={'D': 'Años', 'E': 'Meses'}),
        dict(filas=(21, 26), desplazos=(0, 33), fila='Expediente técnico o documento equivalente · {auto}'),
        dict(filas=(28, 33), desplazos=(0, 33), fila='Supervisión · {auto}'),
        dict(filas=(35, 45), desplazos=(0, 33), fila='Ejecución · {auto}'),
        dict(filas=(190, 194), fila='Fase de Formulación y Evaluación · {auto}'),
        dict(filas=(196, 200), fila='Fase de Ejecución · {auto}'),
    ],
    'COSTO TOTAL': [
        dict(filas=(21, 29), desplazos=(0, 90), fila=ACC_INFRA, cols={'M': 'Costo unitario (S/)'}),
        dict(filas=(31, 36), desplazos=(0, 90), fila=MRR_INFRA, cols=COLS_MRR),
        dict(filas=(41, 43), desplazos=(0, 90), cols={'M': 'Infraestructura · costos indirectos e impuestos · monto a precios de mercado (S/)'}),
        dict(filas=(54, 74), desplazos=(0, 90), fila=ACC_INTAN, cols={'M': 'Costo unitario (S/)'}),
        dict(filas=(76, 81), desplazos=(0, 90), fila=MRR_INTAN, cols=COLS_MRR),
        dict(filas=(86, 88), desplazos=(0, 90), cols={'M': 'Intangibles · costos indirectos e impuestos · monto a precios de mercado (S/)'}),
        dict(filas=(96, 99), desplazos=(0, 90), cols={'M': 'Otros costos de inversión · monto a precios de mercado (S/)'}),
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
    'MARCO LOGICO': [
        # su texto lo ponen fórmulas que en la ficha en blanco salen vacías
        dict(filas=(23, 23), fila='CONOCIMIENTO Y ACCESO A SERVICIOS DE INFORMACIÓN DE MERCADOS', cols={'E': 'Indicadores', 'H': 'Medios de verificación', 'K': 'Supuestos'}),
        dict(filas=(25, 25), fila='Acciones del proyecto (las de todas las filas)', cols={'E': 'Indicadores', 'H': 'Medios de verificación', 'K': 'Supuestos'}),
        dict(filas=(15, 31), cols={'E': 'Indicadores', 'H': 'Medios de verificación', 'K': 'Supuestos'}),
        dict(filas=(32, 45), fila='Acción {k} del marco lógico (el formato trae su nombre de las acciones del proyecto)', cols={'E': 'Indicadores', 'H': 'Medios de verificación', 'K': 'Supuestos'}),
    ],
    'EVALUACION SOCIAL': [
        # El flujo de 12.03 toma la columna C como año 0 y D:M como años 1 a 10 (el encabezado de 12.01 dice otra cosa).
        dict(filas=(33, 35), serie=('C', 'M', 'Año {k0} del flujo (S/)')),
        dict(filas=(47, 255), paso=(46, 7), fila='Acción {blk} (la {blk}.ª acción con costo de 11.01) · {auto}', cols={'C': 'Composición porcentual del costo de la acción', 'E': 'Factor de corrección a precios sociales', 'H': 'Composición porcentual del costo de la acción', 'J': 'Factor de corrección a precios sociales'}),
        # Costos de operación y mantenimiento incrementales a precios sociales: el rubro de cada grupo de filas.
        dict(filas=(495, 497), fila='Mantenimiento incremental · Personal · {b}', cols=OM_SOCIAL),
        dict(filas=(499, 504), fila='Mantenimiento incremental · Bienes · {b}', cols=OM_SOCIAL),
        dict(filas=(506, 511), fila='Mantenimiento incremental · Servicios · {b}', cols=OM_SOCIAL),
        dict(filas=(513, 518), fila='Mantenimiento incremental · Otros · {b}', cols=OM_SOCIAL),
        dict(filas=(521, 526), fila='Operación incremental · Actividades de operación en general · {b}', cols=OM_SOCIAL),
    ],
}
NOTA = re.compile(r'^\s*(?:\(?\*+\)?|nota\b)', re.I)

# Hojas sin proteger: campos por estructura.
CONCLUSIONES = {
    'B12': ('14.01', 'Atributo 1 del proyecto (escribe debajo del encabezado que trae la celda)'),
    'B13': ('14.01', 'Atributo 2 del proyecto (escribe debajo del encabezado que trae la celda)'),
    'B14': ('14.01', 'Atributo 3 del proyecto (escribe debajo del encabezado que trae la celda)'),
    'B15': ('14.01', 'Juicio técnico: conclusión sobre la viabilidad del proyecto (escribe debajo del encabezado que trae la celda)'),
    'B19': ('14.02', 'Recomendación 1 (máximo 500 caracteres)'),
    'B20': ('14.02', 'Recomendación 2 (máximo 500 caracteres)'),
    'B21': ('14.02', 'Variables críticas del proyecto (escribe debajo del encabezado que trae la celda)'),
    'B22': ('14.02', 'Condiciones que podrían afectar la sostenibilidad (escribe debajo del encabezado que trae la celda)'),
    'B23': ('14.02', 'Otros aspectos (escribe debajo del encabezado que trae la celda)'),
}
ANEXO_01 = {
    'C4': 'Nombres del representante de los beneficiarios',
    'C6': 'Apellidos del representante de los beneficiarios',
    'C8': 'DNI del representante de los beneficiarios',
    'C10': 'Correo electrónico del representante',
    'C12': 'Número de celular del representante',
    'C14': 'Organización de productores a la que representa',
}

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
            return {'tipo': 'texto', 'detalle': f'Texto: una de las {len(vals)} opciones de la lista desplegable de la celda, escrita igual que en la lista'}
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
            return self.info['codigo']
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
                blk = ''
                if aj.get('paso'):
                    base, paso = aj['paso']
                    blk = (f - base) // paso + 1
                    if (f - base) % paso == 0:
                        continue
                if aj.get('fila') is not None:
                    fila_t = aj['fila'].format(k=k, auto=fila_t, a=partes[0], b=partes[-1], blk=blk).strip(' ·')
                if letra in aj.get('cols', {}):
                    columna = aj['cols'][letra]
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
        if hoja == 'Anexo 01':
            return [(partir(r)[1], partir(r)[0]) for r in ANEXO_01]
        if hoja in ('Agricola', 'Pecuaria', 'Forestal'):
            return self.candidatos_vnp()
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

    def candidatos_vnp(self):
        """Nombre del producto (columna B) y dato del año 1 (columna C) de cada serie anual (la fila cuya
        columna D repite con una fórmula el valor de C)."""
        h, out = self.h, []
        for f in range(6, h.max_fila + 1):
            b, c, d = h.celdas.get((f, 2)), h.celdas.get((f, 3)), h.celdas.get((f, 4))
            if not c or c['f'] or c['v'] is not None or not d or not d['f'] or (d['ft'] and not re.search(r'\bC%d\b' % f, d['ft'])):
                continue
            if b and str(b['v'] or '').strip().upper().startswith('TOTAL'):
                continue
            if b and not b['f'] and b['v'] is None:
                out.append((f, 2))
            out.append((f, 3))
        # Precio de venta con proyecto del producto 1 (año 1): la celda no existe en el XML del formato (está
        # vacía y sin estilo), pero es de ingreso: el resto de la fila y de los productos copia el precio sin
        # proyecto, así que sin ella el primer año con proyecto queda sin ingresos.
        for f in VNP_PRECIO_CON_PROYECTO.get(self.info['hoja'], ()):
            c, abajo = h.celdas.get((f, 3)), h.celdas.get((f + 1, 3))
            if (f, 3) not in out and not (c and (c['f'] or c['v'] is not None)) and abajo and abajo['f']:
                out.append((f, 3))
        return sorted(out)

    def extraer(self):
        h, hoja, cod = self.h, self.info['hoja'], self.info['codigo']
        cands = self.candidatos()
        for k in cands:
            self.campos[k] = None
        fila_campos = self.fila_campos = {}
        for f, c in cands:
            fila_campos.setdefault(f, []).append((f, c))
        campos = []
        vnp = hoja in ('Agricola', 'Pecuaria', 'Forestal')
        bloque_vnp, situacion, orden = '', '', 0
        for f, c in cands:
            f1, c1, f2, c2 = h.rango(f, c)
            ref = f'{col_letra(c)}{f}'
            sec = self.seccion(f)
            if hoja == 'CONCLUSIONES':
                sec, etiqueta = CONCLUSIONES[ref]
                fila_t, columna = etiqueta, ''
            elif hoja == 'Anexo 01':
                etiqueta = ANEXO_01[ref]
                fila_t, columna = etiqueta, ''
            elif vnp:
                # título de la situación (sin/con proyecto) y del bloque (concepto) encima de la fila
                situacion = ''
                for fi in range(f, 0, -1):
                    t = h.texto(fi, 2)
                    if t and re.search(r'\b(SIN|CON)\s+PROYECTO', t, re.I):
                        situacion = 'sin proyecto' if re.search(r'\bSIN\s+PROYECTO', t, re.I) else 'con proyecto'
                        break
                bloque_vnp, ini = '', f
                for fi in range(f - 1, 0, -1):
                    if (fi, 3) not in self.campos and not (h.celdas.get((fi, 4)) or {}).get('f') and h.texto(fi, 2):
                        bloque_vnp, ini = limpio(h.texto(fi, 2)), fi
                        break
                orden = f - ini
                sec = f'{cod}.{"SP" if situacion == "sin proyecto" else "CP"}'
                if c == 2:
                    etiqueta = f'Nombre del producto {orden} ({situacion})'
                    fila_t, columna = f'Producto {orden}', 'Nombre del producto (cultivo, crianza o especie)'
                else:
                    etiqueta = f'{bloque_vnp or "Dato"} · producto {orden} · año 1 ({situacion})'
                    fila_t, columna = f'Producto {orden}', f'{bloque_vnp or "Dato"} · año 1 · {situacion}'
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
                'validacion': {'tipo': 'numero', 'detalle': 'Número'} if vnp and c == 3 else validacion_de(self.libro, h, f, c),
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
    """numeral → texto del instructivo (limpio)."""
    with open(INSTRUCTIVO, encoding='utf-8') as fh:
        bruto = fh.read()
    lineas = bruto.replace('\f', '\n').split('\n')
    orden = [k for k in TITULOS]
    pos = {k: i for i, k in enumerate(orden)}
    cortes = []  # (línea, numeral)
    actual = -1
    for i, ln in enumerate(lineas):
        if '.....' in ln:
            continue
        k = None
        m = re.match(r'^\s*0?(\d{1,2})\.(\d{2})\.?\s+\S', ln)
        ms = re.match(r'^\s*(?:4\.\d{1,2}\.?\s+)?Secci[oó]n\s+(\d{1,2})\s*[.:]\s*\S', ln)
        if m:
            k = f'{int(m.group(1))}.{m.group(2)}'
        elif ms and i > 300:
            k = ms.group(1)
        if k == '12.05' and actual < pos['12.04']:
            k = None
        if k and k in pos and pos[k] > actual:
            # «12.05. Indicadores…» repite por error el título de 12.04: es el análisis de sensibilidad
            cortes.append((i, k))
            actual = pos[k]
    textos = {}
    for j, (i, k) in enumerate(cortes):
        fin = cortes[j + 1][0] if j + 1 < len(cortes) else len(lineas)
        cuerpo = []
        for ln in lineas[i:fin]:
            ln = re.sub(r'[ \t]{2,}', ' ', ln).strip()
            if re.match(r'^\d{1,3}$', ln) or re.match(r'^P[aá]gina\s+\d+', ln, re.I):
                continue
            cuerpo.append(ln)
        t = re.sub(r'\n{3,}', '\n\n', '\n'.join(cuerpo)).strip()
        textos[k] = t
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
            elif info['codigo'] in ('AGR', 'PEC', 'FOR'):
                bloques = [{'id': f"{info['codigo']}.SP", 'titulo': f"{info['titulo'].split(' (')[0]} sin proyecto"}, {'id': f"{info['codigo']}.CP", 'titulo': f"{info['titulo'].split(' (')[0]} con proyecto"}]
            else:
                bloques = []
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
        padre = k.split('.')[0] if '.' in k else None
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
    escribir('anexos.json', {'hojas': anexos})

    total = 0
    for hoja, cod, n, cas, enc in resumen:
        total += n
        print(f'{hoja:<26} {cod:<12} {n:>5} campos ({cas} casillas)  numerales: {", ".join(f"{k}@{f}" for f, k in enc)}')
    print(f'TOTAL {total} campos; {len(secciones)} numerales; instructivo: {sum(1 for s in secciones if s["archivo"])} archivos, {sum(s["caracteres"] for s in secciones):,} caracteres')
    sin = [k for k in TITULOS if '.' in k and k not in textos]
    if sin:
        print('numerales sin texto del instructivo:', sin)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
