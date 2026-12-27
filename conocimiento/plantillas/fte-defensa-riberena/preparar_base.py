"""Arma la ficha en blanco (base.xlsx) de la FTE «Servicio de protección en riberas de río» (defensas ribereñas, MINAGRI) a
partir del formato oficial (.xlsm, versión 1.2, R.M. N° 0115-2020-MINAGRI).

El formato oficial no se puede usar tal cual en la plataforma:
  - muestra y oculta filas con macros según contadores («Número de involucrados a analizar»…) y desbloquea con macros las
    celdas que dependen de un SI o de una elección; las macros no corren en Collabora;
  - trae textos de un caso de ejemplo (involucrados, conclusiones, comentarios del protocolo…);
  - la sensibilidad la calcula un botón (tabla de datos de Excel);
  - tiene fórmulas que se equivocan (ver FORMULAS: cada una lleva su motivo).

Este script edita el XML dentro del zip (nunca guarda con openpyxl: perdería validaciones, controles y formatos
condicionales) y deja:
  a) sin vínculos externos, nombres rotos ni calcChain (herramientas/limpiar_libro.py);
  b) las celdas de ingreso desbloqueadas y VACÍAS, y todo lo demás bloqueado. Son de ingreso las que el formato
     trae desbloqueadas (sin fórmula y en una fila visible), menos NO_SE_LLENAN y más INGRESOS;
  c) visibles las filas que las macros mostrarían, para las ALTERNATIVAS 1 y 2 (la 3 y la 4 quedan ocultas), con
     los contadores en ese máximo (MOSTRAR, CONTADORES), y las 20 fichas de «Identificación UP»;
  d) con FORMULAS corregidas (la sensibilidad, la ubicación, las acciones por código…);
  f) sin macros: el libro queda como .xlsx;
  g) con los valores en caché de la ficha EN BLANCO (opción --collabora).
El motor es el de fte-riego/preparar_base.py.

Uso:
  python preparar_base.py [FORMATO_OFICIAL.xlsm] [SALIDA.xlsx] [--collabora http://localhost:9980]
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
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'midagri', '1_FORMATO_FTE_DEFENSA_RIBERENA_MINAGRI.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')
LIMPIAR = os.path.join(CONOCIMIENTO, 'herramientas', 'limpiar_libro.py')

DG, AE, UP, INV, PO, HE, BR, AT, GE, SO, CT, ES, ML, CO, PF = (
    'DATOS GENERALES', 'AREA DE ESTUDIO', 'UNIDAD PRODUCTORA', 'INVOLUCRADOS', 'PROBLEMA-OBJETIVO', 'HORIZONTE DE EVALUACIÓN',
    'BRECHA DE SERVICIO', 'ANALISIS TÉCNICO', 'GESTIÓN', 'SOSTENIBILIDAD', 'COSTO TOTAL', 'EVALUACION SOCIAL', 'MARCO LOGICO',
    'CONCLUSIONES', 'Protocolo final')
ID, CE, BD = 'Identificación UP', 'Costos Evitados', 'Base de datos'
P = DG
XFA = 16381  # columnas auxiliares del formato (celdas enlazadas a casillas y botones: XFA a XFD)
BLOQUES_UP = 20  # fichas de «Identificación UP»: una cada 40 filas, desde la 11

# c) Filas que se muestran. En 5.01 y 5.02, lo que muestra la macro con 3 causas directas; en los costos, hasta 9 acciones
#    de infraestructura y 13 intangibles por alternativa (las listas de 5.02 no dan para más).
MOSTRAR = {
    AE: [(60, 74), (139, 158)],
    INV: [(30, 39)],
    PO: [(22, 30), (56, 73), (104, 123)],
    AT: [(59, 68), (84, 106), (119, 143), (156, 157)],
    GE: [(14, 79), (148, 165), (208, 227)],
    SO: [(27, 36)],
    CT: [(15, 66), (75, 156), (165, 194), (409, 460), (514, 553), (562, 627), (636, 661), (811, 847), (856, 901), (910, 918)],
    ES: [(18, 26), (42, 185), (256, 262), (490, 527), (568, 605)],
    ML: [(18, 23)],
    ID: [(10, 808)],
    CE: [(98, 117), (123, 142), (148, 167)],
}
# Contadores de las macros: en el máximo visible.
CONTADORES = {AE: {'K58': 15, 'Y58': 10}, INV: {'F26': 10}, PO: {'G20': 3, 'P101': 2}, SO: {'N23': 10},
              CT: {'M30': 6, 'M75': 6, 'M120': 6, 'M165': 6}, ES: {'L14': 9}}

# b) Desbloqueadas de fábrica que NO se llenan. «Costos Evitados» trae desbloqueado hasta el fondo de la hoja: sus celdas de
#    ingreso están en INGRESOS, una por una.
NO_SE_LLENAN = {
    HE: ['L16:O29'],
    GE: ['J17:X45', 'J50:X78'],
    CT: ['G411', 'G437'],
    ES: ['J27:X41', 'L42:X700'],
    CE: ['A1:P200'],
}
# b) Celdas de ingreso que el formato deja bloqueadas (las soltaba una macro).
INGRESOS = {
    AE: ['I82:I97', 'S82:S97', 'J103:J118', 'M103:M118', 'S103:S118', 'S125:S130'],
    UP: ['B48'],
    INV: ['E30:E39', 'H30:H39', 'K30:K39', 'N30:N39'],
    GE: ['H190:H194', 'H196:H200'],
    SO: ['E27:E36', 'H27:H36', 'J27:J36', 'L27:L36'],
    CT: ['F584', 'F658'],
    CO: ['B12:B15', 'B19:B23'],
    PF: ['K8', 'K10:K18', 'K20:K33', 'K35:K43'],
    CE: ['B13:B22', 'E13:E22', 'H13:H17', 'K13:K17', 'E28:F32', 'H28:H32', 'H37:H41', 'E45', 'I45', 'F68:F77', 'H68:H77', 'H83:H92',
         'F98:G117', 'F123:G142', 'F148:G167', 'C173:C177', 'G173:G177'],
}
# Celdas de prosa que conservan su encabezado de fábrica: el texto se escribe debajo de él.
ENCABEZADOS = {CO: {
    'B12': '7. Atributo 1: Que se encuentra alineado al cierre de brechas de infraestructura y/o servicios públicos.',
    'B13': '8. Atributo 2: Su contribución al bienestar de la población beneficiaria en particular y del resto de la sociedad en general.',
    'B14': '9. Atributo 3: Que asegure las condiciones para que dicho bienestar social generado sea sostenible durante la fase de funcionamiento del proyecto de inversión.',
    'B15': '10. JUICIO TÉCNICO SOBRE PROFUNDIZACIÓN DE LA INFORMACIÓN EMPLEADA EN LA ELABORACIÓN DEL ESTUDIO DE PRE INVERSIÓN',
    'B21': 'Variables críticas que pueden influir en la estimación de los costos de inversión',
    'B22': 'Las condiciones que podrían afectar la sostenibilidad del proyecto',
    'B23': 'Otros aspectos:',
}}
# Residuos de texto o valor del ejemplo en celdas que no son de ingreso.
VACIAR = {DG: ['C25']}

FORMULAS, AUXILIARES, TEXTOS = {}, {}, {}


def f(hoja, celda, formula, motivo):
    assert celda not in FORMULAS.setdefault(hoja, {}), ('fórmula repetida', hoja, celda)
    FORMULAS[hoja][celda] = (formula, motivo)


def aux(hoja, celda, formula):
    AUXILIARES.setdefault(hoja, {})[celda] = formula


# ---- Área de estudio
M_UBI = 'El ubigeo se buscaba solo por el nombre del distrito y salía mal cuando el nombre se repite en otra provincia; ahora se busca dentro de su provincia.'
for r in (19, 20, 21, 27, 28, 29):
    aux(AE, f'AD{r}', f"IFERROR(MATCH(MID(INDEX('{BD}'!$E$2:$E$222,MATCH(G{r},'{BD}'!$D$2:$D$222,0)),2,4),'{BD}'!$H$2:$H$2095,0),\"\")")
    for c, k in (('S', 1), ('W', 3)):
        f(AE, f'{c}{r}', f"IFERROR(INDEX('{BD}'!$H$2:$J$2095,$AD{r}-1+MATCH($K{r},OFFSET('{BD}'!$G$2,$AD{r}-1,0,45,1),0),{k}),\"\")", M_UBI)

# ---- Problema, objetivo y alternativas
M_COD = 'La acción se busca por su código («a 1.2»), no por el texto exacto de la lista.'
M_ORD = 'Si la alternativa no tenía acciones excluyentes, la numeración contaba las filas vacías y ninguna acción pasaba a metas ni a costos.'
for r in range(104, 134):
    f(PO, f'U{r}', f'COUNTIF($T$103:T{r},"c")', M_ORD)
    f(PO, f'AD{r}', f'COUNTIF($AC$103:AC{r},"c")', M_ORD)


def accion(c):
    return (f'IF({c}="","",IFERROR(INDEX($Q$56:$Q$88,(VALUE(MID(TRIM({c}),3,FIND(".",TRIM({c}))-3))-1)*3+VALUE(MID(TRIM({c}),FIND(".",TRIM({c}))+1,1))),MID({c},8,LEN({c})-2)))')


for alt, col in ((104, 'V'), (114, 'AE')):
    for b, c in ((104, 'F'), (114, 'J'), (124, 'N')):
        for i in range(10):
            f(PO, f'{col}{b + i}', accion(f'{c}{alt + i}'), M_COD)

# ---- Beneficios sociales
_B = [f"'{CE}'!{x}" for x in ('I63', 'N93', 'G118', 'G143', 'G168')]
_S = '+'.join(f'N({x})' for x in _B)
f(ES, 'H32', 'IF(' + _S + '=0,"",' + _S + ')',
  'Si faltaba uno de los costos evitados (por ejemplo, la rehabilitación), se borraban todos los beneficios directos y el VAN salía sin ellos.')

# ---- Brecha y costos
f(BR, 'L48', 'IFERROR(IF(AND(L43="",L45=""),G48,N(L45)+N(L43)),"")',
  'El instructivo (7.04) pide poner la capacidad actual cuando no hay optimización; vacía, la oferta y la brecha salían en blanco.')
for n, k in ((586, 578), (660, 652)):
    f(CT, f'F{n}', f'IF(L{k}="","",L{k}-N(F{n - 2}))', 'Sin aporte de los beneficiarios quedaba vacío; ahora el total se financia con fondos públicos.')

M_SOLES = 'DOLLAR usa la moneda del programa (en el editor web salía «$»); el monto se escribe siempre en soles.'
SOLES = '"S/ "&TEXT(%s,"#,##0.00")'
for r, texto, monto in (
        (24, 'Costo de la Inversión, por un monto que asciende a', 'M103'), (25, 'Costo Directo de la Inversión, por un monto que asciende a', 'M92+M47'),
        (26, 'Elaboración de Expediente Técnico, por un monto de', 'M97'), (27, 'Supervisión del Proyecto, por un monto de', 'M98'),
        (28, 'Liquidación del Proyecto, por un monto de', 'M99'), (29, 'Gestión del Proyecto, por un monto de', 'M96')):
    f(ML, f'E{r}', f"""IFERROR("- {texto} "&{SOLES % '+'.join(f"'{CT}'!{x}" for x in monto.split('+'))},"")""", M_SOLES)
f(CO, 'B9', f"""IFERROR("4. Los costos del proyecto a precios privados de la alternativa seleccionada asciende a "&{SOLES % f"'{ES}'!D261"}&",  a precios sociales a la suma de "&{SOLES % f"'{ES}'!F261"}"""
  f"""&". Con respecto a los costos de O&M debemos indicar que estos asciende a "&{SOLES % f"'{ES}'!D493"}&" a precios privados y a "&{SOLES % f"('{ES}'!F493+N('{ES}'!F519))"}&" a precios sociales.","")""", M_SOLES)
f(CO, 'B10', f"""IFERROR("5. Los indicadores de rentabilidad obtenidos para la alternativa propuesta son: Valor Actual Neto a Precios Sociales (VANS) "&{SOLES % f"'{ES}'!F648"}"""
  f"""&" y la Tasa Interna de Retorno Social (TIRS) "&ROUND('{ES}'!F649*100,2)&"%.","")""", M_SOLES)

# ---- Evaluación social: años del cuadro de beneficios y sensibilidad
# El cuadro de 12.01 numeraba sus años 1, 2, 3, 3, 4, 5… y el flujo de 12.03 los toma como 0 a 10: los beneficios caen en el año 5.
TEXTOS[ES] = {**{f'{c}31': i for i, c in enumerate('CDEFGHIJKLM')}, 'W666': 0.5}  # W666 traía 0.2 para la variación de −50 %
M_SENS = ('La sensibilidad la calculaba un botón (tabla de datos de Excel). El VAN es lineal: cada celda es el VAN base más la variación de los '
          'beneficios (todos caen en el año 5) y de la inversión (año 0). Mismo resultado.')
for i in range(7):
    for c in 'RSTUVWX':
        f(ES, f'{c}{667 + i}', f'IF(N($F$261)=0,"",$F$648+($Q{667 + i}-1)*N($H$575)/1.08^5-({c}$666-1)*N($C$578))', M_SENS)

# Indicadores para las reglas de la revisión (fuera de lo que se ve).
aux(CT, 'XFD2', 'IFERROR(ROUND(100*$M$92/$M$103,2),"")')
for r in (89, 126):
    aux(AT, f'XFD{r}', f'SUMPRODUCT(($J${r}:$J${r + 17}<>"")*($K${r}:$K${r + 17}="")*($D${r}:$D${r + 17}<>""))')
_C = [46 + 7 * i for i in range(20)]
aux(ES, 'XFD2', '+'.join(f'IF(AND(N($D${r})>0,ABS(N($C${r})-1)>0.005),1,0)' for r in _C))
aux(ID, 'XFD2', '+'.join(f'IF($D${11 + 40 * i}<>"",1,0)' for i in range(BLOQUES_UP)))   # unidades productoras con ficha

# d) Listas nuevas o cambiadas: hoja → {rango: fórmula o None (quitar)}. Las del formato traían un «-» como opción vacía.
SI_NO = '"SI,NO"'
LISTAS = {
    AE: {'G82:G97': SI_NO, 'Q82:Q97': SI_NO, 'G103:G118': SI_NO, 'Q125:Q130': SI_NO, 'Q135': '"1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20"'},
    INV: {'E30:E39': '"Cooperante,Beneficiario,Oponente,Perjudicado"'},
    ID: {k: v for i in range(BLOQUES_UP) for k, v in {
        **{f'{c}{29 + 40 * i}': '"Alto,Medio,Bajo"' for c in 'DGJ'},
        f'E{30 + 40 * i}': '"Existe Vulnerabilidad Alta,Existe Vulnerabilidad Media,Existe Vulnerabilidad Baja"',
        f'K{30 + 40 * i}': '"Existe Riesgo Alto,Existe Riesgo Medio,Existe Riesgo Bajo"'}.items()},
}
FORMATOS = {}
NOMBRES = {}
ESTILO_DE, UNIR, COLUMNAS_OCULTAS = {}, {}, {}
INGRESO_FINAL = {}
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

def expandir_compartidas(h, tocadas):
    """Si se toca una celda de un grupo de fórmulas compartidas, todo el grupo pasa a fórmulas propias."""
    from openpyxl.formula.translate import Translator
    maestras, miembros = {}, {}
    for n, (_, cs) in h.filas.items():
        for col, (a, dentro) in cs.items():
            m = re.search(r'<f\b([^>]*\bt="shared"[^>]*?)(?:/>|>(.*?)</f>)', dentro or '', re.S)
            if m:
                si = re.search(r'\bsi="(\d+)"', m.group(1)).group(1)
                ref = f'{col_letras(col)}{n}'
                miembros.setdefault(si, []).append((ref, cs[col]))
                if m.group(2):
                    maestras[si] = (ref, desescapar(m.group(2)))
    for si, lista in miembros.items():
        if not any(ref in tocadas for ref, _ in lista):
            continue
        origen, formula = maestras[si]
        for ref, c in lista:
            propia = Translator('=' + formula, origin=origen).translate_formula(ref)[1:]
            c[1] = re.sub(r'<f\b[^>]*\bt="shared"[^>]*?(?:/>|>.*?</f>)', lambda _: f'<f>{escapar(propia)}</f>', c[1], count=1, flags=re.S)


def enlazadas(files, ruta):
    """Celdas enlazadas a las casillas y botones de opción de la hoja (dibujo VML)."""
    rels = files.get(ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels', b'').decode('utf-8')
    out = set()
    for t in re.findall(r'\bTarget="([^"]+\.vml)"', rels):
        vml = files[os.path.normpath(os.path.join(os.path.dirname(ruta), t)).replace('\\', '/')].decode('utf-8', 'replace')
        for m in re.findall(r'<x:FmlaLink>(.*?)</x:FmlaLink>', vml, re.S):
            ref = m.split('!')[-1].replace('$', '').strip()
            if re.fullmatch(r'[A-Z]+\d+', ref):
                out.add(ref)
    return out


def quitar_macros(files):
    """f) vbaProject.bin, su relación, su tipo y las llamadas a macros de los controles; el libro pasa a ser .xlsx."""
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
    return quitados, macros


def recortar_lugares(h, files):
    """i) Provincias, distritos y códigos con un espacio al final («Morropón », «_0201 »): la lista rechazaba el nombre bien
    escrito y el ubigeo no salía."""
    textos = [''.join(re.findall(r'<t\b[^>]*>(.*?)</t>', si.group(1) or '', re.S))
              for si in re.finditer(r'<si>(.*?)</si>|<si/>', files['xl/sharedStrings.xml'].decode('utf-8'), re.S)]
    n = 0
    for _, cs in h.filas.values():
        for col, c in cs.items():
            if col > 8 or not re.search(r'\bt="s"', c[0]):
                continue
            t = textos[int(re.search(r'<v>(\d+)</v>', c[1]).group(1))]
            if t.strip() and t != t.strip():
                c[0], c[1] = sin_tipo(c[0]) + ' t="inlineStr"', f'<is><t>{t.strip()}</t></is>'
                n += 1
    return n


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
                             'listas_repuestas', 'auxiliares', 'estilos_columna', 'formatos', 'mostradas', 'casillas', 'textos', 'total')}
    for nombre in [x for d in (INGRESOS, NO_SE_LLENAN, FORMULAS, LISTAS, FORMATOS, AUXILIARES, VACIAR, TEXTOS, MOSTRAR, CONTADORES, ESTILO_DE, UNIR) for x in d]:
        assert nombre in hojas, ('no está la hoja', nombre)

    for nombre, ruta in hojas.items():
        xml = files[ruta].decode('utf-8')
        h = Hoja(xml)
        protegida = bool(re.search(r'<sheetProtection\b[^>]*\bsheet="(?:1|true)"', xml))
        formulas, textos = FORMULAS.get(nombre, {}), TEXTOS.get(nombre, {})
        contadores, encabezados = CONTADORES.get(nombre, {}), ENCABEZADOS.get(nombre, {})
        vaciar = set(celdas(VACIAR.get(nombre, [])))
        enlaces = enlazadas(files, ruta)
        expandir_compartidas(h, set(formulas) | set(textos) | vaciar)
        if nombre == BD:
            print('i) nombres de lugares sin el espacio final:', recortar_lugares(h, files))

        # c) filas que se muestran
        for a, b in MOSTRAR.get(nombre, []):
            for n in range(a, b + 1):
                if n in h.filas and re.search(r'\bhidden="(?:1|true)"', h.filas[n][0]):
                    at = re.sub(r'\s+hidden="[^"]*"', '', h.filas[n][0])
                    if re.search(r'\bht="0(?:\.0*)?"', at):
                        at = re.sub(r'\s+(?:ht|customHeight)="[^"]*"', '', at)
                    h.filas[n][0] = at
                    cuenta['mostradas'] += 1

        # celdas nuevas y su estilo
        modelos = {**ESTILO_DE.get(nombre, {})}
        unir = UNIR.get(nombre, [])
        for ref, m in modelos.items():
            h.celda(ref, crear=True)[0] = f' r="{ref}" s="{estilo_de(h.celda(m)[0])}"'
        for ref, fx in AUXILIARES.get(nombre, {}).items():
            c = h.celda(ref, crear=True)
            assert c[1] is None, ('la celda auxiliar ya tiene algo', nombre, ref)
            c[1] = f'<f>{escapar(fx)}</f>'
            cuenta['auxiliares'] += 1

        # b) celdas de ingreso: las desbloqueadas de fábrica, sin fórmula, visibles y primeras de su celda combinada
        combinadas = [m.group(1) for m in re.finditer(r'<mergeCell\b[^>]*\bref="([^"]+)"', xml)] + unir
        tapadas = {r for rg in combinadas for r in celdas([rg])[1:]}
        fuera = set(celdas(NO_SE_LLENAN.get(nombre, []))) | set(contadores)
        ocultas = {n for n, (at, _) in h.filas.items() if re.search(r'\bhidden="(?:1|true)"', at)}
        ingresos = set(celdas(INGRESOS.get(nombre, [])))
        assert not ingresos & tapadas, (nombre, 'celda de ingreso tapada', sorted(ingresos & tapadas)[:9])
        if protegida:
            for n, (_, cs) in h.filas.items():
                if n in ocultas:
                    continue
                for col, (a, dentro) in cs.items():
                    ref = f'{col_letras(col)}{n}'
                    if col < XFA and '<f' not in (dentro or '') and ref not in fuera and ref not in tapadas and ref not in enlaces and not estilos.bloqueado(estilo_de(a)):
                        ingresos.add(ref)
        ingresos -= set(formulas) | set(textos)
        for ref in [*ingresos, *formulas, *textos, *enlaces]:
            h.celda(ref, crear=True)
        formatos = {ref: nf for nf, rs in FORMATOS.get(nombre, {}).items() for ref in celdas(rs)}
        INGRESO_FINAL[nombre] = ingresos
        cuenta['total'] += len(ingresos)

        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{col_letras(col)}{n}'
                tiene_f = dentro is not None and '<f' in dentro
                assert not (tiene_f and ref in ingresos), (nombre, 'celda de ingreso con fórmula', ref, dentro[:120])
                if ref in formulas:
                    a, dentro = sin_tipo(a), f'<f>{escapar(formulas[ref][0])}</f>'
                    cuenta['formulas'] += 1
                elif ref in textos:
                    v = textos[ref]
                    a, dentro = (sin_tipo(a), f'<v>{v}</v>') if isinstance(v, (int, float)) else (sin_tipo(a) + ' t="inlineStr"', f'<is><t xml:space="preserve">{escapar(v)}</t></is>')
                    cuenta['textos'] += 1
                elif ref in contadores:
                    a, dentro = sin_tipo(a), f'<v>{contadores[ref]}</v>'
                elif ref in enlaces and not tiene_f:
                    a, dentro = sin_tipo(a) + ' t="b"', '<v>0</v>'
                    cuenta['casillas'] += 1
                elif ref in encabezados:
                    a, dentro = sin_tipo(a) + ' t="inlineStr"', f'<is><t xml:space="preserve">{escapar(encabezados[ref])}</t></is>'
                    cuenta['textos'] += 1
                elif (ref in vaciar or ref in ingresos) and dentro is not None:
                    a, dentro = sin_tipo(a), None
                    cuenta['vaciadas'] += 1
                elif tiene_f and col < 16384:
                    # g) sin valor en caché (salvo errores: línea de base de «errores de fábrica»)
                    if re.search(r'\bt="e"', a):
                        cuenta['errores_cache'] += 1
                    elif re.search(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', dentro, re.S):
                        dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
                        a = sin_tipo(a)
                        cuenta['cache'] += 1
                s = estilo_de(a)
                libre = ref in ingresos or ref in enlaces
                if col < XFA or ref in enlaces:
                    if estilos.bloqueado(s) == libre:
                        s = estilos.con_bloqueo(s, not libre)
                        a = con_estilo(a, s)
                        cuenta['ingresos' if libre else 'bloqueadas'] += 1
                if ref in formatos:
                    a = con_estilo(a, estilos.con_formato(s, formatos[ref]))
                    cuenta['formatos'] += 1
                c[0], c[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)  # filas con estilo propio desbloqueado
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')

        nuevo = listas(h.xml(), LISTAS.get(nombre, {}), ingresos, cuenta)
        nuevo = bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = proteger(nuevo)
        if unir:
            m = re.search(r'<mergeCells\b[^>]*>', nuevo)
            total = len(re.findall(r'<mergeCell\b', nuevo)) + len(unir)
            nuevo = nuevo[:m.start()] + f'<mergeCells count="{total}">' + nuevo[m.end():].replace('</mergeCells>', ''.join(f'<mergeCell ref="{r}"/>' for r in unir) + '</mergeCells>', 1)
        if nombre in COLUMNAS_OCULTAS:
            a, b = COLUMNAS_OCULTAS[nombre]
            cols = re.search(r'<cols>(.*?)</cols>', nuevo, re.S)
            previas = [x for x in re.findall(r'<col\b[^>]*/>', cols.group(1)) if int(re.search(r'\bmin="(\d+)"', x).group(1)) < a]
            previas = [re.sub(r'\bmax="(\d+)"', lambda m: f'max="{min(int(m.group(1)), a - 1)}"', x) for x in previas]
            nuevo = nuevo.replace(cols.group(0), f'<cols>{"".join(previas)}<col min="{a}" max="{b}" width="9" hidden="1" customWidth="1"/></cols>', 1)
        maestras = {re.search(r'\bsi="(\d+)"', t).group(1) for t in re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo) if ' ref="' in t}
        huerfanas = {re.search(r'\bsi="(\d+)"', t).group(1) for t in re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo)} - maestras
        assert not huerfanas, (nombre, 'fórmulas compartidas sin maestra', huerfanas)
        nuevo = re.sub(r'\s+macro="[^"]*"', '', nuevo)
        nuevo = re.sub(r'\s+tabSelected="[01]"', '', nuevo)
        if nombre == P:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')

    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')
    quitados, macros = quitar_macros(files)

    wb = files['xl/workbook.xml'].decode('utf-8')
    for n, ref in NOMBRES.items():
        wb, veces = re.subn(r'(<definedName\b[^>]*\bname="%s"[^>]*>)[^<]*(</definedName>)' % re.escape(n), lambda m: m.group(1) + escapar(ref) + m.group(2), wb)
        assert veces, ('no está el nombre', n)
    wb = re.sub(r'\s+activeTab="\d+"|\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<workbookView\b', f'<workbookView activeTab="{list(hojas).index(P)}"', wb, count=1)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+(?:fullCalcOnLoad|calcMode|iterate)="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    escribir(salida, files, fechas)
    print(f'b) celdas de ingreso {cuenta["total"]} en {sum(1 for v in INGRESO_FINAL.values() if v)} hojas (estaban bloqueadas {cuenta["ingresos"]}); '
          f'bloqueadas {cuenta["bloqueadas"]}; vaciadas {cuenta["vaciadas"]}; casillas sin marcar {cuenta["casillas"]}')
    print(f'c) filas mostradas {cuenta["mostradas"]}')
    print(f'd) fórmulas puestas o corregidas {cuenta["formulas"]}; auxiliares {cuenta["auxiliares"]}; textos {cuenta["textos"]}; formatos {cuenta["formatos"]}')
    print(f'e) celdas con lista {cuenta["listas"]}; validaciones rotas quitadas {cuenta["listas_rotas"]}; listas repuestas {cuenta["listas_repuestas"]}')
    print(f'f) partes de macros {quitados}; llamadas a macros {macros}')
    print(f'g) fórmulas sin valor en caché {cuenta["cache"]} (errores en caché conservados {cuenta["errores_cache"]})')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


def escribir(salida, files, fechas):
    # Las propiedades del archivo y la carpeta de guardado traen nombres de personas.
    sys.path.insert(0, os.path.dirname(AQUI))
    from quitar_nombres import limpiar_partes
    files.update(limpiar_partes(files, 'MIDAGRI'))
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
