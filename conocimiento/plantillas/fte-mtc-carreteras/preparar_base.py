"""Arma la ficha en blanco (base.xlsx) de la Ficha Técnica Estándar para la Formulación y Evaluación de
Proyectos de Inversión en Carreteras Interurbanas (MTC, R.M. N° 936-2023-MTC/01) a partir del formato
oficial (.xlsm, el mismo contenido que el .xls que publica el MEF).

El formato oficial no se puede usar tal cual en la plataforma:
  - trae un caso de ejemplo cargado (Lima / Huarochirí, Sierra-Ondulado-Sin afirmar, T.C. 3.8…);
  - ninguna hoja está protegida y las celdas de ingreso no están marcadas: muchas de las que se llenan están
    bloqueadas y muchas que no se llenan (rótulos, cajas de mapa) están desbloqueadas;
  - responde varias preguntas con botones de opción y controles ActiveX que no escriben en ninguna celda
    (no hay celda enlazada): la respuesta no queda en el libro y Collabora no los muestra;
  - tiene macros (VBA) que solo navegan, ocultan filas o limpian; ninguna calcula datos;
  - el nombre «departamentos» (la lista de 4. Ubicación) apunta a un libro externo;
  - trae fórmulas que no calculan lo que el instructivo pide (ver FORMULAS).

Este script edita el XML dentro del zip (nunca guarda con openpyxl: perdería controles, formatos
condicionales y validaciones extendidas) y deja:
  a) sin vínculo externo, sin nombres rotos ni calcChain (conocimiento/herramientas/limpiar_libro.py); se
     repone «departamentos» apuntando a la hoja oculta Hoja9 del propio libro;
  b) sin los datos del ejemplo (VACIAR);
  c) con las celdas de ingreso desbloqueadas y todo lo demás bloqueado, y TODAS las hojas protegidas sin
     contraseña (la plataforma pone la suya al subir el libro): así la ficha marca qué se llena (INGRESOS);
  d) con celdas de lista donde el formato usaba botones de opción sin celda enlazada (1.3, 15.2, 15.3, 18.2,
     18.3) y con la respuesta de «¿cuenta con clasificación ambiental?» (21), que no tenía celda (NUEVAS);
  e) sin macros ni controles de formulario/ActiveX en la hoja principal; las notas (comentarios) quedan;
  f) con la hoja A1.Trafico (formulario de conteo hora por hora, 7 días) oculta: la plataforma pide el
     resumen diario por tipo de vehículo directamente en A2.Demanda (C18:I36), que es lo que el instructivo
     pide resumir («Resumir los conteos de tránsito a nivel del día y tipo de vehículo»);
  g) con las fórmulas corregidas o nuevas de FORMULAS (cada una con su motivo);
  h) con listas desplegables nuevas o corregidas (VALIDACIONES) y formato de porcentaje en 15.3;
  i) con celdas auxiliares en la columna XFD de la hoja principal (fuera de lo que se ve) para las reglas
     de la revisión (AUXILIARES);
  j) sin valores en caché (fullCalcOnLoad) salvo los errores; con --collabora, con los valores que calcula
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
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'mtc', '1_FORMATO_FTE_CARRETERAS_MTC.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')
LIMPIAR = os.path.join(CONOCIMIENTO, 'herramientas', 'limpiar_libro.py')

P = 'Ficha Estandar'
A2 = 'A2.Demanda'
P1 = 'P1.Ejes Equivalentes'
B = 'B. Situación de la UP'
C = 'C. Costos'
D1 = 'D1.Evaluación (C-E)'
E1 = 'E1.Evaluación (B-C)'
OCULTAR = ['A1.Trafico']

# c) Celdas de ingreso (desbloqueadas). En una celda combinada basta su primera celda. Todo lo demás de
#    TODAS las hojas queda bloqueado y las hojas, protegidas.
INGRESOS = {
    P: ['F17', 'G23', 'G25', 'M25', 'E33',
        'H48', 'H49', 'H50', 'H53', 'H54', 'H55', 'H58', 'H59', 'H60', 'H63', 'H64',
        'C69:I70', 'B81', 'C86', 'C89', 'C91', 'C93', 'D99',
        'B107:B111', 'D107:E111', 'G107:G111', 'I107:I111', 'K107:K111',
        'J119:J124', 'J127:J131', 'F144:G144', 'I148:I150',
        'C155', 'C157', 'B161', 'E165:E170', 'C170', 'B173',
        'F180', 'L182', 'B208', 'G226', 'G238', 'F243:Q248', 'D272', 'H283',
        'B290', 'B293', 'B297:B300', 'D297:D300', 'F297:F300', 'B304', 'C309:F322',
        'G327:G331', 'G334:G338', 'H340', 'C343:E348', 'G343:H348', 'J352', 'L352', 'B357', 'D362', 'D364'],
    A2: ['C8:C9', 'F16', 'H16', 'C18:I36', 'C57:C58', 'I163', 'C165', 'C211:W229'],
    P1: ['C3', 'F3', 'K3', 'K6'],
    B: ['C6', 'C7', 'C13:D25', 'C27:D35'],
    C: ['E9', 'E20', 'E31', 'P9', 'P20', 'P31',
        'F10:F19', 'H10:I19', 'F21:F30', 'H21:I30', 'F32:F41', 'H32:I41',
        'Q10:Q19', 'S10:T19', 'Q21:Q30', 'S21:T30', 'Q32:Q41', 'S32:T41',
        'J45:J46', 'J50:J53', 'U45:U46', 'U50:U53', 'D68:D70', 'O68:O70'],
    D1: ['E6:E7', 'C7:C8', 'K6:K7', 'I7:I8'],
    E1: ['B5:E5', 'B14:E14', 'R5:U5', 'R14:U14', 'N4', 'K13', 'AA13',
         'E99:E100', 'C100:C101', 'U99:U100', 'S100:S101'],
}

# b) Datos del caso de ejemplo que trae el formato.
VACIAR = {
    P: ['F17', 'E33', 'C69:E70', 'F180', 'L182', 'D272', 'F243:I244', 'C86', 'H283'],
    A2: ['C8:C9', 'C57:C58', 'I163', 'C165'],
    P1: ['C3', 'F3', 'K3', 'K6'],
    D1: ['E7', 'K7'],
    E1: ['B5:E5', 'B14:E14', 'R5:U5', 'R14:U14', 'N4', 'AA13', 'E100', 'U100'],
}

XLC = "'D2.Ratio C-E'"
PAV = "'Tipo de pavimento'!$B$2:$B$9"
IMDA = "'A2.Demanda'!$C$230"
# Fila de la hoja D2 (líneas de corte) según el IMDA con proyecto al año 0 y la solución técnica con proyecto
# (hoja B, D29). La lista de soluciones es la de la hoja «Tipo de pavimento»: flexible, semi flexible, rígido,
# estabilizado+TSB, estabilizado+Slurry Seal, estabilizado+Micropavimento, solo estabilizado, afirmado.
FILA_CORTE = (f"IFERROR(IF(OR(NOT(ISNUMBER({IMDA})),{IMDA}<=0,{IMDA}>200),0,"
              f"IF({IMDA}<=100,INDEX({{0,0,0,11,12,0,13,14}},MATCH('B. Situación de la UP'!$D$29,{PAV},0)),"
              f"INDEX({{0,0,0,8,9,7,10,0}},MATCH('B. Situación de la UP'!$D$29,{PAV},0)))),0)")

# Costos de mantenimiento: la hoja C los pide en soles POR KM (D66: «Precios de Mercado S/ /Km»), pero D1 y E1 los
# tomaban como el costo de toda la vía: el VACS por km (17, línea de corte de D2) y los costos de 15.4 salían
# divididos entre la longitud. Ahora se multiplican por la longitud de 5 (C86).
LONGITUD = "'Ficha Estandar'!$C$86"
MOTIVO_MANT = ('mantenimiento: la hoja C lo pide en S/ por km y aquí se usaba como el costo de toda la vía; ahora se '
               'multiplica por la longitud (5, C86)')

# g) Fórmulas corregidas o nuevas: hoja → celda → (fórmula, motivo). "" = la celda queda vacía (ingreso).
FORMULAS = {
    P: {
        'F40': ('IF($E$33="","","PORCENTAJE DE LA RED VIAL "&UPPER($V$8)&" EN CONDICIONES INADECUADAS")',
                '2.3: el indicador sale de la red vial (grupo funcional de 2.1), Tabla 2 del instructivo; el formato '
                'lo pedía elegir de una lista aparte y traía uno fijo de ejemplo'),
        **{f'{c}230': (f'IFERROR({c}243*$E230," ")', '15.2: las columnas 1 a 4 del tramo 1 multiplicaban por la '
                       'fila oculta 237 (20/30/40/10 % fijos del ejemplo) en vez del avance físico de 15.3')
           for c in 'FGHI'},
        **{f'E{r}': (f'IFERROR(J{j}*$J$215/SUM($J$218:$J$223),0)',
                     '15.2: el costo por componente era solo el costo directo del tramo, y el instructivo pide que '
                     'el cronograma sume el costo de inversión de 15.1; ahora cada componente lleva su parte de '
                     'los costos indirectos y otros costos')
           for r, j in zip(range(230, 236), range(218, 224))},
        'F283': ('IF(OR($XFD$283=0,$C$88=""),"",INDEX(' + XLC + '!$A$1:$J$14,$XFD$283,'
                 'IF(TRIM($C$88)="COSTA",6,IF(TRIM($C$88)="SIERRA",8,10))))',
                 '17: la línea de corte era un 0 fijo; ahora sale de la hoja D2 según región (4), IMDA con proyecto '
                 'al año 0 (A2) y solución técnica con proyecto (hoja B, D29)'),
        'F284': ('IF(OR(F282="0",F282="",F283=""),"",IF(F283>=F282,"SI CUMPLE"," NO CUMPLE"))',
                 '17: sin línea de corte el formato decía «SI CUMPLE» (un texto vacío es mayor que un número)'),
        'H284': ('IF(OR(H282="0",H282="",H283=""),"",IF(H283>=H282,"SI CUMPLE"," NO CUMPLE"))', 'ídem F284'),
    },
    A2: {
        **{f'{c}{r}': ('', 'A1.Trafico queda oculta: el resumen diario del conteo se ingresa aquí')
           for c in 'CDEFGHI' for r in range(18, 37)},
        'E131': ("VLOOKUP(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(C7,\"LIMA.\",\"Lima Provincias.\"),\"HUANUCO.\",\"Huánuco.\"),"
                 "\"SAN MARTIN.\",\"San Martín.\"),'A4. Tasa de Crec'!B4:C27,2,0)",
                 'la tasa no salía (#N/A) para Lima, Huánuco y San Martín: la lista de departamentos (Hoja9) y la '
                 'tabla A4 los escriben distinto'),
        'E132': ("VLOOKUP(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(C7,\"LIMA.\",\"Lima Provincias.\"),\"HUANUCO.\",\"Huánuco.\"),"
                 "\"SAN MARTIN.\",\"San Martín.\"),'A4. Tasa de Crec'!E4:F27,2,0)", 'ídem E131'),
    },
    C: {
        'J57': ('IF(J56>5000000,J56*0.02,0)', 'control concurrente: el formato lo calculaba siempre, y su nota dice '
                'que solo aplica a proyectos de más de S/ 5 millones (Ley 31358)'),
        'U57': ('IF(U56>5000000,U56*0.02,0)', 'control concurrente de la alternativa 2: no estaba'),
    },
    D1: {
        'D39': ('+D21*$C$8', 'mantenimiento del año 5 a precios sociales: tomaba el del año 4 (D20)'),
        **{c: (f"+'C. Costos'!{m}*{LONGITUD}", MOTIVO_MANT) for c, m in
           (('B17', 'D68'), ('D17', 'D69'), ('D18', 'D69'), ('D19', 'D70'), ('H17', 'O68'), ('J17', 'O69'), ('J18', 'O69'), ('J19', 'O70'))},
    },
    E1: {
        'AA4': ("+'Ficha Estandar'!C86", 'longitud de la alternativa 2: era un 12 fijo del ejemplo'),
        'AD4': ('+N4', 'tipo de cambio de la alternativa 2: era un 3.8 fijo; ahora es el mismo de la alternativa 1'),
        **{c: (f"+'C. Costos'!{m}*{LONGITUD}", MOTIVO_MANT) for c, m in
           (('C109', 'D68'), ('E109', 'D69'), ('E110', 'D69'), ('E111', 'D70'), ('S109', 'O68'), ('U109', 'O69'), ('U110', 'O69'), ('U111', 'O70'))},
        'G197': ('+E111', '15.4: el mantenimiento con proyecto del año 3 tomaba el del año 3 a precios sociales (E139) en vez del '
                 'de precios de mercado (E111), como los demás años'),
    },
}

# g') Constantes corregidas.
VALORES = {
    D1: {'N7': (0.35, 'valor residual de pavimento de concreto: 35 % (Tabla 8 del instructivo); el formato decía 30 %')},
}

# d) Celdas nuevas en la hoja principal: (texto o None, celda modelo del estilo, combinar hasta).
NUEVAS = {
    'F226': ('Periodicidad:', 'B25', None),
    'G226': (None, 'G25', 'H226'),
    'F238': ('Periodicidad:', 'B25', None),
    'G238': (None, 'G25', 'H238'),
    'B293': (None, 'B297', 'C293'),
    'B304': (None, 'B297', 'C304'),
    'H340': (None, 'G25', None),
    'G23': (None, 'G25', None),
    'B208': (None, 'B290', None),
}

MARCAS = 'J119:J124 J127:J131 I148:I150 E165:E170 G327:G331 G334:G338 J352 L352 D362 D364'

# h) Listas (y otras validaciones) nuevas, cambiadas o quitadas: hoja → {'agregar': {sqref: (tipo, f1, f2)},
#    'cambiar': {sqref: lista}, 'quitar': [sqref]}.
VALIDACIONES = {
    P: {
        'quitar': ['F40:M40'],
        # Listas de fábrica con espacio tras la coma (« SIERRA»): el valor elegido quedaba con un espacio delante.
        'cambiar': {'L182': '"1,2,3"', 'F17:M17': '"MEJORAMIENTO,RECUPERACIÓN,AMPLIACIÓN"', 'F69:F70': '"COSTA,SIERRA,SELVA"',
                    'D309:D322': '"Bajo,Medio,Alto"', 'E309:E322': '"Bajo,Medio,Alta,Muy Alta"',
                    'D107:D111': '"Nacional,Regional,Local,Otros"',
                    # 2.1: la lista de fábrica pone un apóstrofo delante de cada grupo funcional («'066 VIAS…»);
                    # se usa la tabla V4:V6 de la propia hoja, la misma que buscan V8 y el indicador de 2.3.
                    'E33:G33': '$V$4:$V$6', 'G107:H111': '"Cooperante,Beneficiario,Oponente,Perjudicado"'},
        'agregar': {
            'G23': ('list', '"SI,NO"', None),
            'G226 G238': ('list', '"MENSUAL,BIMENSUAL,TRIMESTRAL"', None),
            'B293 B304': ('list', '"SÍ,NO,PARCIALMENTE"', None),
            'H340': ('list', '"SI,NO"', None),
            MARCAS: ('list', '"X,-"', None),
            'F243:Q248': ('decimal', '0', '1'),
            'C86': ('decimal', '0', '100000'),
            'D99': ('whole', '0', '100000000'),
        },
    },
    A2: {'agregar': {'C18:I36 C211:W229': ('whole', '0', '1000000')}},
    B: {'agregar': {'C29:D29': ('list', PAV, None)}},
    E1: {
        'cambiar': {'E100 U100': '"10%,25%,35%"'},
        'agregar': {
            'B5 B14 R5 R14': ('list', "'E2. COV Interurbano'!$V$2:$V$4", None),
            'C5 C14 S5 S14': ('list', "'E2. COV Interurbano'!$W$2:$W$4", None),
            'D5 D14 T5 T14': ('list', "'E2. COV Interurbano'!$X$2:$X$7", None),
            'E5 E14 U5 U14': ('list', "'E2. COV Interurbano'!$Y$2:$Y$4", None),
        },
    },
}

PORCENTAJE = {P: ['F243:Q248']}
# Formato Texto: el talud se escribe «1:1» o «1.5:1»; en una celda General, Calc toma «1:1» por una hora (0.0424).
TEXTO = {B: ['C35:D35']}

# i) Celdas auxiliares (hoja principal, columna XFD) para las reglas de plantilla.json → revision.
AUXILIARES = {
    'XFD86': 'IFERROR(ROUND(ABS((VALUE(SUBSTITUTE(C91,"+",""))-VALUE(SUBSTITUTE(C89,"+","")))/1000-C86),3),0)',
    'XFD213': 'IF(LEFT($E$33,3)="064",$J$215,0)',
    'XFD214': 'IF(LEFT($E$33,3)="065",$J$215,0)',
    'XFD215': 'IF(LEFT($E$33,3)="066",$J$215,0)',
    'XFD226': 'IF(AND($G$226<>"",$G$238<>"",$G$226<>$G$238),1,0)',
    'XFD236': 'IF($J$215>0,ROUND(SUM($F$236:$Q$236)-$J$215,0),"")',
    **{f'XFD{r}': f'IF(AND(ISNUMBER($E{r}),$E{r}>0),ROUND(SUM($F{r}:$Q{r})*100,2),"")' for r in range(243, 249)},
    'XFD272': f'IF(AND(ISNUMBER({IMDA}),{IMDA}>0,{IMDA}<=200),1,IF(AND(ISNUMBER({IMDA}),{IMDA}>200),2,0))',
    'XFD283': FILA_CORTE,
}

PROTECCION = '<sheetProtection sheet="1" objects="1" scenarios="1" formatCells="0" formatColumns="0" formatRows="0"/>'
NOMBRES_NUEVOS = {'departamentos': 'Hoja9!$A$1:$X$1'}
CONTROL = re.compile(r'Option Button|OptionButton|Group Box|Cuadro de grupo|^Grupo \d')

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


def validaciones(xml, cambios, cuenta):
    for rango in cambios.get('quitar', []):
        patron = re.compile(r'<dataValidation\b[^>]*\bsqref="%s"[^>]*>.*?</dataValidation>' % re.escape(rango), re.S)
        assert patron.search(xml), ('no está la validación a quitar', rango)
        xml = patron.sub('', xml)
        xml = re.sub(r'(<dataValidations\b[^>]*\bcount=")(\d+)', lambda m: m.group(1) + str(int(m.group(2)) - 1), xml)
        cuenta['listas'] += 1
    for rango, lista in cambios.get('cambiar', {}).items():
        patron = re.compile(r'(<dataValidation\b[^>]*\bsqref="%s"[^>]*>\s*<formula1>)(.*?)(</formula1>)' % re.escape(rango), re.S)
        assert patron.search(xml), ('no está la validación', rango)
        xml = patron.sub(lambda m: m.group(1) + escapar(lista) + m.group(3), xml)
        cuenta['listas'] += 1
    nuevas = cambios.get('agregar', {})
    if not nuevas:
        return xml
    bloque = ''
    for rango, (tipo, f1, f2) in nuevas.items():
        assert f'sqref="{rango}"' not in xml, ('ya hay una validación en', rango)
        op = '' if tipo == 'list' else ' operator="between"'
        f = f'<formula1>{escapar(f1)}</formula1>' + (f'<formula2>{escapar(f2)}</formula2>' if f2 is not None else '')
        bloque += f'<dataValidation type="{tipo}"{op} allowBlank="1" showInputMessage="1" showErrorMessage="1" sqref="{rango}">{f}</dataValidation>'
    m = re.search(r'<dataValidations\b([^>]*)>', xml)
    if m:
        attrs = re.sub(r'\bcount="(\d+)"', lambda c: f'count="{int(c.group(1)) + len(nuevas)}"', m.group(1))
        xml = xml[:m.start()] + f'<dataValidations{attrs}>' + bloque + xml[m.end():]
    else:
        # Va después de mergeCells/phoneticPr/conditionalFormatting y antes de hyperlinks, printOptions…
        sig = re.search(r'<(?:hyperlinks|printOptions|pageMargins|pageSetup|headerFooter|rowBreaks|colBreaks|drawing|legacyDrawing)\b', xml)
        xml = xml[:sig.start()] + f'<dataValidations count="{len(nuevas)}">{bloque}</dataValidations>' + xml[sig.start():]
    cuenta['listas'] += len(nuevas)
    return xml


def combinar(xml, rangos):
    if not rangos:
        return xml
    nuevas = ''.join(f'<mergeCell ref="{r}"/>' for r in rangos)
    xml = re.sub(r'<mergeCells count="(\d+)">', lambda m: f'<mergeCells count="{int(m.group(1)) + len(rangos)}">' + nuevas, xml, count=1)
    return xml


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


def quitar_controles(files, ruta_hoja):
    """e) Botones de opción, cuadros de grupo y controles ActiveX de una hoja (se quedan las notas)."""
    xml = files[ruta_hoja].decode('utf-8')
    xml = re.sub(r'<mc:AlternateContent\b[^>]*>\s*<mc:Choice Requires="x14">\s*<controls>.*?</controls>\s*</mc:Choice>.*?</mc:AlternateContent>', '', xml, flags=re.S)
    xml = re.sub(r'<controls>.*?</controls>', '', xml, flags=re.S)
    files[ruta_hoja] = xml.encode('utf-8')
    rels_ruta = ruta_hoja.replace('worksheets/', 'worksheets/_rels/') + '.rels'
    rels = files[rels_ruta].decode('utf-8')
    quitar = []
    for m in re.finditer(r'<Relationship\b[^>]*/>', rels):
        r = m.group(0)
        if re.search(r'/(?:ctrlProp|control|image)"', r):
            quitar.append(r)
    partes = []
    for r in quitar:
        rels = rels.replace(r, '')
        t = re.search(r'\bTarget="([^"]+)"', r).group(1)
        partes.append(os.path.normpath(os.path.join(os.path.dirname(ruta_hoja), t)).replace('\\', '/'))
    files[rels_ruta] = rels.encode('utf-8')
    for p in partes:
        if p.startswith('xl/media/'):
            continue  # las imágenes se quitan al final si nadie más las usa
        for n in [p, p.replace('activeX/', 'activeX/_rels/') + '.rels']:
            files.pop(n, None)
    # Binarios de los ActiveX (activeX/activeXN.bin) que quedaron sin quien los use.
    usados = ' '.join(d.decode('utf-8', 'replace') for n, d in files.items() if n.endswith('.rels'))
    for n in [n for n in files if n.startswith('xl/activeX/') and n.endswith('.bin')]:
        if os.path.basename(n) not in usados:
            del files[n]
    # Dibujo de la hoja: anclas de los controles (sus formas ocultas).
    m = re.search(r'Target="\.\./drawings/(drawing\d+\.xml)"', rels)
    quitadas = 0
    if m:
        ruta_d = 'xl/drawings/' + m.group(1)
        d = files[ruta_d].decode('utf-8')
        i = d.index('>', d.index('<xdr:wsDr')) + 1
        j = d.rindex('</xdr:wsDr>')
        hijos, k = [], i
        # Recorrido por profundidad de los hijos de primer nivel.
        prof, ini = 0, None
        for t in re.finditer(r'<(/?)([A-Za-z0-9_:]+)\b[^>]*?(/?)>', d[i:j]):
            if t.group(1) == '' and t.group(3) == '':
                if prof == 0:
                    ini = t.start()
                prof += 1
            elif t.group(1) == '/':
                prof -= 1
                if prof == 0:
                    hijos.append((ini, t.end()))
            elif prof == 0:
                hijos.append((t.start(), t.end()))
        quedan = []
        for a, b in hijos:
            trozo = d[i + a:i + b]
            nombres = re.findall(r'<xdr:cNvPr\b[^>]*\bname="([^"]*)"', trozo)
            if any(CONTROL.search(nm) for nm in nombres) and not any(re.match(r'(?:Imagen|Rect)', nm) for nm in nombres):
                quitadas += 1
                continue
            quedan.append(trozo)
        files[ruta_d] = (d[:i] + ''.join(quedan) + d[j:]).encode('utf-8')
    # VML: formas de los controles (las notas se quedan).
    mv = re.search(r'Target="\.\./drawings/(vmlDrawing\d+\.vml)"', rels)
    vml_quitadas = 0
    if mv:
        ruta_v = 'xl/drawings/' + mv.group(1)
        v = files[ruta_v].decode('utf-8', 'replace')
        formas = re.findall(r'<v:shape\b.*?</v:shape>', v, flags=re.S)
        for f in formas:
            if re.search(r'ObjectType="(?:GBox|Radio|Pict|Checkbox|Button|Drop)"', f):
                v = v.replace(f, '', 1)
                vml_quitadas += 1
        files[ruta_v] = v.encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    for p in partes:
        ct = re.sub(r'<Override\b[^>]*PartName="/%s"[^>]*/>' % re.escape(p), '', ct)
    for n in [x for x in re.findall(r'PartName="/([^"]+)"', ct) if x.startswith(('xl/activeX/', 'xl/ctrlProps/')) and x not in files]:
        ct = re.sub(r'<Override\b[^>]*PartName="/%s"[^>]*/>' % re.escape(n), '', ct)
    files['[Content_Types].xml'] = ct.encode('utf-8')
    return len(quitar), quitadas, vml_quitadas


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
    cuenta = {k: 0 for k in ('vaciadas', 'ingresos', 'creadas', 'bloqueadas', 'formulas', 'valores', 'cache',
                             'errores_cache', 'listas', 'auxiliares', 'estilos_columna', 'nuevas', 'porcentaje', 'texto')}
    for nombre in list(INGRESOS) + list(FORMULAS) + list(VALIDACIONES):
        assert nombre in hojas, ('no está la hoja', nombre)

    for nombre, ruta in hojas.items():
        xml = files[ruta].decode('utf-8')
        h = Hoja(xml)
        ingresos = set(celdas(INGRESOS.get(nombre, [])))
        vaciar = set(celdas(VACIAR.get(nombre, [])))
        formulas = FORMULAS.get(nombre, {})
        valores = VALORES.get(nombre, {})
        porcentaje = set(celdas(PORCENTAJE.get(nombre, [])))
        formato_texto = set(celdas(TEXTO.get(nombre, [])))
        combinadas = []

        if nombre == P:
            for ref, (texto, modelo, hasta) in NUEVAS.items():
                c = h.celda(ref, crear=True)
                s = estilo_de((h.celda(modelo) or ['', None])[0])
                c[0] = con_estilo(sin_tipo(c[0]), s)
                if texto is not None:
                    c[0] += ' t="inlineStr"'
                    c[1] = f'<is><t>{escapar(texto)}</t></is>'
                if hasta:
                    combinadas.append(f'{ref}:{hasta}')
                    for extra in celdas([f'{ref}:{hasta}'])[1:]:
                        e = h.celda(extra, crear=True)
                        e[0] = con_estilo(e[0], s)
                cuenta['nuevas'] += 1
            for ref, f in AUXILIARES.items():
                c = h.celda(ref, crear=True)
                assert c[1] is None, ('la celda auxiliar ya tiene algo', ref)
                c[1] = f'<f>{escapar(f)}</f>'
                cuenta['auxiliares'] += 1

        for ref in ingresos:
            h.celda(ref, crear=True)
        for ref in list(formulas) + list(valores):
            h.celda(ref, crear=True)

        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{col_letras(col)}{n}'
                tiene_f = dentro is not None and '<f' in dentro
                if ref in formulas:
                    f = formulas[ref][0]
                    a = sin_tipo(a)
                    dentro = f'<f>{escapar(f)}</f>' if f else None
                    tiene_f = bool(f)
                    cuenta['formulas'] += 1
                elif ref in valores:
                    a, dentro, tiene_f = sin_tipo(a), f'<v>{valores[ref][0]}</v>', False
                    cuenta['valores'] += 1
                elif ref in vaciar:
                    a, dentro, tiene_f = sin_tipo(a), None, False
                    cuenta['vaciadas'] += 1
                elif tiene_f and col < 16384:
                    # j) sin valor en caché (salvo errores: línea de base de «errores de fábrica»)
                    if re.search(r'\bt="e"', a):
                        cuenta['errores_cache'] += 1
                    elif re.search(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', dentro, re.S):
                        dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
                        a = sin_tipo(a)
                        cuenta['cache'] += 1
                s = estilo_de(a)
                libre = ref in ingresos and not tiene_f
                if estilos.bloqueado(s) == libre:
                    s2 = estilos.con_bloqueo(s, not libre)
                    a = con_estilo(a, s2)
                    cuenta['ingresos' if libre else 'bloqueadas'] += 1
                    s = s2
                if ref in porcentaje:
                    a = con_estilo(a, estilos.con_formato(s, 10))
                    cuenta['porcentaje'] += 1
                if ref in formato_texto:
                    a = con_estilo(a, estilos.con_formato(s, 49))
                    cuenta['texto'] += 1
                c[0], c[1] = a, dentro
            # filas con estilo propio desbloqueado
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')

        nuevo = h.xml()
        nuevo = validaciones(nuevo, VALIDACIONES.get(nombre, {}), cuenta)
        nuevo = combinar(nuevo, combinadas)
        nuevo = bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = proteger(nuevo)
        # una fórmula compartida no puede quedar sin su celda maestra
        maestras = set(re.findall(r'<f t="shared"[^>]*\bref="[^"]*"[^>]*\bsi="(\d+)"', nuevo)) | set(re.findall(r'<f t="shared"[^>]*\bsi="(\d+)"[^>]*\bref=', nuevo))
        huerfanas = set(re.findall(r'<f t="shared" si="(\d+)"/>', nuevo)) - maestras
        assert not huerfanas, (nombre, 'fórmulas compartidas sin maestra', huerfanas)
        nuevo = re.sub(r'\s+macro="[^"]*"', '', nuevo)
        if nombre in OCULTAR:
            nuevo = nuevo.replace('tabSelected="1"', 'tabSelected="0"')
        files[ruta] = nuevo.encode('utf-8')

    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')
    rels_ctrl, anclas, vml = quitar_controles(files, hojas[P])

    # Macros fuera: vbaProject.bin, su relación y su tipo; el libro pasa a ser .xlsx.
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
        elif n.startswith('xl/drawings/') and n.endswith('.vml'):
            s = files[n].decode('utf-8', 'replace')
            macros += len(re.findall(r'<x:FmlaMacro>', s))
            files[n] = re.sub(r'<x:FmlaMacro>.*?</x:FmlaMacro>', '', s, flags=re.S).encode('utf-8')
    # Imágenes que ya nadie usa (las de los controles ActiveX).
    usados = ' '.join(d.decode('utf-8', 'replace') for n, d in files.items() if n.endswith('.rels'))
    huerfanas = [n for n in files if n.startswith('xl/media/') and os.path.basename(n) not in usados]
    for n in huerfanas:
        del files[n]

    wb = files['xl/workbook.xml'].decode('utf-8')
    for nombre, ref in NOMBRES_NUEVOS.items():
        if not re.search(r'<definedName\b[^>]*\bname="%s"' % re.escape(nombre), wb):
            wb = wb.replace('</definedNames>', f'<definedName name="{nombre}">{escapar(ref)}</definedName></definedNames>')
            print(f'a) nombre definido repuesto: {nombre} = {ref}')
    for nombre in OCULTAR:
        wb = re.sub(r'(<sheet\b[^>]*\bname="%s")([^>]*/>)' % re.escape(nombre), lambda m: m.group(1) + re.sub(r'\s+state="[^"]*"', '', m.group(2)).replace('/>', ' state="hidden"/>'), wb)
    wb = re.sub(r'\s+activeTab="\d+"', '', wb)
    wb = re.sub(r'\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')
    # Solo la hoja principal queda seleccionada.
    for nombre, ruta in hojas.items():
        if nombre != P:
            files[ruta] = files[ruta].decode('utf-8').replace('tabSelected="1"', 'tabSelected="0"').encode('utf-8')

    # Los autores de los comentarios y las propiedades del archivo traen nombres de personas.
    sys.path.insert(0, os.path.dirname(AQUI))
    from quitar_nombres import limpiar_partes
    files.update(limpiar_partes(files, 'MTC'))

    escribir(salida, files, fechas)
    print(f'b) datos del ejemplo vaciados {cuenta["vaciadas"]}')
    print(f'c) celdas de ingreso desbloqueadas {cuenta["ingresos"]}; otras bloqueadas {cuenta["bloqueadas"]}; estilos de columna bloqueados {cuenta["estilos_columna"]}; hojas protegidas {len(hojas)}')
    print(f'd) celdas nuevas en la hoja principal {cuenta["nuevas"]}')
    print(f'e) relaciones de controles quitadas {rels_ctrl}; anclas de controles {anclas}; formas VML {vml}; partes de macros {quitados}; llamadas a macros {macros}; imágenes huérfanas {len(huerfanas)}')
    print(f'f) hojas ocultadas {OCULTAR}')
    print(f'g) fórmulas puestas o quitadas {cuenta["formulas"]}; constantes corregidas {cuenta["valores"]}')
    print(f'h) validaciones nuevas, cambiadas o quitadas {cuenta["listas"]}; celdas con formato % {cuenta["porcentaje"]}; con formato Texto {cuenta["texto"]}')
    print(f'i) celdas auxiliares {cuenta["auxiliares"]}')
    print(f'j) fórmulas sin valor en caché {cuenta["cache"]} (errores en caché conservados {cuenta["errores_cache"]})')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


def escribir(salida, files, fechas):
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
