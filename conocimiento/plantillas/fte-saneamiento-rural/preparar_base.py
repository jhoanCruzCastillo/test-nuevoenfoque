"""Arma la ficha en blanco (base.xlsx) de la Ficha Técnica Estándar para la Formulación y Evaluación de
Proyectos del Servicio de Saneamiento Rural (MVCS, abril de 2026; Oficio N° 47-2026/VIVIENDA-SG-OGPP-OI e
Informe Técnico N° 170-2026-VIVIENDA/SG-OGPP-OI) a partir del formato oficial (.xlsm).

El formato oficial no se puede usar tal cual en la plataforma:
  - muchas celdas que no se llenan están desbloqueadas (tablas de proyección de la demanda, flujos de O&M,
    años y ceros fijos);
  - varias listas desplegables están incompletas, corridas o incluyen títulos y filas vacías, y la de la
    tecnología de las UBS (4.5) ofrece un valor que la tabla de costos per cápita no tiene;
  - tiene macros (VBA) que solo navegan entre hojas; ninguna calcula datos;
  - trae fórmulas que no calculan lo que el instructivo pide (ver FORMULAS).

Este script edita el XML dentro del zip (nunca guarda con openpyxl: perdería formatos condicionales y
validaciones extendidas) y deja:
  a) sin vínculos externos, sin nombres rotos ni calcChain (conocimiento/herramientas/limpiar_libro.py);
  b) sin valores cargados de fábrica en celdas de ingreso (VACIAR);
  c) con las celdas de ingreso desbloqueadas y todo lo demás bloqueado, y TODAS las hojas protegidas sin
     contraseña (la plataforma pone la suya al subir el libro): así la ficha marca qué se llena (INGRESOS);
  d) con las listas desplegables como validaciones corrientes (el formato las guarda como extensión x14):
     las incompletas se completan y las corridas se alinean (LISTAS);
  e) con formato de porcentaje, de fecha, de número o de texto donde hace falta (FORMATOS);
  f) sin macros: el libro pasa a ser .xlsx;
  g) con las fórmulas corregidas de FORMULAS (cada una con su motivo y su sustento);
  h) con celdas auxiliares en la columna XFD (fuera de lo que se ve) para las reglas de la revisión
     (AUXILIARES);
  i) sin valores en caché (fullCalcOnLoad) salvo los errores; con --collabora, con los valores que calcula
     Collabora para la ficha EN BLANCO (línea de base de lo que muestra el formato de fábrica).

Uso:
  python -I preparar_base.py [FORMATO_OFICIAL.xlsm] [SALIDA.xlsx] [--collabora http://localhost:9980]
"""
import io
import os
import re
import subprocess
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
CONOCIMIENTO = os.path.normpath(os.path.join(AQUI, '..', '..'))
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'mvcs', '1_FORMATO_FTE_SANEAMIENTO_RURAL_MVCS.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')
LIMPIAR = os.path.join(CONOCIMIENTO, 'herramientas', 'limpiar_libro.py')

P = 'Aspectos Generales'
AREA = 'Área de Estudio e Influencia'
UPAP = 'UP Agua Potable - UBS'
UPAS = 'UP Alcantarillado'
PELI = 'Exposición de UP a Peligros'
GEST = 'Diagnóstico Gestión Operativa'
POBL = 'Diagnóstico de Población'
DEMA = 'Estimación de Demanda'
OFER = 'Estimación de Oferta-Brecha'
ALTE = 'Alternativa Técnica'
INVE = 'Costos de Inversión'
OYM = 'Costos de O&M'
BENE = 'Beneficios Sociales'
PSOC = 'Costos a Precios Sociales'
EVAL = 'Evaluación Social'
SOST = 'Sostenibilidad'
MML = 'Matriz ML'


def filas(cols, *tramos):
    """filas('A B', (1, 3), (7, 9)) → A1:A3 B1:B3 A7:A9 B7:B9"""
    return [f'{c}{a}:{c}{b}' for a, b in tramos for c in cols.split()]


# Tramos de filas que se repiten en varias tablas.
# 2.2.2 B: una tabla por UP. El formato solo muestra las dos primeras (la 1.ª, con 9 filas): las filas 53 a 63 y
# 87 a 155 vienen OCULTAS y bloqueadas de fábrica, y así se quedan (la ficha no aplica a varios sistemas independientes).
BLOQUES_AGUA = [(44, 52), (67, 86)]
BLOQUES_UBS = [(168, 171), (173, 176), (178, 181), (183, 186)]  # 2.2.3 B
ALCAN_B = [(20, 29), (31, 40)]  # 2.2.4 B
GEST_A = [(12, 15), (17, 20), (22, 25), (27, 30)]  # 2.2.8 A: un tramo por centro poblado
GEST_C1, GEST_C2 = [(44, 63), (65, 84)], [(90, 94), (96, 100), (102, 106), (108, 112)]
GEST_C3, GEST_C4 = [(118, 127), (129, 138)], [(144, 150), (152, 158)]
METAS_A = [(30, 49), (51, 69), (71, 77)]  # 3.5.2: agua, un tramo por sistema
METAS_B = [(83, 87), (89, 93), (95, 99), (101, 105)]  # UBS, un tramo por centro poblado
METAS_C, METAS_D = [(111, 120), (122, 131)], [(137, 143), (145, 150)]
METAS_E = [(155, 156)]
INV_AGUA, INV_UBS, INV_ALC, INV_PTAR, INV_INT = (12, 29), (31, 41), (43, 53), (55, 60), (62, 65)
INVERSION = [INV_AGUA, INV_UBS, INV_ALC, INV_PTAR, INV_INT]  # 3.6.1
SUELTAS_F = [(139, 142), (144, 145), (147, 150)]
FISICO = [(93, 138), *SUELTAS_F]  # 3.6.3
FECHAS_F = [(93, 93), (111, 111), (122, 122), (133, 133), *SUELTAS_F]
FECHAS_FIN = [(156, 156), (175, 175), (187, 187), (199, 199), (206, 209), (212, 213), (215, 218)]  # 3.6.4
# Rubros de O&M con fila de ingreso (3.7.1 y 3.7.2).
OYM_AGUA = [(13, 19), (23, 28), (30, 35)]
OYM_UBS = [(100, 105), (107, 112)]
OYM_ALC = [(123, 128), (131, 136), (138, 143)]
# Rubros a precios sociales: 4.2.1 (inversión) y 4.3 (O&M). Las dos primeras filas de cada tramo de 4.3 son
# los bienes transables y no transables y la última, el combustible: la mano de obra viene de 3.7 por fórmula.
SOC_INV = [(12, 17), (20, 25), (28, 33), (36, 41), (44, 49)]
SOC_OYM = [(76, 81), (85, 90), (92, 97), (163, 168), (170, 175), (185, 190), (193, 198), (200, 205)]

# c) Celdas de ingreso (desbloqueadas). En una celda combinada basta su primera celda. Todo lo demás de
#    TODAS las hojas queda bloqueado y las hojas, protegidas. No se ofrecen (el formato las trae desbloqueadas):
#    - 3.1 «otras conexiones» del año base (I46): la tabla ya cuenta las instituciones en otra columna;
#    - 2.2.8 C.4 fila 151 (título) y 3.7.1 R21: no son datos;
#    - 4.1.2 F16, G18, O16 y P18: ceros fijos del año 0.
INGRESOS = {
    P: ['I9:I13', 'I16:I19', 'C28', *filas('C I N', (32, 35)), 'D39', 'G39', 'K39', *filas('N R', (39, 42)), 'C45'],
    AREA: ['AF12', 'AF20', 'X20:X23', 'C26', *filas('N Q U W Z AD', (32, 35)), *filas('C I K L M O Q T W X AB', (40, 47)), 'O50',
           *filas('C G H L O S T', (56, 61))],
    UPAP: [*filas('E L Q T U W AA AE AH', (11, 26)), *filas('L N Q AA', (33, 37)),
           *filas('C H I K L M N O Q T V X Z', *BLOQUES_AGUA), *filas('C J M N P', (160, 163)),
           *filas('C K M O Q S X', *BLOQUES_UBS)],
    UPAS: [*filas('C E F G H I J K L M N O P', (11, 14)), *filas('C F G H I J K L M N O P', *ALCAN_B),
           *filas('C D E F G H I J K L M N O P', (47, 50)), *filas('C E F G H I J K L', (55, 58)),
           *filas('C F G H I J K L M N O P', (64, 70))],
    PELI: [*filas('G I K M', (10, 15)), *filas('I K M O Q S', (23, 38))],
    GEST: [*filas('C E F G H I J K L M N O Q', *GEST_A), 'E35:H36', *filas('C E G H I J K', *GEST_C1),
           *filas('C G H I J K', *GEST_C2, *GEST_C3, *GEST_C4)],
    POBL: ['N11', 'N14:N22', 'L20:L22', *filas('H J L N', (27, 30)), *filas('F H J L', (38, 41)),
           *filas('L R', (51, 54), (61, 64)), *filas('C G J N R', (71, 77)), 'F82', *filas('F J N R V', (85, 85), (87, 87), (90, 93)),
           'F95', 'F101', *filas('F J N R V', (105, 105), (108, 111)), 'F113', *filas('D J P', (118, 123)), 'C128',
           'S139', 'S140', 'S144', 'S146'],
    DEMA: ['F8', *filas('N P Q R', (15, 17)), 'H26:H37', 'J25:J28', 'J30:J37', 'I74:I95', 'I103:I124'],
    OFER: filas('H J', (11, 19), (25, 27)),
    ALTE: ['G10:G21', 'N10', 'N13', 'N16', 'N19', 'C29', 'C50', 'C70',
           *filas('C E G I J K L M O', *METAS_A, *METAS_B, *METAS_C, *METAS_D), *filas('C E G I J K L', *METAS_E)],
    INVE: ['O9', 'P9', 'R9', *filas('L M', (11, 11), (30, 30), (42, 42), (54, 54)), *filas('D F H I J', *INVERSION),
           *filas('H I J', (69, 70), (72, 75)), 'S78', 'K91', *filas('K L M N O P Q R', *FISICO),
           *filas('I J', *FECHAS_F, *FECHAS_FIN)],
    OYM: [*filas('E F G I L M N', *OYM_AGUA), 'F42', 'F43', *filas('E F H I L M N', *OYM_UBS, *OYM_ALC), 'J114', 'O114'],
    BENE: ['O24:O26', 'H33:H36', 'K44:K63'],
    PSOC: [*filas('G J', *SOC_INV), 'J52:J55', *filas('G N', *SOC_OYM), 'H105',
           *[f'{c}{r}' for a, b in SOC_OYM for r in (a, a + 1, b) for c in 'EM']],
    EVAL: ['Q13', 'K46', *[f'{c}{r}' for r in (76, 78, 80, 82, 84) for c in 'JL'], 'K92', 'K93'],
    SOST: ['F11', 'F12', 'G39', 'J39', 'C45', 'H51:H55', 'O51:O55', *filas('C F I K M', (61, 64)), 'E69:E71', 'I69',
           *filas('E I N', (73, 75))],
    MML: ['J9:J15', *filas('D J', (16, 31)), 'C35'],
}

# b) Valores de fábrica que se vacían en celdas de ingreso: el formato rural no trae ninguno que estorbe.
VACIAR = {}


# g) Fórmulas corregidas: celda → (fórmula, motivo y sustento). AGREGADAS son las que el formato no tenía.
MAXIMOS = {92: 'agua potable', 93: 'saneamiento básico', 94: 'alcantarillado'}
AGREGADAS = {(INVE, 'H109')}
SIN_SERVICIO = ('en un proyecto de CREACIÓN no hay servicio sin proyecto y su costo es cero; el formato lo dejaba vacío, el vacío '
                'anulaba los costos incrementales de los años 1 a 20 y el VAN quedaba reducido a la inversión, sin TIR')
FORMULAS = {
    OYM: {f'J{r}': (f'IF(N($F$44)=0,"",N(H{r})*$F$44)', f'3.7.1 y 4.4.1: {SIN_SERVICIO}') for r in range(48, 68)},
    PSOC: {**{f'M{r}': (f'IF(N($J$106)=0,"",N(I{r})*$J$106)', f'4.3.3: {SIN_SERVICIO}') for r in range(111, 131)},
           # Los años 1 y 3 tienen su propia fórmula; los demás copian a uno de los dos.
           **{f'P{r}': ('IF(AND(O83=0,H83=0),"",O83)', f'4.3.3: {SIN_SERVICIO}') for r in (136, 138)}},
    OFER: {'E96': (f"'{DEMA}'!J75", '3.4.2: el balance de UBS del año 0 tomaba la fila «BASE» de la demanda (J74) y el año 1, la del año '
                   '1 (J76): se saltaba la del año 0 (J75), que sí usan los demás balances'),
           'Q38': (f"'{DEMA}'!V47", '3.4.1: la brecha de la línea de impulsión del año 0 tomaba la fila «BASE» de la demanda (V46); las '
                   'demás columnas toman la del año 0 (fila 47)')},
    INVE: {
        'H109': ('IF(H28="","",H28)', '3.6.3: la meta del componente 17 de agua potable no se mostraba en su fila (vacía de fábrica)'),
        'H110': ('IF(H29="","",H29)', '3.6.3: la meta del componente 18 de agua potable mostraba la del 17 (H28)'),
    },
    BENE: {'I37': ('IF(COUNT(I33:I36)=0,"",SUM(I33:I36))',
                   '4.1.1: el valor social del tiempo de acarreo sumaba solo madre y padre (I33+I34), mientras el volumen acarreado '
                   '(P37) suma a los cuatro; el instructivo pide el tiempo de todos los miembros que acarrean. Además quedaba vacío '
                   'si uno de los dos no acarrea')},
    EVAL: {
        'E47': (f"'{DEMA}'!E75", '4.4.2: la población del año 0 tomaba la fila «BASE» de la demanda, no la del año 0'),
        **{f'F{r}': (f"IF(N('{DEMA}'!$J$26)+N('{DEMA}'!$J$27)=0,\"\",MIN(1,N('{DEMA}'!$J$26)+N('{DEMA}'!$J$27)))",
                     '4.4.2: el porcentaje de población conectada al saneamiento tomaba la cobertura de AGUA POTABLE; debe ser la de '
                     'saneamiento (UBS más alcantarillado, 3.1.3)') for r in range(48, 68)},
        'L69': ('IFERROR(AVERAGE(G48:G67),"")', '4.4.2: el ICE dividía entre la población total promedio; el instructivo lo define sobre '
                'la población beneficiaria promedio. En su ejemplo (cobertura 100 %) ambas coinciden: 752 personas, ICE 3,858'),
        **{f'O{r}': (f'IF(H{r}="","",IF(ISNUMBER(M{r}),IF(H{r}>M{r},"SUPERA EL COSTO PERCAPITA MÁXIMO","NO SUPERA EL COSTO PERCAPITA MÁXIMO"),'
                     '"SIN COSTO PERCAPITA MÁXIMO PARA ESTA ZONA O TIPO"))',
                     f'4.5: el costo per cápita de {s} salía «NO SUPERA» cuando la tabla del sector no tiene un máximo (N.A.) o falta '
                     'elegir el tipo') for r, s in MAXIMOS.items()},
    },
}

# d) Listas desplegables: rango → fórmula (None = sin lista). Las demás conservan la del formato.
SI_NO = '"Si,No"'
MARCA = '"X"'
UM_FISICA = "'Datos 1'!$F$4:$F$7"
FACTOR = "'Datos 2'!$A$13:$A$16"
ACTIVO_UBS = "'Datos 2'!$M$136:$M$137"
SOCIAL = "'Datos 2'!$G$22:$G$24"
LISTAS = {
    UPAP: {f'T{a}:T{b}': SI_NO for a, b in BLOQUES_AGUA},  # la pregunta es Sí/No; desde la 3.ª fila ofrecían otra lista
    UPAS: {'C64': "'Datos 2'!$M$116:$M$118", 'C65:C70': "'Datos 2'!$M$116:$M$118"},  # incluía unidades de medida
    PELI: {'G10:G15': MARCA, 'I10:I15': MARCA, 'K10:K15': MARCA},
    GEST: {f'C{a}:C{b}': "'Datos 2'!$M$96:$M$100" for a, b in GEST_C3},
    POBL: {'G71:G77': "'Datos 3'!$B$52:$B$53", 'N27:N30': "'Datos 3'!$B$56:$B$58"},  # faltaban en las primeras filas
    ALTE: {
        **{f'G{a}:G{b}': FACTOR for a, b in [*METAS_A, *METAS_B, *METAS_C, *METAS_D, *METAS_E]},  # incompletas
        **{f'{c}{a}:{c}{b}': UM_FISICA for a, b in [*METAS_A, *METAS_B, *METAS_E] for c in 'IK'},
        **{f'E{a}:E{b}': ACTIVO_UBS for a, b in METAS_B},
        'E155:E156': SOCIAL,  # sin el plan de monitoreo arqueológico, que 3.6.1 sí ofrece
        **{f'C{r}': "'Datos 1'!$C$51:$C$55" for r in (29, 50, 70)},
    },
    INVE: {'D62:D65': "'Datos 1'!$N$4:$N$10"},
    EVAL: {'K93': '"ARRASTRE HIDRÁULICO,UBS/COMPOSTERA,COMPOSTAJE CONTINUO"'},  # ofrecía COMPOSTERA, que la tabla no tiene
    SOST: {'H51:H55': MARCA, 'O51:O55': MARCA},
}

# e) Formatos de celda (numFmtId: 0 = general; 1 = 0; 2 = 0.00; 4 = #,##0.00; 10 = 0.00 %; 14 = fecha corta; 49 = texto).
FORMATOS = {
    P: {49: ['R39:R42']},  # ubigeo: conserva el cero inicial
    AREA: {14: ['I40:I47'], 2: ['K40:L47']},
    UPAP: {49: ['Q11:Q26'], 0: ['J160:J163', 'M160:M163'], 2: ['N160:N163']},  # J y M traían formato de fecha
    UPAS: {2: [*filas('F G', (11, 14), (47, 50), (55, 58))]},
    GEST: {10: filas('H', *GEST_A), 4: filas('I J', *GEST_A), 14: filas('J', *GEST_C1, *GEST_C2, *GEST_C3, *GEST_C4)},
    POBL: {10: ['L22']},
    DEMA: {10: ['H26:H27', 'J25:J27', 'H30', 'J30', 'H33', 'J33', 'H37', 'J37'], 2: ['H31:H32', 'J31:J32']},
    INVE: {10: ['O9', 'P9', 'R9'], 14: filas('I J', *FECHAS_F, *FECHAS_FIN), 4: filas('I', *INVERSION)},
    OYM: {4: filas('I N', *OYM_AGUA, *OYM_UBS, *OYM_ALC)},
    BENE: {2: ['O24:O26', 'H33:H36']},
    PSOC: {4: [f'M{r}' for a, b in SOC_OYM for r in (a, a + 1)]},
    EVAL: {10: ['Q13', 'K46', 'J82', 'L82']},
    SOST: {10: ['F11']},
}


# h) Celdas auxiliares (columna XFD) para las reglas de plantilla.json → revision.
def menos(a, b):
    return f'IF(AND(ISNUMBER({a}),ISNUMBER({b})),ROUND({a}-{b},4),"")'


SIST = {32: 'SISTEMA DE ABASTECIMIENTO DE AGUA POTABLE', 33: 'SISTEMA DE ALCANTARILLADO SANITARIO',
        34: 'SISTEMA DE TRATAMIENTO DE AGUAS RESIDUALES', 35: 'SISTEMA DE SANEAMIENTO BÁSICO'}
AUXILIARES = {
    P: {  # 1.3: qué sistemas interviene el proyecto (1 = sí), para pedir solo sus partes
        **{f'XFD{r}': f'IF(COUNTIF($N$32:$N$35,"{s}")>0,1,0)' for r, s in SIST.items()},
        'XFD36': 'IF(XFD33+XFD34>0,1,0)',  # alcantarillado o tratamiento
        'XFD37': 'IF(XFD33+XFD34+XFD35>0,1,0)',  # algún sistema de saneamiento
        # y cuáles ya existen (su naturaleza no es CREACIÓN): solo esos tienen diagnóstico de la UP
        **{f'XFD{r + 6}': f'IF(COUNTIF($N$32:$N$35,"{s}")>COUNTIFS($N$32:$N$35,"{s}",$C$32:$C$35,"CREACIÓN"),1,0)' for r, s in SIST.items()},
    },
    POBL: {f'XFD{r}': menos(f'S{r}', f'Q{r}') for r in (139, 140, 144, 146)},  # contribución (d) − brecha (c)
    DEMA: {
        'XFD26': f'IF(ISNUMBER(H15),IF(H15>2000,1,0),0)',  # la ficha es para el ámbito rural (hasta 2,000 habitantes)
        'XFD27': 'IF(OR(ISNUMBER(J26),ISNUMBER(J27)),ROUND(N(J26)+N(J27),4),"")',  # UBS + alcantarillado
        'XFD33': menos('H33', 'J33'),  # pérdidas: sin − con
    },
    OFER: {f'XFD{r}': menos(f'J{r}', f'H{r}') for r in [*range(11, 20), *range(25, 28)]},
    INVE: {'XFD9': f"IF(AND('{SOST}'!$H$51<>\"\",COUNTA('{SOST}'!$H$52:$H$55)=0,N($P$9)+N($R$9)>0),1,0)"},
    PSOC: {
        **{f'XFD{g}': f"IF(AND(N(G{g})>0,N('{INVE}'!$S${q})>0),ROUND(G{g}-'{INVE}'!$S${q},2),\"\")"
           for g, q in ((11, 11), (19, 30), (27, 42), (35, 54), (43, 61))},
        'XFD99': f"IF(N(E99)>0,ROUND(E99-'{OYM}'!$J$37,2),\"\")",
        'XFD100': f"IF(N(M99)>0,ROUND(M99-'{OYM}'!$O$37,2),\"\")",
        'XFD162': f"IF(N(E162)+N(E169)>0,ROUND(E162+E169-'{OYM}'!$J$99-'{OYM}'!$J$106,2),\"\")",
        'XFD206': f"IF(N(E206)>0,ROUND(E206-'{OYM}'!$J$144,2),\"\")",
        'XFD207': f"IF(N(M206)>0,ROUND(M206-'{OYM}'!$O$144,2),\"\")",
    },
    EVAL: {f'XFD{r}': f'IF(AND(ISNUMBER(H{r}),ISNUMBER(M{r})),ROUND(MAX(0,H{r}-M{r}),2),"")' for r in (92, 93, 94)},
    SOST: {'XFD39': 'IF(AND(ISNUMBER(C39),ISNUMBER(H36),N(C39)>0),ROUND(H36/C39,4),"")'},  # cuota máxima ÷ capacidad de pago
}

PROTECCION = '<sheetProtection sheet="1" objects="1" scenarios="1" formatCells="0" formatColumns="0" formatRows="0"/>'

CELDA = re.compile(r'<c\b([^>]*?)(/>|>(.*?)</c>)', re.S)
FILA = re.compile(r'<row\b([^>]*?)(/>|>(.*?)</row>)', re.S)


def col_num(letras):
    n = 0
    for ch in letras:
        n = n * 26 + ord(ch) - 64
    return n


def col_letras(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def partir(ref):
    m = re.match(r'\$?([A-Z]+)\$?(\d+)$', ref)
    return col_num(m.group(1)), int(m.group(2))


def celdas(rangos):
    out = []
    for rg in rangos:
        a, b = (rg.split(':') + [rg])[:2]
        (c1, r1), (c2, r2) = partir(a), partir(b)
        out += [f'{col_letras(c)}{r}' for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
    return out


def desescapar(s):
    return s.replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'").replace('&amp;', '&')


def escapar(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def hojas_del_libro(files):
    wb = files['xl/workbook.xml'].decode('utf-8')
    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    destino = {}
    for m in re.finditer(r'<Relationship\b[^>]*>', rels):
        destino[re.search(r'\bId="([^"]+)"', m.group(0)).group(1)] = re.search(r'\bTarget="([^"]+)"', m.group(0)).group(1)
    out = {}
    for m in re.finditer(r'<sheet\b([^>]*)/>', wb):
        nombre = desescapar(re.search(r'\bname="([^"]*)"', m.group(1)).group(1))
        t = destino[re.search(r'\br:id="([^"]+)"', m.group(1)).group(1)].lstrip('/')
        out[nombre] = t if t.startswith('xl/') else 'xl/' + t
    return out


class Estilos:
    """cellXfs de styles.xml: saber si un estilo bloquea y crear variantes (bloqueada, desbloqueada, %)."""

    def __init__(self, xml):
        self.xml = xml
        self.m = re.search(r'<cellXfs\b[^>]*>(.*?)</cellXfs>', xml, re.S)
        self.xfs = [x.group(0) for x in re.finditer(r'<xf\b[^>]*?(?:/>|>.*?</xf>)', self.m.group(1), re.S)]
        self.nuevos = []
        self.cache = {}

    def xf(self, i):
        todos = self.xfs + self.nuevos
        return todos[i] if 0 <= i < len(todos) else self.xfs[0]

    def bloqueado(self, i):
        return not re.search(r'<protection\b[^>]*\blocked="(?:0|false)"', self.xf(i))

    def _nuevo(self, clave, xf):
        if clave not in self.cache:
            self.cache[clave] = len(self.xfs) + len(self.nuevos)
            self.nuevos.append(xf)
        return self.cache[clave]

    def con_bloqueo(self, i, bloquear):
        if self.bloqueado(i) == bloquear:
            return i
        xf = self.xf(i)
        prot = '' if bloquear else '<protection locked="0"/>'
        xf = re.sub(r'<protection\b[^>]*?(?:/>|>.*?</protection>)', '', xf, flags=re.S)
        if prot:
            xf = xf[:-2] + f'>{prot}</xf>' if xf.endswith('/>') else xf.replace('</xf>', f'{prot}</xf>')
        elif re.fullmatch(r'<xf\b[^>]*></xf>', xf):
            xf = xf[:-len('></xf>')] + '/>'
        xf = re.sub(r'\bapplyProtection="[^"]*"', 'applyProtection="1"', xf) if 'applyProtection=' in xf else xf.replace('<xf', '<xf applyProtection="1"', 1)
        return self._nuevo(('b', i, bloquear), xf)

    def con_formato(self, i, num_fmt):
        xf = self.xf(i)
        xf = re.sub(r'\bnumFmtId="\d+"', f'numFmtId="{num_fmt}"', xf) if 'numFmtId=' in xf else xf.replace('<xf', f'<xf numFmtId="{num_fmt}"', 1)
        xf = re.sub(r'\bapplyNumberFormat="[^"]*"', 'applyNumberFormat="1"', xf) if 'applyNumberFormat=' in xf else xf.replace('<xf', '<xf applyNumberFormat="1"', 1)
        return self._nuevo(('f', i, num_fmt), xf)

    def a_xml(self):
        if not self.nuevos:
            return self.xml
        total = len(self.xfs) + len(self.nuevos)
        bloque = self.m.group(0)
        nuevo = re.sub(r'^<cellXfs\b[^>]*>', f'<cellXfs count="{total}">', bloque)
        nuevo = nuevo[: -len('</cellXfs>')] + ''.join(self.nuevos) + '</cellXfs>'
        return self.xml[: self.m.start()] + nuevo + self.xml[self.m.end():]


def estilo_de(attrs):
    m = re.search(r'\bs="(\d+)"', attrs)
    return int(m.group(1)) if m else 0


def con_estilo(attrs, s):
    return re.sub(r'\bs="\d+"', f's="{s}"', attrs) if re.search(r'\bs="\d+"', attrs) else f'{attrs} s="{s}"'


def sin_tipo(attrs):
    return re.sub(r'\s+t="[^"]*"', '', attrs)


class Hoja:
    """Filas y celdas de una hoja, editables y serializables en orden."""

    def __init__(self, xml):
        if '<sheetData/>' in xml:
            xml = xml.replace('<sheetData/>', '<sheetData></sheetData>')
        i, j = xml.index('<sheetData'), xml.index('</sheetData>') + len('</sheetData>')
        self.antes, self.despues = xml[:i], xml[j:]
        cuerpo = xml[i:j]
        self.filas = {}  # n → [attrs, {col: [attrs, interior|None]}]
        for mf in FILA.finditer(cuerpo):
            n = int(re.search(r'\br="(\d+)"', mf.group(1)).group(1))
            cs = {}
            for mc in CELDA.finditer(mf.group(3) or ''):
                ref = re.search(r'\br="([A-Z]+\d+)"', mc.group(1)).group(1)
                cs[partir(ref)[0]] = [mc.group(1), mc.group(3) if mc.group(2) != '/>' else None]
            self.filas[n] = [mf.group(1), cs]

    def celda(self, ref, crear=False):
        col, n = partir(ref)
        if n not in self.filas:
            if not crear:
                return None
            self.filas[n] = [f' r="{n}"', {}]
        cs = self.filas[n][1]
        if col not in cs:
            if not crear:
                return None
            cs[col] = [f' r="{ref}"', None]
            self.filas[n][0] = re.sub(r'\s+spans="[^"]*"', '', self.filas[n][0])
        return cs[col]

    def xml(self):
        partes = []
        for n in sorted(self.filas):
            attrs, cs = self.filas[n]
            cuerpo = ''.join(f'<c{a}/>' if dentro is None else f'<c{a}>{dentro}</c>' for _, (a, dentro) in sorted(cs.items()))
            partes.append(f'<row{attrs}>{cuerpo}</row>' if cuerpo else f'<row{attrs}/>')
        return f'{self.antes}<sheetData>{"".join(partes)}</sheetData>{self.despues}'


DV = re.compile(r'<((?:x14:)?)dataValidation\b([^>]*?)(?<!/)>(.*?)</\1dataValidation>', re.S)
ROTA = re.compile(r'#REF!|\[\d+\]|\.xls')


def rangos(refs):
    """Celdas sueltas → rangos por columna."""
    out, por_col = [], {}
    for r in refs:
        c, n = partir(r)
        por_col.setdefault(c, []).append(n)
    for c, ns in sorted(por_col.items()):
        ns = sorted(set(ns))
        ini = ant = ns[0]
        for n in [*ns[1:], None]:
            if n is not None and n == ant + 1:
                ant = n
                continue
            out.append(f'{col_letras(c)}{ini}' + (f':{col_letras(c)}{ant}' if ant > ini else ''))
            ini = ant = n
    return out


def listas(xml, cambios, ingresos, cuenta):
    """d) Todas las listas de la hoja (corrientes y x14) como validaciones corrientes, solo en celdas de ingreso."""
    de = {}
    for m in DV.finditer(xml):
        tipo = re.search(r'\btype="([^"]*)"', m.group(2))
        sq = re.search(r'\bsqref="([^"]*)"', m.group(2)) or re.search(r'<xm:sqref>(.*?)</xm:sqref>', m.group(3), re.S)
        f = re.search(r'<(?:x14:)?formula1>(.*?)</(?:x14:)?formula1>', m.group(3), re.S)
        if not tipo or tipo.group(1) != 'list' or not f:
            continue
        formula = desescapar(re.sub(r'<[^>]+>', '', f.group(1))).strip()
        if ROTA.search(formula):
            cuenta['listas_rotas'] += 1
            continue
        for ref in celdas(sq.group(1).split()):
            if ref in ingresos:
                de[ref] = formula
    for rango, formula in cambios.items():
        for ref in celdas([rango]):
            assert ref in ingresos, ('lista en una celda que no es de ingreso', rango)
            if formula is None:
                de.pop(ref, None)
            else:
                if de.get(ref) != formula:
                    cuenta['listas_repuestas'] += 1
                de[ref] = formula
    xml = re.sub(r'<dataValidations\b.*?</dataValidations>|<dataValidations\b[^>]*/>', '', xml, flags=re.S)
    xml = re.sub(r'<ext\b[^>]*>\s*<x14:dataValidations\b.*?</x14:dataValidations>\s*</ext>', '', xml, flags=re.S)
    xml = re.sub(r'<extLst>\s*</extLst>', '', xml)
    assert 'x14:dataValidation' not in xml
    if not de:
        return xml
    por_formula = {}
    for ref, f in de.items():
        por_formula.setdefault(f, []).append(ref)
    bloque = ''.join('<dataValidation type="list" allowBlank="1" showInputMessage="1" showErrorMessage="1" '
                     f'sqref="{" ".join(rangos(refs))}"><formula1>{escapar(f)}</formula1></dataValidation>'
                     for f, refs in por_formula.items())
    cuenta['listas'] += len(de)
    # Va después de mergeCells/phoneticPr/conditionalFormatting y antes de hyperlinks, printOptions…
    i = xml.index('</sheetData>')
    i += re.search(r'<(?:hyperlinks|printOptions|pageMargins|pageSetup|headerFooter|rowBreaks|colBreaks|customProperties|'
                   r'ignoredErrors|drawing|legacyDrawing|extLst)\b|</worksheet>', xml[i:]).start()
    return xml[:i] + f'<dataValidations count="{len(por_formula)}">{bloque}</dataValidations>' + xml[i:]


def proteger(xml):
    xml = re.sub(r'<sheetProtection\b[^>]*/>', '', xml)
    m = re.search(r'</sheetData>(<sheetCalcPr\b[^>]*/>)?', xml)
    return xml[:m.end()] + PROTECCION + xml[m.end():]


def bloquear_columnas_y_filas(xml, estilos, cuenta):
    """Estilos de columna y de fila desbloqueados (celdas vacías que no existen en el XML): se bloquean."""
    def col(m):
        a = m.group(0)
        s = re.search(r'\bstyle="(\d+)"', a)
        if s and not estilos.bloqueado(int(s.group(1))):
            cuenta['estilos_columna'] += 1
            return a.replace(s.group(0), f'style="{estilos.con_bloqueo(int(s.group(1)), True)}"')
        return a
    i = xml.find('<sheetData')
    cabeza = re.sub(r'<col\b[^>]*/>', col, xml[:i])
    return cabeza + xml[i:]


def limpiar(fuente, destino):
    codigo = ('import runpy, site, sys; sys.path.append(site.getusersitepackages()); '
              'sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")')
    r = subprocess.run([sys.executable, '-I', '-c', codigo, LIMPIAR, fuente, destino, '--reapuntar'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise SystemExit(f'limpiar_libro.py falló: {r.stderr}')
    return r.stdout.strip()


def preparar(fuente, salida):
    tmp = tempfile.NamedTemporaryFile(suffix='.xlsm', delete=False)
    tmp.close()
    try:
        print('a) limpiar_libro:', limpiar(fuente, tmp.name))
        with zipfile.ZipFile(tmp.name) as z:
            files = {n: z.read(n) for n in z.namelist()}
            fechas = {i.filename: i.date_time for i in z.infolist()}
    finally:
        os.unlink(tmp.name)

    hojas = hojas_del_libro(files)
    estilos = Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = {k: 0 for k in ('vaciadas', 'ingresos', 'bloqueadas', 'formulas', 'cache', 'errores_cache', 'listas', 'listas_rotas',
                             'listas_repuestas', 'auxiliares', 'estilos_columna', 'formatos')}
    for nombre in [*INGRESOS, *FORMULAS, *LISTAS, *FORMATOS, *AUXILIARES, *VACIAR]:
        assert nombre in hojas, ('no está la hoja', nombre)

    for nombre, ruta in hojas.items():
        xml = files[ruta].decode('utf-8')
        h = Hoja(xml)
        ingresos = set(celdas(INGRESOS.get(nombre, [])))
        # Una celda de ingreso tiene que ser la primera de su celda combinada (las tapadas no se pueden llenar).
        for m in re.finditer(r'<mergeCell\b[^>]*\bref="([^"]+)"', xml):
            tapadas = set(celdas([m.group(1)])[1:]) & ingresos
            assert not tapadas, (nombre, 'celda de ingreso tapada por', m.group(1), tapadas)
        vaciar = set(celdas(VACIAR.get(nombre, [])))
        formulas = FORMULAS.get(nombre, {})
        formatos = {ref: f for f, rs in FORMATOS.get(nombre, {}).items() for ref in celdas(rs)}
        assert not set(formatos) - ingresos, (nombre, 'formato en celdas que no son de ingreso', set(formatos) - ingresos)

        for ref, f in AUXILIARES.get(nombre, {}).items():
            c = h.celda(ref, crear=True)
            assert c[1] is None, ('la celda auxiliar ya tiene algo', ref)
            c[1] = f'<f>{escapar(f)}</f>'
            cuenta['auxiliares'] += 1
        for ref in [*ingresos, *formulas]:
            h.celda(ref, crear=True)

        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{col_letras(col)}{n}'
                tiene_f = dentro is not None and '<f' in dentro
                assert not (tiene_f and ref in ingresos), (nombre, 'celda de ingreso con fórmula', ref)
                if ref in formulas:
                    assert tiene_f or (nombre, ref) in AGREGADAS, (nombre, ref, 'no tenía fórmula')
                    a, dentro = sin_tipo(a), f'<f>{escapar(formulas[ref][0])}</f>'
                    cuenta['formulas'] += 1
                elif ref in vaciar:
                    a, dentro = sin_tipo(a), None
                    cuenta['vaciadas'] += 1
                elif tiene_f and col < 16384:
                    # i) sin valor en caché (salvo errores: línea de base de «errores de fábrica»)
                    if re.search(r'\bt="e"', a):
                        cuenta['errores_cache'] += 1
                    elif re.search(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', dentro, re.S):
                        dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
                        a = sin_tipo(a)
                        cuenta['cache'] += 1
                s = estilo_de(a)
                libre = ref in ingresos
                if estilos.bloqueado(s) == libre:
                    s = estilos.con_bloqueo(s, not libre)
                    a = con_estilo(a, s)
                    cuenta['ingresos' if libre else 'bloqueadas'] += 1
                if ref in formatos:
                    a = con_estilo(a, estilos.con_formato(s, formatos[ref]))
                    cuenta['formatos'] += 1
                c[0], c[1] = a, dentro
            # filas con estilo propio desbloqueado
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')

        nuevo = listas(h.xml(), LISTAS.get(nombre, {}), ingresos, cuenta)
        nuevo = bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = proteger(nuevo)
        if nombre == EVAL:
            # 4.5: el resaltado buscaba un texto que la fórmula ya no escribe.
            assert nuevo.count('SUPERA EL COSTO REFERENCIAL') == 3
            nuevo = nuevo.replace('SUPERA EL COSTO REFERENCIAL', 'SUPERA EL COSTO PERCAPITA MÁXIMO')
        # una fórmula compartida no puede quedar sin su celda maestra
        maestras = {re.search(r'\bsi="(\d+)"', t).group(1) for t in re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo) if ' ref="' in t}
        huerfanas = {re.search(r'\bsi="(\d+)"', t).group(1) for t in re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo)} - maestras
        assert not huerfanas, (nombre, 'fórmulas compartidas sin maestra', huerfanas)
        nuevo = re.sub(r'\s+macro="[^"]*"', '', nuevo)
        nuevo = re.sub(r'\s+tabSelected="[01]"', '', nuevo)
        if nombre == P:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')

    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')

    # f) Macros fuera: vbaProject.bin, su relación y su tipo; el libro pasa a ser .xlsx.
    quitados = [n for n in files if re.search(r'vbaProject|vbaData|xl/customUI|customUI/', n)]
    for n in quitados:
        del files[n]
    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    files['xl/_rels/workbook.xml.rels'] = re.sub(r'<Relationship\b[^>]*vbaProject[^>]*/>', '', rels).encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    ct = re.sub(r'<Override\b[^>]*vbaProject[^>]*/>', '', ct)
    ct = re.sub(r'<Default\b[^>]*Extension="bin"[^>]*vbaProject[^>]*/>', '', ct)
    ct = ct.replace('application/vnd.ms-excel.sheet.macroEnabled.main+xml', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml')
    files['[Content_Types].xml'] = ct.encode('utf-8')
    macros = 0
    for n in list(files):
        if n.startswith('xl/drawings/') and n.endswith('.xml'):
            s = files[n].decode('utf-8')
            macros += len(re.findall(r'\smacro="[^"]+"', s))
            files[n] = re.sub(r'\s+macro="[^"]*"', ' macro=""', s).encode('utf-8')

    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+activeTab="\d+"|\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<workbookView\b', f'<workbookView activeTab="{list(hojas).index(P)}"', wb, count=1)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    escribir(salida, files, fechas)
    total = sum(len(celdas(r)) for r in INGRESOS.values())
    print(f'b) ceros de fábrica vaciados {cuenta["vaciadas"]}')
    print(f'c) celdas de ingreso {total} en {len(INGRESOS)} hojas (estaban bloqueadas {cuenta["ingresos"]}); celdas que no se llenan y '
          f'estaban desbloqueadas {cuenta["bloqueadas"]}; estilos de columna bloqueados {cuenta["estilos_columna"]}; hojas protegidas {len(hojas)}')
    print(f'd) celdas con lista {cuenta["listas"]}; validaciones rotas quitadas {cuenta["listas_rotas"]}; celdas con lista repuesta o alineada {cuenta["listas_repuestas"]}')
    print(f'e) celdas con formato cambiado {cuenta["formatos"]}')
    print(f'f) partes de macros {quitados}; llamadas a macros {macros}')
    print(f'g) fórmulas corregidas {cuenta["formulas"]}')
    print(f'h) celdas auxiliares {cuenta["auxiliares"]}')
    print(f'i) fórmulas sin valor en caché {cuenta["cache"]} (errores en caché conservados {cuenta["errores_cache"]})')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


def escribir(salida, files, fechas):
    # Las propiedades del archivo y la carpeta de guardado traen nombres de personas.
    sys.path.insert(0, os.path.dirname(AQUI))
    from quitar_nombres import limpiar_partes
    files.update(limpiar_partes(files, 'MVCS'))
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for n, data in files.items():
            zi = zipfile.ZipInfo(n, date_time=fechas.get(n, (2026, 1, 1, 0, 0, 0)))
            zi.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(zi, data)


def recalcular(salida, url):
    """j) Valores en caché de la ficha en blanco: los calcula Collabora y se copian a las fórmulas de la base."""
    import urllib.request
    import uuid

    with open(salida, 'rb') as fh:
        datos = fh.read()
    borde = uuid.uuid4().hex
    cuerpo = (
        f'--{borde}\r\nContent-Disposition: form-data; name="data"; filename="base.xlsx"\r\n'
        'Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\r\n\r\n'
    ).encode() + datos + f'\r\n--{borde}--\r\n'.encode()
    req = urllib.request.Request(url.rstrip('/') + '/cool/convert-to/xlsx', data=cuerpo, headers={'Content-Type': f'multipart/form-data; boundary={borde}'})
    with urllib.request.urlopen(req, timeout=600) as r:
        recalculado = r.read()
    with zipfile.ZipFile(io.BytesIO(recalculado)) as z:
        conv = {n: z.read(n) for n in z.namelist() if n.startswith('xl/worksheets/') or n in ('xl/workbook.xml', 'xl/_rels/workbook.xml.rels', 'xl/sharedStrings.xml')}
    with zipfile.ZipFile(salida) as z:
        files = {n: z.read(n) for n in z.namelist()}
        fechas = {i.filename: i.date_time for i in z.infolist()}
    textos = []
    for si in re.finditer(r'<si>(.*?)</si>|<si/>', conv.get('xl/sharedStrings.xml', b'').decode('utf-8'), re.S):
        textos.append(''.join(re.findall(r'<t\b[^>]*>(.*?)</t>', si.group(1) or '', re.S)))  # ya escapado
    hojas_conv = hojas_del_libro(conv)
    puestos = errores = 0
    errores_por_hoja = {}
    for nombre, ruta in hojas_del_libro(files).items():
        if nombre not in hojas_conv:
            continue
        valores = {}
        for mc in CELDA.finditer(conv[hojas_conv[nombre]].decode('utf-8')):
            a, dentro = mc.group(1), mc.group(3) or ''
            v = re.search(r'<v\b[^>]*>(.*?)</v>', dentro, re.S)
            if not v or v.group(1) == '':
                continue
            t = (re.search(r'\bt="([^"]*)"', a) or [None, 'n'])[1]
            valores[re.search(r'\br="([A-Z]+\d+)"', a).group(1)] = ('str', textos[int(v.group(1))]) if t == 's' else (t, v.group(1))

        def con_cache(mc):
            nonlocal puestos, errores
            a, dentro = mc.group(1), mc.group(3) or ''
            if '<f' not in dentro:
                return mc.group(0)
            ref = re.search(r'\br="([A-Z]+\d+)"', a).group(1)
            dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
            a = sin_tipo(a)
            if ref not in valores:
                return f'<c{a}>{dentro}</c>'
            t, v = valores[ref]
            if t == 'str' and v == '':
                return f'<c{a}>{dentro}</c>'
            puestos += 1
            if t == 'e':
                errores += 1
                errores_por_hoja.setdefault(nombre, []).append(f'{ref}={v}')
            return f'<c{a}{"" if t == "n" else f' t="{t}"'}>{dentro}<v>{v}</v></c>'

        xml = files[ruta].decode('utf-8')
        nuevo = CELDA.sub(con_cache, xml)
        if nuevo != xml:
            files[ruta] = nuevo.encode('utf-8')
    escribir(salida, files, fechas)
    print(f'j) valores en caché de la ficha en blanco (Collabora): {puestos} fórmulas, {errores} con error de fábrica')
    for nombre, lista in errores_por_hoja.items():
        print(f'   {nombre}: {len(lista)} → {", ".join(lista[:12])}{" …" if len(lista) > 12 else ""}')
    print(f'{salida}: {os.path.getsize(salida):,} bytes')


if __name__ == '__main__':
    argv = sys.argv[1:]
    collabora = None
    if '--collabora' in argv:
        i = argv.index('--collabora')
        collabora = argv[i + 1]
        del argv[i:i + 2]
    sys.stdout.reconfigure(encoding='utf-8')
    salida = argv[1] if len(argv) > 1 else SALIDA
    preparar(argv[0] if argv else FUENTE, salida)
    if collabora:
        recalcular(salida, collabora)
