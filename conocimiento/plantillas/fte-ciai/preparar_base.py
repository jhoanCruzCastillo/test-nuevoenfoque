"""Arma la ficha en blanco (base.xlsx) de la Ficha Técnica Estándar para mejoramiento, ampliación y/o recuperación
de los servicios de cuidado diurno en Centros Infantiles de Atención Integral (CIAI) del Programa Nacional Cuna Más
(MIDIS, agosto de 2024; Informe de Trabajo N° D000064-2024-MIDIS-OPI-JRG y Oficio N° 0318-2024-EF/63.03) a partir
de la plantilla electrónica oficial (.xlsx, sin macros).

El formato oficial no se puede usar tal cual en la plataforma:
  - trae datos de un proyecto de ejemplo en celdas de ingreso («Población del distrito de San Sebastián…»);
  - tiene filas de ingreso ocultas (acciones de infraestructura, muro de contención, medidas de riesgo de la
    alternativa 1): quien las necesita no las ve;
  - sus listas dependen de otras celdas con INDIRECT, y varias ofrecen opciones de otra pregunta o filas vacías;
  - trae fórmulas que no calculan lo que el instructivo pide (ver FORMULAS): la evaluación social de la alternativa 3
    lee los costos una fila más arriba y la de la alternativa 1 suma los costos sin proyecto en vez de restarlos.

Este script edita el XML dentro del zip (nunca guarda con openpyxl: perdería formatos condicionales y
validaciones extendidas) y deja:
  a) sin vínculos externos, sin nombres rotos ni calcChain (conocimiento/herramientas/limpiar_libro.py);
  b) sin valores cargados de fábrica en celdas de ingreso (VACIAR) y con los errores de tipeo de los rótulos
     corregidos (TEXTOS);
  c) con las celdas de ingreso desbloqueadas y todo lo demás bloqueado, y TODAS las hojas protegidas sin
     contraseña (la plataforma pone la suya al subir el libro): así la ficha marca qué se llena (INGRESOS);
  d) con las listas desplegables como validaciones corrientes (LISTAS);
  e) con formato de porcentaje, de fecha, de número o de texto donde hace falta (FORMATOS);
  f) con las filas de ingreso ocultas a la vista (MOSTRAR) y las celdas de una misma casilla, combinadas (COMBINAR);
  g) con las fórmulas corregidas de FORMULAS (cada una con su motivo y su sustento);
  h) con celdas auxiliares en la columna XFD (fuera de lo que se ve) para las reglas de la revisión
     (AUXILIARES);
  i) sin valores en caché (fullCalcOnLoad) salvo los errores; con --collabora, con los valores que calcula
     Collabora para la ficha EN BLANCO (línea de base de lo que muestra el formato de fábrica).

Uso:
  python -I preparar_base.py [FORMATO_OFICIAL.xlsx] [SALIDA.xlsx] [--collabora http://localhost:9980]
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
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'midis', '1_FORMATO_FTE_CIAI_MIDIS.xlsx')
SALIDA = os.path.join(AQUI, 'base.xlsx')
LIMPIAR = os.path.join(CONOCIMIENTO, 'herramientas', 'limpiar_libro.py')

P = 'Datos Generales'
TERR = 'Territorio'
UP = 'Unidad Productora'
INVO = 'Involucrados'
PROB = 'Problema-Objetivo'
HORI = 'Horizonte'
BREC = 'Brecha'
TECN = 'Análisis Técnico'
COSTOS = {n: f'CostosAlt{n}' for n in (1, 2, 3)}
SOCIAL = {n: f'Evaluación Social Alt{n}' for n in (1, 2, 3)}
SOST = 'Sostenibilidad'
GEST = 'Gestión'
AMBI = 'Impacto ambiental'
MML = 'Marco Lógico'
CONC = 'Conclusiones'
ANEX = 'Anexos'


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


def filas(cols, *tramos):
    """filas('A B', (1, 3), (7, 9)) → A1:A3 B1:B3 A7:A9 B7:B9"""
    return [f'{c}{a}:{c}{b}' for a, b in tramos for c in cols.split()]


TRIMESTRES = 'I J K L M N O P'  # 9.04: ocho trimestres
FINANCIERO = [135, 137, 139, 141, 143]  # componentes 1 a 4 y medidas de riesgo
ACTIVIDADES = [(10, 18), (20, 28), (30, 38)]  # 12.01: expediente, supervisión y ejecución
PERSONAL = [(95, 100), (102, 104)]  # 3.07: actores comunales y equipo técnico (la fila 101 es un título)
PERSONAL_C = [(105, 110), (112, 114)]  # 9.03: los mismos
ANIOS = 'F G H I J K L M N O'  # 9.02: diez años

# c) Celdas de ingreso (desbloqueadas). En una celda combinada basta su primera celda. Todo lo demás de
#    TODAS las hojas queda bloqueado y las hojas, protegidas. No se ofrecen (el formato las trae desbloqueadas):
#    - los títulos «Equipo técnico…» y «Servicios» de 3.07 y 9.03 (UP F101:G101; costos N104, N111, N115, N116);
#    - 6.01 I21, I23 (fórmulas) e I25 (diez años de funcionamiento, fijos según el instructivo).
#    B28 y B32 de Territorio son los recuadros de los mapas: quedan libres para pegar la imagen.
INGRESOS = {
    P: ['H8', 'H10', 'H12', 'H14', 'H18', 'H20', 'H22', 'H24', 'B44', 'R53', 'T53', 'M55'],
    TERR: [*filas('C S', (7, 11), (18, 22)), 'B28', 'B32', 'G33', 'B42', 'E42', 'I42', 'L42', 'O42', 'E43', 'B47', 'B49', 'B51',
           *filas('H L O', (55, 58)), *filas('G H O P', (66, 81))],
    UP: ['C9', 'D14', 'C20', 'L20', 'N20', 'I28:I31', *filas('G I J', (41, 51)), 'I60', 'I62', 'I64', 'I66', 'I68', 'I70', 'I74', 'I76', 'I78',
         'G83', 'G85', *filas('F G', *PERSONAL, (111, 115)), 'I94', 'I110', 'F121:J121', *filas('G H I', (128, 143))],
    INVO: ['I8:I13', 'J8', *filas('G H J', (22, 31)), *filas('B D E H K N', (38, 44))],
    PROB: ['B12', 'B15', 'F12:F15', 'J12:J15', 'J19', 'J22', 'G40:G47'],
    HORI: ['K8', 'I10', 'K10', 'I12', 'K12', 'I14', 'K14', 'I16', 'K16', 'I18'],
    BREC: ['B39', 'G39', 'H39:H42', 'J39:J42', 'N39'],
    TECN: [*filas('G N', (25, 25), (27, 27), (29, 29), (31, 31)), 'G37', 'G39', 'G64', 'L56:L68', 'M56:M68', 'G76:G91', 'H98:H100',
           *filas('B L N', (110, 118)), 'M118', 'B124', 'L124', *filas('B L', (131, 132)), 'B138', 'L138'],
    **{h: ['N11:N19', 'M25', 'M32', 'M33', 'M40', *filas('J L M N', (47, 62)), 'E70:E74', *filas(f'B D E {ANIOS}', (86, 93)),
           *filas('N O', *PERSONAL_C, (117, 121)), *[f'I{r}:P{r}' for r in FINANCIERO], 'D148:K152', 'L156'] for h in COSTOS.values()},
    SOST: ['G8:G10', 'M8:M10', *filas('J K', (17, 24))],
    GEST: [*filas('B F G H J K L M N O P Q', *ACTIVIDADES), 'B44', 'G51:G54', 'H51:H54', 'B64'],
    AMBI: filas('B F I', (9, 11), (13, 15)),
    MML: ['H9', 'H11'],
    CONC: ['B6'],
    ANEX: ['P7:P14'],
}

# b) Valores de fábrica que se vacían. J8 trae la población de un distrito de ejemplo; B44, una modalidad ya elegida;
#    R53, la fecha de hoy. En las alternativas 2 y 3, las filas 166, 168 y 170 son títulos con fórmulas que dividen
#    entre celdas vacías. Las de Listas solo servían a las listas encadenadas, que aquí se reemplazan.
VACIAR = {P: ['R53'], INVO: ['J8'], GEST: ['B44'], 'Listas': ['D44', 'D48', 'D51', 'C48:C51'],
          **{COSTOS[n]: [f'K{r}:R{r}' for r in (166, 168, 170)] for n in (2, 3)}}

# b) Errores de tipeo de los rótulos (tabla de textos del libro).
# El rótulo de la plaza trae un salto de línea y Collabora no lo encuentra al buscarlo (8.03 se quedaba sin su área mínima).
TEXTOS = {'Cuidado Diuirno': 'Cuidado Diurno', 'Energía eléctirca': 'Energía eléctrica',
          'PLAZA DE USOS MULTIPLES/COMEDOR\r\n(': 'PLAZA DE USOS MULTIPLES/COMEDOR ('}

# f) Filas de ingreso que el formato trae ocultas, y celdas de una misma casilla que quedaron sin combinar (las otras
#    alternativas o las otras filas del mismo cuadro sí lo están).
MOSTRAR = {PROB: [41, 42, 43, 47], COSTOS[1]: [14, 18, 19, *range(42, 63)]}
COMBINAR = {AMBI: ['B11:E11', 'F11:H11'], COSTOS[3]: ['M33:N33']}
for _h in COSTOS.values():
    COMBINAR[_h] = [*COMBINAR.get(_h, []), *[f'J{r}:K{r}' for r in range(47, 63)]]

# g) Fórmulas corregidas: celda → (fórmula, motivo y sustento). AGREGADAS son las que el formato no tenía.
AGREGADAS = set()


def corre(col, n):
    return col_letras(col_num(col) + n)


def _costos(h):
    out = {}
    for fis, fin in ((165, 135), (167, 137), (169, 139), (171, 141), (173, 143)):
        for c in TRIMESTRES.split():
            out[f'{corre(c, 2)}{fis}'] = (f'IF(N($Q{fin})>0,N({c}{fin})/$Q{fin}*$S{fis},"")',
                                          '9.05: la meta física del trimestre dividía entre cero si el componente no tiene costo, y la de las '
                                          'medidas de riesgo preguntaba por celdas vacías de otras columnas (Q143, R143…) y no se mostraba')
    out['S165'] = ('SUM(M11:M16,M19)', '9.05 y 14.01: la meta en m² sumaba también los metros lineales del cerco perimétrico y del muro de contención')
    return out


def _social(n):
    """10: la hoja de cada alternativa lee la suya; en la 3 el formato leía una fila más arriba."""
    c = COSTOS[n]
    hay = f'N({c}!$E$78)=0'
    menos = ('10.02: los costos incrementales de O&M son los del proyecto menos los de la situación sin proyecto; el formato '
             'los sumaba (… * -1)' if n == 1 else
             '10.02: una alternativa que no se plantea (sin costo de inversión) mostraba como ahorro todo el costo sin proyecto')
    out = {f'F{f}': (f'IF({hay},0,SUM({c}!P{a}:P{b})-SUM({c}!H{a}:H{b}))', menos) for f, a, b in ((45, 104, 110), (46, 112, 114), (47, 116, 121))}
    if n == 3:
        m = '10.01 a 10.03: la alternativa 3 leía los costos una fila más arriba (títulos en vez de montos)'
        out.update({f'B{21 + k}': (f'{c}!B{134 + k}', m) for k in range(10)})
        out.update({f'F{22 + k}': (f'{c}!Q{135 + k}', m) for k in range(0, 10, 2)})
        out.update({f'{e}{31 + k}': (f'{c}!{o}{148 + k}', m) for k in range(5) for e, o in (('B', 'B'), ('F', 'L'))})
        out.update({f'B{e}': (f'{c}!B{o}', m) for e, o in ((44, 103), (45, 104), (46, 111), (47, 115))})
        out.update({f'{corre("D", k)}56': (f"SUM({c}!{corre('F', k)}86:{corre('F', k)}93)*$G$24", m) for k in range(10)})
    return out


SIN_TIPO = '8.01 y 8.06: con la meta vacía o menor que 20 niños (la capacidad del CIAI más pequeño) la fórmula daba #N/A'
FORMULAS = {
    HORI: {
        'I21': ('IF(I23="","",I23+I25)', '6.01: mostraba 10 años sin fechas'),
        'I23': ('IF(N(K16)*COUNT(I10,I12,I14,I16)=0,"",(K16-MIN(I10,I12,I14,I16))/365)', '6.01: salía negativo mientras falta la fecha final'),
        'H29': ('IF(N(I18)>0,EDATE(I18,120),"")', '6.01: diez años de 365 días terminan dos días antes'),
        'G35': ('IF(N(F35)>0,F35-E35,"")', '6.01: sigue a la fecha final (H29)'),
    },
    BREC: {f'{corre("E", k)}13': (f'IF(N(Horizonte!$K$8)>0,EDATE({corre("D", k)}13,12),"")',
                                  '7.01: sumaba 365 días por año; con una fecha de enero de un año bisiesto el mismo año salía dos veces')
           for k in range(10)},
    PROB: {'F65': ('MID(' + '&'.join(f'IF(G{r}="","",", "&G{r})' for r in range(40, 48)) + ',3,3000)',
                   '5.03: la descripción dejaba comas sueltas por cada acción no elegida')},
    TECN: {
        'H11': ('IF(N(G11)=0,"",IF(G11<20,"Área insuficiente",VLOOKUP(G11,Infraestructura!$AS$42:$AT$49,2,TRUE)))', SIN_TIPO),
        'J11': ('IF(N(G11)<20,"",VLOOKUP(H11,Infraestructura!$AT$42:$AV$49,3,FALSE))', SIN_TIPO),
        'K11': ('IF(N(G11)<20,"",J11+Infraestructura!$BE$12)', SIN_TIPO),
        'L11': ('IF(N(G11)<20,"",VLOOKUP(H11,Infraestructura!$AW$42:$AX$49,2,FALSE)+3)', SIN_TIPO),
        **{f'J{r}': (f'IF(N($G$11)<20,"",VLOOKUP(E{r},Infraestructura!$BI$3:$BS$11,$L$11,FALSE))', SIN_TIPO) for r in (*range(110, 116), 118)},
        'D98': ('IF(N(G11)=0,"",H12&", "&G11&" niños y niñas")', '8.05: dejaba «,  niños y niñas» en la ficha en blanco'),
        'F98': ('IF(I44="","",I44&", Coordenadas: "&K44)', '8.05: dejaba «0, Coordenadas: 0» en la ficha en blanco'),
    },
    **{h: _costos(h) for h in COSTOS.values()},
    **{SOCIAL[n]: _social(n) for n in SOCIAL},
}

# d) Listas desplegables: rango → fórmula (None = sin lista). Las demás conservan la del formato.
SI_NO = 'Listas!$G$3:$G$4'
MARCA = '"X"'
UBI = 'UBIGEO!$A$3:$A$1876'
LISTAS = {
    TERR: {'C7:C11': UBI, 'C18:C22': UBI},
    UP: {'C20': UBI},
    INVO: {'D38:D44': 'Listas!$S$3:$S$6', 'E38:E44': None},  # «Situación negativa percibida» es texto libre: el formato le pone la lista de la posición
    # 5.01 y 5.02: el instructivo fija una causa directa por componente y una causa indirecta por fila; las listas
    # encadenadas (INDIRECT) ofrecían las de otros componentes, y 8.06 y 9 ya suponen este orden.
    PROB: {'B12': 'Listas!$F$17:$F$17', 'B15': 'Listas!$F$18:$F$18', **{f'F{12 + k}': f'Listas!$H${17 + k}:$H${17 + k}' for k in range(4)},
           'G40:G43': 'Listas!$M$17:$M$20', 'G44': 'Listas!$M$21:$M$21', 'G45': 'Listas!$M$24:$M$24', 'G46:G47': 'Listas!$M$27:$M$28'},
    BREC: {'B39': 'Listas!$U$3:$U$4'},
    GEST: {**{f'J{a}:Q{b}': MARCA for a, b in ACTIVIDADES}, 'G51:G54': MARCA},
}

# e) Formatos de celda (numFmtId: 0 = general; 1 = 0; 2 = 0.00; 4 = #,##0.00; 10 = 0.00 %; 14 = fecha corta; 49 = texto).
FORMATOS = {
    P: {1: ['R53'], 10: ['T53']},
    TERR: {49: ['C7:C11', 'C18:C22'], 10: ['I42', 'H55:H58']},  # el ubigeo conserva el cero inicial (la tabla lo guarda como texto)
    UP: {49: ['C20', 'D14']},
    INVO: {0: ['J8']},
    GEST: {168: [f'F{a}:G{b}' for a, b in ACTIVIDADES]},  # día/mes/año, como en Horizonte (el formato traía mes/día y solo en algunas filas)
    **{h: {4: ['E86:E93']} for h in COSTOS.values()},  # la cantidad por reponer salía como soles
}
AJUSTAR = {P: ['T53']}  # el valor de la brecha (58.39 %) no cabe en su columna y salía «###»: la letra se reduce hasta caber


# h) Celdas auxiliares (columna XFD) para las reglas de plantilla.json → revision.
def _aux_costos(h):
    out = {}
    for r in FINANCIERO:
        out[f'XFD{r}'] = f'IF(COUNT(I{r}:P{r})>0,ROUND(SUM(I{r}:P{r})-N(Q{r}),2),"")'  # cronograma − costo
    for r in range(148, 153):
        out[f'XFD{r}'] = f'IF(COUNT(D{r}:K{r})>0,ROUND(SUM(D{r}:K{r})-N(L{r}),2),"")'
    for r in range(47, 63):
        out[f'XFD{r}'] = f'IF(AND(ISNUMBER(L{r}),ISNUMBER(M{r}),ISNUMBER(N{r})),ROUND(L{r}*M{r}-N{r},2),"")'
    out['XFD144'] = f'IF(SUM(\'{AMBI}\'!$I$9:$I$11)>0,ROUND(MAX(0,SUM(\'{AMBI}\'!$I$9:$I$11)-N(Q143)),2),"")'  # mitigación no costeada
    out['XFD156'] = 'IF(AND(N(L156)>0,N(L154)>0),ROUND(L156/L154,4),"")'
    return out


AUXILIARES = {
    HORI: {f'XFD{r}': f'IF(AND(N(I{r})>0,N(K{r})>0,N(K{r})<N(I{r})),1,0)' for r in (10, 12, 14, 16)}
    | {'XFD18': 'IF(AND(N(I18)>0,N(K16)>0,I18<K16),1,0)'},
    INVO: {f'XFD{r}': f'IF(AND(ISNUMBER(I{r}),ISNUMBER(I{r - 1})),MAX(0,I{r}-I{r - 1}),"")' for r in (9, 10, 11, 12)}
    | {'XFD25': 'IF(AND(COUNT(G22:H24)>0,COUNT(G25:H25)>0),SUM(G22:H24)-SUM(G25:H25),"")'},
    BREC: {'XFD39': 'IF(AND(ISNUMBER(G39),ISNUMBER(N39)),MAX(0,G39-N39),"")'},  # la optimizada no puede ser menor que la actual
    TECN: {
        'XFD11': 'IF(N(G11)<20,"",ROUND(G11-LOOKUP(G11,Infraestructura!$AS$42:$AS$49),2))',  # niños por encima de la capacidad del tipo
        'XFD12': 'IF(COUNTIF(G25:G31,"No Cumple")+COUNTIF(N25:N31,"No Cumple")>0,COUNTIF(G25:G31,"No Cumple")+COUNTIF(N25:N31,"No Cumple"),0)',
        # m2 que faltan: el mínimo es por sala; en servicios generales y otros ambientes, la tabla ya da la suma del conjunto
        **{f'XFD{r}': f'IF(AND(ISNUMBER(J{r}),N(L{r})>0,N(N{r})>0),ROUND(MAX(0,J{r}{f"*L{r}" if r == 110 else ""}-N{r}),2),"")' for r in (*range(110, 116), 118)},
    },
    **{h: _aux_costos(h) for h in COSTOS.values()},
    **{SOCIAL[n]: {'XFD64': f"IF(AND(N(F64)>0,N('{SOCIAL[1]}'!F64)>0,N(F64)<N('{SOCIAL[1]}'!F64)),ROUND('{SOCIAL[1]}'!F64-F64,2),\"\")"} for n in (2, 3)},
}

PROTECCION = '<sheetProtection sheet="1" objects="1" scenarios="1" formatCells="0" formatColumns="0" formatRows="0"/>'

CELDA = re.compile(r'<c\b([^>]*?)(/>|>(.*?)</c>)', re.S)
FILA = re.compile(r'<row\b([^>]*?)(/>|>(.*?)</row>)', re.S)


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

    def con_ajuste(self, i):
        """El mismo estilo con «Reducir hasta ajustar»."""
        xf = re.sub(r'\s(?:wrapText|shrinkToFit)="[^"]*"', '', self.xf(i))
        assert '<alignment' in xf, xf
        return self._nuevo(('a', i), xf.replace('<alignment', '<alignment shrinkToFit="1"', 1))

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


def combinar(xml, rangos_, cuenta):
    """f) Celdas combinadas que faltan."""
    if not rangos_:
        return xml
    m = re.search(r'<mergeCells\b[^>]*>(.*?)</mergeCells>', xml, re.S)
    ya = re.findall(r'<mergeCell\b[^>]*\bref="([^"]+)"', m.group(1))
    ocupadas = set(celdas(ya))
    for rg in rangos_:
        assert not ocupadas & set(celdas([rg])), ('ya está combinada', rg)
    cuenta['combinadas'] += len(rangos_)
    todos = m.group(1) + ''.join(f'<mergeCell ref="{rg}"/>' for rg in rangos_)
    return xml[:m.start()] + f'<mergeCells count="{len(ya) + len(rangos_)}">{todos}</mergeCells>' + xml[m.end():]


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
    tmp = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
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
                             'listas_repuestas', 'auxiliares', 'estilos_columna', 'formatos', 'mostradas', 'combinadas', 'textos')}
    for nombre in [*INGRESOS, *FORMULAS, *LISTAS, *FORMATOS, *AJUSTAR, *AUXILIARES, *VACIAR, *MOSTRAR, *COMBINAR]:
        assert nombre in hojas, ('no está la hoja', nombre)

    for nombre, ruta in hojas.items():
        xml = combinar(files[ruta].decode('utf-8'), COMBINAR.get(nombre, []), cuenta)
        h = Hoja(xml)
        for n in MOSTRAR.get(nombre, []):
            assert ' hidden="1"' in h.filas[n][0], (nombre, n, 'la fila no está oculta')
            h.filas[n][0] = h.filas[n][0].replace(' hidden="1"', '')
            cuenta['mostradas'] += 1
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
                assert not (tiene_f and ref in ingresos and ref not in vaciar), (nombre, 'celda de ingreso con fórmula', ref)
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
                if ref in AJUSTAR.get(nombre, []):
                    a = con_estilo(a, estilos.con_ajuste(estilo_de(a)))
                c[0], c[1] = a, dentro
            # filas con estilo propio desbloqueado
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')

        nuevo = listas(h.xml(), LISTAS.get(nombre, {}), ingresos, cuenta)
        nuevo = bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = proteger(nuevo)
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

    # b) Errores de tipeo de los rótulos.
    ss = files['xl/sharedStrings.xml'].decode('utf-8')
    for mal, bien in TEXTOS.items():
        assert mal in ss, ('no está el texto', mal)
        cuenta['textos'] += ss.count(mal)
        ss = ss.replace(mal, bien)
    files['xl/sharedStrings.xml'] = ss.encode('utf-8')

    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+activeTab="\d+"|\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<workbookView\b', f'<workbookView activeTab="{list(hojas).index(P)}"', wb, count=1)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    escribir(salida, files, fechas)
    total = sum(len(celdas(r)) for r in INGRESOS.values())
    print(f'b) valores de fábrica vaciados {cuenta["vaciadas"]}; rótulos corregidos {cuenta["textos"]}')
    print(f'c) celdas de ingreso {total} en {len(INGRESOS)} hojas (estaban bloqueadas {cuenta["ingresos"]}); celdas que no se llenan y '
          f'estaban desbloqueadas {cuenta["bloqueadas"]}; estilos de columna bloqueados {cuenta["estilos_columna"]}; hojas protegidas {len(hojas)}')
    print(f'd) celdas con lista {cuenta["listas"]}; validaciones rotas quitadas {cuenta["listas_rotas"]}; celdas con lista repuesta o alineada {cuenta["listas_repuestas"]}')
    print(f'e) celdas con formato cambiado {cuenta["formatos"]}')
    print(f'f) filas de ingreso ocultas que se muestran {cuenta["mostradas"]}; celdas combinadas {cuenta["combinadas"]}')
    print(f'g) fórmulas corregidas {cuenta["formulas"]}')
    print(f'h) celdas auxiliares {cuenta["auxiliares"]}')
    print(f'i) fórmulas sin valor en caché {cuenta["cache"]} (errores en caché conservados {cuenta["errores_cache"]})')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


def escribir(salida, files, fechas):
    # Las propiedades del archivo y la carpeta de guardado traen nombres de personas.
    sys.path.insert(0, os.path.dirname(AQUI))
    from quitar_nombres import limpiar_partes
    files.update(limpiar_partes(files, 'MIDIS'))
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
