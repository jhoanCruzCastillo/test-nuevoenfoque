"""Arma la ficha en blanco (base.xlsx) de la Ficha Técnica Estándar para la Formulación y Evaluación de
Proyectos del Servicio de Saneamiento Urbano (MVCS, abril de 2026; Oficio N° 47-2026/VIVIENDA-SG-OGPP-OI e
Informe Técnico N° 170-2026-VIVIENDA/SG-OGPP-OI) a partir del formato oficial (.xlsm).

El formato oficial no se puede usar tal cual en la plataforma:
  - trae un vínculo a un libro externo («…urbano con caso.xlsm») del que cuelgan dos listas rotas (#REF!) y
    otras dos listas rotas dentro del propio libro; varias listas están corridas de fila o de columna;
  - muchas celdas que no se llenan están desbloqueadas (fondo de «Aspectos Generales», tablas de proyección
    de la demanda, flujos de O&M, los rubros de 4.3 que vienen por fórmula) y la hoja «Flujo de Costos…» no
    está protegida;
  - tiene macros (VBA) que solo navegan entre hojas; ninguna calcula datos;
  - trae fórmulas que no calculan lo que el instructivo pide (ver FORMULAS).

Este script edita el XML dentro del zip (nunca guarda con openpyxl: perdería formatos condicionales y
validaciones extendidas) y deja:
  a) sin vínculo externo, sin nombres rotos ni calcChain (conocimiento/herramientas/limpiar_libro.py);
  b) sin los dos ceros cargados de fábrica en celdas de ingreso (VACIAR);
  c) con las celdas de ingreso desbloqueadas y todo lo demás bloqueado, y TODAS las hojas protegidas sin
     contraseña (la plataforma pone la suya al subir el libro): así la ficha marca qué se llena (INGRESOS);
  d) con las listas desplegables como validaciones corrientes (el formato las guarda como extensión x14):
     las rotas se reponen con la lista de sus filas vecinas y las corridas se alinean (LISTAS);
  e) con formato de porcentaje, de fecha, de dos decimales o de texto donde hace falta (FORMATOS);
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
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'mvcs', '1_FORMATO_FTE_SANEAMIENTO_URBANO_MVCS.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')
LIMPIAR = os.path.join(CONOCIMIENTO, 'herramientas', 'limpiar_libro.py')

P = 'Aspectos Generales'
AREA = 'Área de Estudio e Influencia'
UPAP = 'UP Agua Potable'
UPAS = 'UP Alcantarillado - Tratamiento'
PELI = 'Exp UP a peligros'
GEST = 'Diagnóstico de Gestión Operativ'
POBL = 'Diagnóstico de la Población'
DEMA = 'Estimación de la Demanda'
OFER = 'Estimación de la Oferta'
ALTE = 'Alternativa Técnica'
INVE = 'Costos de inversión'
OYM = 'Costos de O&M'
BENE = 'Beneficio social'
PSOC = 'Costos a precios sociales'
EVAL = 'Evaluación social'
SOST = 'Sostenibilidad'
MML = 'Matriz ML'


def filas(cols, *tramos):
    """filas('A B', (1, 3), (7, 9)) → A1:A3 B1:B3 A7:A9 B7:B9"""
    return [f'{c}{a}:{c}{b}' for a, b in tramos for c in cols.split()]


# Rubros de O&M con fila de ingreso (3.7.1 y 3.7.2).
OYM_AGUA = [(13, 19), (23, 28), (30, 35)]
OYM_SANEA = [(100, 106), (109, 114), (116, 121)]
OYM_UBS = [(128, 134), (136, 141)]
# Rubros a precios sociales: 4.2.1 (inversión) y 4.3 (O&M). La primera fila de cada tramo de 4.3 son los
# bienes transables y la última, el combustible: los demás montos vienen de 3.7 por fórmula.
SOC_INV = [(12, 17), (20, 25), (28, 33), (36, 41), (44, 49)]
SOC_OYM = [(75, 80), (84, 89), (91, 96), (162, 167), (170, 175), (177, 182), (189, 194), (196, 201)]
# Filas de los cronogramas físico (3.6.3) y financiero (3.6.4).
SUELTAS_F = [(146, 147), (149, 150), (152, 152), (154, 154)]
FISICO = [(95, 114), (115, 124), (125, 134), (135, 137), (139, 143), *SUELTAS_F]
FECHAS_F = [(95, 95), (115, 115), (125, 125), (135, 135), (139, 139), *SUELTAS_F]
FECHAS_FIN = [(160, 179), (181, 190), (192, 201), (203, 205), (214, 215), (217, 218), (220, 220), (222, 222)]

# c) Celdas de ingreso (desbloqueadas). En una celda combinada basta su primera celda. Todo lo demás de
#    TODAS las hojas queda bloqueado y las hojas, protegidas. No se ofrecen:
#    - 3.6.1 filas 32 y 33: el formato tiene 22 filas para agua potable, pero los cronogramas 3.6.3 y 3.6.4
#      solo siguen las 20 primeras (12 a 31): lo que se ponga en la 21 y la 22 nunca entra al cronograma y el
#      total financiero queda en «Diferente a la meta»;
#    - 2.2.6 fila 15: es un sexto peligro, pero 2.1.5 solo tiene cinco filas;
#    - 3.3.1 fila 21 y 3.3.2 fila 32: filas sin rótulo que ninguna fórmula usa.
INGRESOS = {
    P: ['I9:I13', 'I16:I19', 'C28', 'C32:C35', 'I32:I35', 'N32:N35', *filas('D G K N R', (39, 42)), 'C45'],
    AREA: ['AF13', 'AF22', 'C28', *filas('N Q U W Z AD', (34, 37)), *filas('C I K L M O Q T W X AB', (42, 45)), 'O48',
           *filas('C G H L O S T', (54, 58))],
    UPAP: [*filas('E L T W X Z AF AJ AM', (11, 22)), *filas('E L N Q AC', (29, 35)),
           *filas('C H I K L M N O P Q R T W Y AA AC', (42, 61), (65, 84), (88, 109))],
    UPAS: [*filas('C E F G H I J K L M', (11, 16)), *filas('C E F G H I J K L M N O P Q R', (22, 30), (32, 39)),
           *filas('C D E F G H I J K L M N O P', (46, 50)), *filas('C E F G H I J K L', (55, 59)),
           *filas('C F G H I J K L M N O P', (65, 70), (72, 78)), *filas('C F G H I', (83, 86)),
           *filas('C F G H I J K', (92, 94))],
    PELI: [*filas('G I K M', (10, 14)), *filas('I K M O Q S', (23, 31))],
    GEST: [*filas('C E F G H I J K L M N O P R', (12, 17)), *filas('E G', (22, 27)),
           *filas('C F G I J K', (35, 50), (56, 65), (71, 77), (83, 88))],
    POBL: ['M11', 'M14:M22', 'K18', 'K21', 'K22', *filas('G I K M', (27, 30)), 'K38:K40', *filas('H J L N', (46, 49)),
           *filas('L R', (58, 61), (68, 71)), *filas('C G J P T', (76, 82)), 'F87', *filas('F J N R V', (92, 92), (95, 99)),
           'F101', 'F107', *filas('F J N R V', (111, 111), (113, 117)), 'F119', *filas('D G L', (125, 134)), 'C139',
           'P146', 'P147', 'L149', 'P149', 'P153', 'P155'],
    DEMA: ['F8', 'J8', 'J23', 'H24:H36', 'J24:J36', 'R16:R25', 'T16', 'T18', 'T20', 'T22', 'T24',
           'Z17', 'Z18', 'Z20', 'Z21', 'Z23', 'Z24', 'Z26', 'Z27', 'Z29', 'Z30'],
    OFER: filas('H J', (11, 20), (27, 31), (36, 36)),
    ALTE: ['G10:G21', 'N10', 'N13', 'N16', 'N19', *filas('C E G I J K L M O', (27, 44), (50, 58), (64, 74), (80, 94)),
           *filas('C E G I J', (99, 103))],
    INVE: ['M9', 'N9', 'P9', *filas('D E F G H', (12, 31), (35, 44), (46, 55), (57, 59), (61, 65)),
           *filas('J K', (11, 11), (34, 34), (45, 45), (56, 56)),
           *filas('F G H', (69, 70), (72, 73), (75, 75), (77, 77)), 'Q80', 'I93',
           *filas('I J K L M N O P', *FISICO), *filas('G H', *FECHAS_F, *FECHAS_FIN), 'G207'],
    OYM: [*filas('E F G I L M N', *OYM_AGUA, *OYM_SANEA), *filas('E F H I L M N', *OYM_UBS), 'F43', 'J143', 'O143'],
    BENE: ['H12', 'J29:J32', 'S28:S30', 'H40', 'I45', 'I49', 'I52', 'F79', 'M89:M108'],
    PSOC: [*filas('G J', *SOC_INV), 'J52:J55', *filas('G N', *SOC_OYM), 'H104',
           *[f'{c}{r}' for a, b in SOC_OYM for r in (a, b) for c in 'EM']],
    EVAL: ['Q13', 'K46', *[f'{c}{r}' for r in (77, 79, 81, 83, 85) for c in 'JL']],
    SOST: ['I13', 'E15:E34', 'C46', 'C47', 'H52:H56', 'O52:O56', *filas('C F I K L', (60, 63)), 'E68:E70', 'I68',
           *filas('E I N', (72, 74))],
    MML: ['J9:J15', *filas('D J', (16, 35)), 'C39'],
}

# b) Ceros de fábrica en celdas de ingreso: el bien transable de los intangibles y un factor de corrección.
VACIAR = {PSOC: ['G44', 'N162']}


# g) Fórmulas corregidas: celda → (fórmula, motivo y sustento).
def cronograma():
    motivo = ('3.6.4: los dos primeros periodos de las filas 3 a 20 de agua potable toman el costo y la meta de dos '
              'filas más abajo (Q16 y G16 en la fila del componente 14); deben tomar los de su propia fila, como las '
              'filas 160 y 161 y como los periodos 3 a 8 de la misma tabla')
    return {f'{c}{r}': (f'IFERROR($Q{r - 148}/$G{r - 148}*{c}{r - 65},"")', motivo) for r in range(162, 180) for c in 'IJ'}


def no_transables(celda, col, otras, falta, rotulo):
    suma = '+'.join(f"'{OYM}'!{col}{r}" for r in [*otras, falta])
    motivo = (f"4.3.2: el total de bienes no transables dejaba fuera «{rotulo}» ('{OYM}'!{col}{falta}), que sí está en el "
              'costo a precios de mercado de 3.7.2; en agua potable (E76, E85, E92) y en el mantenimiento periódico de las '
              'UBS (E197) se suman todos los rubros, y el O&M incremental del ejemplo del instructivo (S/ 3,587.95) solo se '
              'reproduce incluyéndolos')
    return {celda: (f'IFERROR({suma},"")', motivo)}


FORMULAS = {
    INVE: {
        **cronograma(),
        'O45': ('SUM(O46:O55)', '3.6.1: el subtotal de tratamiento de aguas residuales sumaba solo 3 de las 10 filas '
                '(O46:O48); las columnas vecinas (N45, P45 y Q45) suman de la 46 a la 55'),
    },
    PSOC: {
        **no_transables('E163', 'J', (103, 104, 105), 106, 'Sub contratos y/o servicios'),
        **no_transables('M163', 'O', (103, 104, 105), 106, 'Sub contratos y/o servicios'),
        **no_transables('E171', 'J', (112, 113), 114, 'Equipos'),
        **no_transables('M171', 'O', (112, 113), 114, 'Equipos'),
        **no_transables('E178', 'J', (119, 120), 121, 'Equipos'),
        **no_transables('M178', 'O', (119, 120), 121, 'Equipos'),
        **no_transables('E190', 'J', (131, 132, 133), 134, 'Sub contratos y/o servicios'),
        **no_transables('M190', 'O', (131, 132, 133), 134, 'Sub contratos y/o servicios'),
    },
    EVAL: {f'E{r}': (f"'{DEMA}'!E{r + 25}", '4.4.2: la población total estaba corrida un año (el año 0 tomaba la fila '
                     '«BASE» de la demanda y el año 1, la del año 0), mientras la cobertura es la del año que corresponde. En '
                     'el ejemplo del instructivo la población del año 1 es la del año 1 de la demanda (10,607) y el promedio, '
                     'el de los años 1 a 20 (12,150.24)') for r in range(47, 68)},
}

# d) Listas desplegables: rango → fórmula (None = sin lista). Las demás conservan la del formato.
SI_NO = "'Datos 2'!$D$4:$D$5"
ESTADO = "'Datos 2'!$E$4:$E$6"
UM_FISICA, UM_DIMENSION = 'Hoja1!$F$3:$F$7', 'Hoja1!$F$3:$F$8'
MARCA = '"X"'
LISTAS = {
    AREA: {'T42:T45': "'Datos 1'!$J$4:$J$8"},  # uso actual: el formato solo la trae en la última fila
    UPAP: {'Q88:Q109': '"Bueno,Malo,Regular"',  # estaba en la columna P (antigüedad, que es un número)
           'P88:P109': None,
           'C88:C109': 'Hoja1!$A$8:$A$24'},  # la misma lista de activos que las otras dos UP
    # Listas rotas (#REF!): se reponen con la de sus filas vecinas.
    UPAS: {'I11': SI_NO, 'J11': ESTADO, 'E22:E25': 'Hoja1!$F$3:$F$6', 'G22:G25': UM_DIMENSION, 'J22:K25': SI_NO,
           'M22:M25': SI_NO, 'N22:N25': ESTADO, 'O22:O25': SI_NO, 'C46': "'Datos 2'!$C$28:$C$31",
           'D46': "'Datos 2'!$D$12:$D$26", 'I46:J46': SI_NO, 'L46': SI_NO, 'M46': ESTADO, 'F65:F66': UM_FISICA,
           'H65:H66': UM_DIMENSION, 'K65:K66': SI_NO, 'L65:L66': ESTADO, 'M65:M66': SI_NO,
           'H55:I55': SI_NO,  # cumple LMP y ECA: la lista empezaba en la segunda fila
           'F84:F86': None},  # nivel freático de las UBS es un dato en metros (la primera fila no tenía lista)
    PELI: {'G10:G14': MARCA, 'I10:I14': MARCA, 'K10:K14': MARCA},
    # Frecuencia: la del formato incluía el título de la lista, e I71 no tenía.
    GEST: {f'I{a}:I{b}': "'Datos 2'!$G$4:$G$9" for a, b in [(35, 50), (56, 65), (71, 77), (83, 88)]},
    POBL: {'M27:M30': 'Hoja1!$F$11:$F$13'},  # M28:M30 rotas (#REF!)
    INVE: {'E35:E44': 'Hoja1!$B$3:$B$9'},  # el formato la dejaba en la fila 42
    SOST: {'H52:H56': MARCA, 'O52:O56': MARCA},
}

# e) Formatos de celda (numFmtId: 2 = 0.00; 4 = #,##0.00; 10 = 0.00 %; 14 = fecha corta; 49 = texto).
FORMATOS = {
    P: {49: ['R39:R42']},  # ubigeo: conserva el cero inicial
    AREA: {14: ['I42:I45'], 2: ['K42:L45']},  # caudales en l/s: el formato los mostraba sin decimales
    UPAP: {49: ['T11:T22']},  # código de la UP
    UPAS: {2: ['F46:G50']},  # l/s: se mostraban sin decimales
    GEST: {10: ['H12:H17'], 14: filas('J', (35, 50), (56, 65), (71, 77), (83, 88))},
    POBL: {10: ['K18']},  # la demanda la usa como fracción (1 + tasa × años)
    DEMA: {10: ['J23', 'H24:H26', 'J24:J26']},
    INVE: {10: ['M9', 'N9', 'P9'], 14: [*filas('G H', *FECHAS_F, *FECHAS_FIN), 'G207']},
    OYM: {4: ['L17:L19']},
    EVAL: {10: ['J83', 'L83']},
    SOST: {10: ['I13']},
}


# h) Celdas auxiliares (columna XFD) para las reglas de plantilla.json → revision.
def menos(a, b):
    return f'IF(AND(ISNUMBER({a}),ISNUMBER({b})),ROUND({a}-{b},4),"")'


SIST = {32: 'SISTEMA DE AGUA POTABLE', 33: 'SISTEMA DE ALCANTARILLADO SANITARIO', 34: 'SISTEMA DE TRATAMIENTO DE AGUAS RESIDUALES',
        35: 'SISTEMA DE SANEAMIENTO BÁSICO'}
AUXILIARES = {
    P: {  # 1.3: qué sistemas interviene el proyecto (1 = sí), para pedir solo sus partes
        **{f'XFD{r}': f'IF(COUNTIF($N$32:$N$35,"{s}")>0,1,0)' for r, s in SIST.items()},
        'XFD36': 'IF(XFD33+XFD34>0,1,0)',  # alcantarillado o tratamiento
        'XFD37': 'IF(XFD33+XFD34+XFD35>0,1,0)',  # algún sistema de saneamiento
        # y cuáles ya existen (su naturaleza no es CREACIÓN): solo esos tienen diagnóstico de la UP
        **{f'XFD{r + 6}': f'IF(COUNTIF($N$32:$N$35,"{s}")>COUNTIFS($N$32:$N$35,"{s}",$C$32:$C$35,"CREACIÓN"),1,0)' for r, s in SIST.items()},
    },
    POBL: {f'XFD{r}': menos(f'P{r}', f'N{r}') for r in (146, 147, 149, 153, 155)},  # contribución (d) − brecha (c)
    DEMA: {
        **{f'XFD{r}': menos(f'J{r}', f'H{r}') for r in (23, 24, 25, 29)},  # con proyecto − sin proyecto
        'XFD26': menos('H26', 'J26'),  # pérdidas: sin − con
        'XFD27': 'IF(OR(ISNUMBER(J24),ISNUMBER(J25)),ROUND(N(J24)+N(J25),4),"")',  # alcantarillado + UBS
        'XFD33': 'IF(AND(N(H16)>=10000,ISNUMBER(J23),N(J33)<=0),1,0)',  # sin volumen contra incendio
    },
    OFER: {f'XFD{r}': menos(f'J{r}', f'H{r}') for r in [*range(11, 21), *range(27, 32), 36]},
    INVE: {'XFD9': f"IF(AND('{SOST}'!$H$52<>\"\",COUNTA('{SOST}'!$H$53:$H$56)=0,N($N$9)+N($P$9)>0),1,0)"},
    PSOC: {
        **{f'XFD{g}': f"IF(AND(N(G{g})>0,N('{INVE}'!$Q${q})>0),ROUND(G{g}-'{INVE}'!$Q${q},2),\"\")"
           for g, q in ((11, 11), (19, 34), (27, 45), (35, 56), (43, 60))},
        'XFD98': f"IF(N(E98)>0,ROUND(E98-'{OYM}'!$J$37,2),\"\")",
        'XFD99': f"IF(N(M98)>0,ROUND(M98-'{OYM}'!$O$37,2),\"\")",
        'XFD183': f"IF(N(E183)>0,ROUND(E183-'{OYM}'!$J$122,2),\"\")",
        'XFD184': f"IF(N(M183)>0,ROUND(M183-'{OYM}'!$O$122,2),\"\")",
        'XFD188': f"IF(N(E188)+N(E195)>0,ROUND(E188+E195-'{OYM}'!$J$127-'{OYM}'!$J$135,2),\"\")",
    },
    EVAL: {f'XFD{r}': f'IF(AND(ISNUMBER(H{r}),ISNUMBER(M{r})),ROUND(MAX(0,H{r}-M{r}),2),"")' for r in (93, 94, 95)},
    SOST: {
        # tarifa media (solo O&M) × consumo doméstico mensual ÷ ingreso familiar mensual
        'XFD40': f"IF(AND(ISNUMBER($L$40),N('{DEMA}'!$Z$17)>0,N('{POBL}'!$K$17)>0),ROUND($L$40*'{DEMA}'!$Z$17/'{POBL}'!$K$17,4),\"\")",
    },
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
                    assert tiene_f, (nombre, ref, 'no tenía fórmula')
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
            assert nuevo.count('SUPERA EL COSTO REFERENCIAL') == 1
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
