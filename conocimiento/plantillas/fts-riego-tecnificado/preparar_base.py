"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Excel oficial de la Ficha Técnica Específica Simplificada
«Mejoramiento del Sistema de Riego Parcelario (Riego Tecnificado)» (fuentes/midagri/1_FORMATO_FTS_RIEGO_TECNIFICADO_MINAGRI.xlsm,
R.M. N° 0044-2018-MINAGRI).

El Excel oficial viene lleno con un proyecto de ejemplo y con el cálculo hídrico (Oferta, Kc, Demanda, Balance) en hojas ocultas
que se abrían con macros. Hace, en este orden:

  a) limpiar_libro.py: quita los vínculos a otro libro («Balance Hídrico», «FyE Costos») y los nombres rotos.
  b) Quita las macros, los botones y cuatro hojas ocultas con borradores que ninguna otra hoja usa (con #REF! y nombres de personas).
     Las hojas numeradas van primero; las del cálculo hídrico quedan a la vista, detrás.
  c) Vacía los datos del ejemplo y deja escribir solo en las celdas de ingreso (INGRESOS) y en las que traen un valor de fábrica
     que se puede cambiar (EDITABLES).
  d) Corrige las fórmulas del formato (FORMULAS: cada una con su motivo).
  e) Listas desplegables como validaciones corrientes, y las que faltaban.
  f) Celdas auxiliares (columna XFD) para las reglas de revisión de plantilla.json.
  g) Erratas de los rótulos; textos del ejemplo fuera también de los textos compartidos y de los gráficos.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import re
import sys
import tempfile
import zipfile
from xml.parsers.expat import ParserCreate

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_ciai', os.path.join(AQUI, '..', 'fte-ciai', 'preparar_base.py'))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
celdas, escapar, letras, numero = H.celdas, H.escapar, H.col_letras, H.col_num

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'midagri', '1_FORMATO_FTS_RIEGO_TECNIFICADO_MINAGRI.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')

P, BAL, COS, BEN, SOS = '1. Identificación', '2. Balance Hídrico', '3. Costos', '4. Beneficios', '5. Sostenibilidad'
OFE, KC, DEM, BHI, SEL = 'Oferta', 'Kc', 'Demanda', 'Balance', 'Selección de Datos'
ORDEN = [P, BAL, COS, BEN, SOS, OFE, KC, DEM, BHI, SEL]
QUITAR = ['Ficha Mejoramiento Sist Riego', 'Ficha Automática', 'Datos', 'Ppto Ref']
AREA_IMPRESION = {P: "$A$1:$J$183", BAL: '$B$2:$J$156', COS: '$B$2:$J$135', BEN: '$B$2:$L$105', SOS: '$B$2:$J$94',
                  OFE: '$C$3:$S$17', KC: '$C$2:$O$79', DEM: '$B$6:$R$99', BHI: '$B$3:$Q$30'}
MESES = [letras(c) for c in range(numero('D'), numero('O') + 1)]     # Kc: D..O
MES_O = [letras(c) for c in range(numero('G'), numero('R') + 1)]                   # Oferta: G..R
MES_D = [letras(c) for c in range(numero('F'), numero('Q') + 1)]                   # Demanda y Balance: F..Q
CULTIVO = 'CDEF'                                                                   # columnas de la cédula en la hoja 2
ANIOS = [letras(c) for c in range(numero('C'), numero('L') + 1)]                   # Beneficios: C..L = años 1 a 10
q = lambda h: f"'{h}'!"  # noqa: E731

# ---------------------------------------------------------------- celdas que se llenan
INGRESOS = {
    P: ['G10', 'G18', 'B23', 'E23', 'G23', 'E35', 'E37', 'E39', 'E41', 'I41', 'E43', 'I43', 'E48', 'E50', 'E52', 'E54', 'I54', 'E56',
        'E63:E66', 'F70', 'H70', 'J70', 'E71:E73', 'C77', 'E77', 'G77', 'I77', 'B82:G85', 'E90:E95', 'F96', 'H96', 'C102:G107', 'B117', 'B122',
        'D140', 'F140', 'H140', 'J140', 'D141:D143', 'D147', 'F147', 'H147', 'J147', 'D148:D150', 'B157', 'B162', 'G162:I162', 'B163', 'G163:I163',
        'B174:B177', 'D174:G177', 'I174:I177', 'D182', 'D183'],
    BAL: ['G10', 'B13', 'G17', 'G18', 'F29', 'I29', 'E30', 'E34', 'D51', 'E58', 'E59', 'C61:F74', 'D77', 'E81:E83', 'E85:E87', 'C90:F103', 'D106',
          'B149', 'B152', 'B155'],
    COS: ['C11', 'H20', 'D22:D36', 'F22:G36', 'J22:J30', 'D38', 'G38', 'F39:G40', 'C43', 'C45', 'I52:J55', 'J64', 'D79', 'D88:I91', 'G107', 'G109',
          'C117:C119', 'H117:H119', 'D125', 'D127:D128', 'D131', 'D134:D135', 'I127:I128', 'I131', 'I134:I135'],
    BEN: ['C14:G17', 'C20:G20', 'C49:G52', 'C55:G55', *(x for r in (25, 35, 61, 71) for x in (f'B{r}', f'C{r + 1}:L{r + 3}', f'C{r + 6}:L{r + 6}'))],
    SOS: ['B11', 'E16:F17', 'C23:C24', 'D29:E42', 'J29:J42', 'C50:C51', 'C57:C59', 'F57:F59', 'J57:J59', 'C61:C63', 'F61:F63', 'J61:J63', 'E86'],
    OFE: ['G7:R7', 'G9:R10', 'G13:R13'],
    KC: ['D19:O22', 'D48:O51'],
    DEM: ['F10:Q10', 'F13:Q13'],
}
# Traen un valor o una fórmula de fábrica que la persona puede cambiar; el llenado no las toca.
EDITABLES = {
    P: ['G14', 'G16', 'B182', 'B183'],
    BAL: ['B23'],
    COS: ['B11', 'J31:J40', 'C120', 'H120', 'D126', 'I125:I126'],
    SOS: ['B16:B17'],
    DEM: ['D31'],
}
# Datos del ejemplo en celdas que no se llenan.
VACIAR = {KC: celdas(['C40:O40', 'C52:O52', 'C66:O66', 'C78:O78']), DEM: celdas(['X6:AI106'])}

# ---------------------------------------------------------------- fórmulas
FORMULAS, MOTIVOS = {}, {}


def pon(hoja, ref, formula, motivo):
    assert ref not in FORMULAS.setdefault(hoja, {}), (hoja, ref)
    FORMULAS[hoja][ref] = formula
    MOTIVOS.setdefault(motivo, []).append(f'{hoja}!{ref}')


# --- 1. Kc: la cédula y las áreas se escribían dos veces (hoja 2 y Kc) y la demanda usaba la de Kc, sin mirar la de la hoja 2.
M = 'las áreas y los cultivos de Kc salen de la cédula de la hoja 2 (14 y 15); antes se escribían otra vez y podían no coincidir'
_es = lambda k, m: f"AND({q(BAL)}{k}$90<>\"\",{q(BAL)}{k}$90={q(BAL)}$E${m})"  # noqa: E731
for j, k in enumerate(CULTIVO):
    pon(KC, f'C{8 + j}', f"IF({q(BAL)}{k}62=\"\",\"\",{q(BAL)}{k}62)", M)
    pon(KC, f'C{19 + j}', f'C{8 + j}', M)
    pon(KC, f'C{48 + j}', f"IF({q(BAL)}{k}91=\"\",\"\",{q(BAL)}{k}91)", M)
    for ini, m in ((36, 82), (62, 86)):
        pon(KC, f'C{ini + j}', f"IF({_es(k, m)},{q(BAL)}{k}91,\"\")", M)
    pon(KC, f'C{74 + j}', f'C{62 + j}', M)
    for n, c in enumerate(MESES):
        pon(KC, f'{c}{8 + j}', f"{q(BAL)}{k}{63 + n}", M)
        for ini, m in ((36, 82), (62, 86)):
            pon(KC, f'{c}{ini + j}', f"IF({_es(k, m)},{q(BAL)}{k}{92 + n},0)", M)
        pon(KC, f'{c}{74 + j}', f'IF($C{74 + j}="",0,{c}{48 + j})', 'el Kc de cada cultivo con proyecto se escribe una sola vez (filas 48 a 51), sea cual sea su método')
for c in MESES:
    for sub, a, b, n in ((12, 8, 19, 4), (41, 36, 48, 5), (67, 62, 74, 5)):
        pon(KC, f'{c}{b + n}', f"IF({c}{sub}>0,({'+'.join(f'{c}{a + i}*{c}{b + i}' for i in range(n))})/{c}{sub},0)", 'en los meses sin área cultivada daba #DIV/0!')

# --- 2. Demanda: la eficiencia con proyecto se escribía aparte.
for c, r in (('F50', 83), ('F81', 87)):
    pon(DEM, c, f"{q(BAL)}E{r}/100", 'la eficiencia con proyecto sale de 15.2; estaba escrita aparte (75 % y 90 % fijos)')
for c in MES_D:
    for tot, net, ef in ((16, 14, 15), (51, 49, 50), (82, 80, 81)):
        pon(DEM, f'{c}{tot}', f'IF({c}{ef}>0,{c}{net}/{c}{ef},0)', 'con la eficiencia en blanco daba #DIV/0!')
# --- 3. Oferta: «(f / g)» era un 6 escrito a mano.
for c in MES_O:
    pon(OFE, f'{c}14', f'IF({c}13>0,ROUND({c}12/{c}13,0),0)', 'el número de riegos al mes es días del mes entre frecuencia, como en 14.2; era un 6 escrito')
    pon(OFE, f'{c}16', f'IF({c}10>0,{c}15/{c}10,0)', 'con el área en blanco daba #DIV/0!')
for r in range(37, 49):
    pon(BAL, f'F{r}', f'IF(D{r}>0,C{r}*3.6*ROUND(I{r}/D{r},0)*E{r},0)', 'con la frecuencia en blanco daba #DIV/0!')

# --- 4. Costos
pon(COS, 'F54', 'H39', 'tomaba el costo unitario de la capacitación y no su costo (meta por costo unitario)')
pon(COS, 'F55', 'H40', 'tomaba el costo unitario de la asistencia técnica y no su costo (meta por costo unitario)')
M = 'el 80 % público de las obras parcelarias estaba fijo; el Reglamento de la Ley N° 32437 (art. 45) permite hasta 100 % a productores con 2 ha o menos'
pon(COS, 'G64', 'G57+IF(J64="",0.8,J64)*H57', M)
pon(COS, 'G65', 'H57*(1-IF(J64="",0.8,J64))', M)
M = 'en la ficha en blanco daba #DIV/0!'
for ref, f in {'H63': 'G63/G63', 'H64': 'G64/G63', 'H65': 'G65/G63', 'G67': f"G63/{q(BAL)}E57", 'G68': 'G67*H64', 'G69': 'H65*G67', 'H67': 'G67/G67', 'H68': 'G68/G67',
               'H69': 'G69/G67', 'G74': f"G63/{q(P)}D148"}.items():
    pon(COS, ref, f'IFERROR({f},0)', M)
M = 'el gasto de impulsión se calculaba a mano con los datos de abajo'
for a, c in (('C', 'D'), ('H', 'I')):
    pon(COS, f'{a}120', f'{c}127*{c}128*({c}126*{c}131+{c}125*{c}134*{c}135)', M)
pon(COS, 'D126', f"D125*{q(SEL)}C103", M)

# --- 5. Beneficios
S_ = lambda r: f'SUM(C{r}:G{r})'  # noqa: E731


def vale(r, c):
    """El valor de un año de los cultivos permanentes: si está en blanco, el último que se escribió antes."""
    return f'C{r}' if c == 'C' else f'INDEX($C{r}:{c}{r},1,MAX(1,SUMPRODUCT(MAX(($C{r}:{c}{r}<>"")*(COLUMN($C{r}:{c}{r})-2)))))'


M = 'los datos de los años siguientes se copiaban con una fórmula en la celda que se llena; ahora un año en blanco repite el valor del anterior'
for r in (25, 35, 61, 71):
    for c in ANIOS:
        pon(BEN, f'{c}{r + 4}', f'{vale(r + 1, c)}*{vale(r + 2, c)}*{vale(r + 3, c)}', M)
        pon(BEN, f'{c}{r + 7}', f'{c}{r + 4}-{vale(r + 1, c)}*{vale(r + 6, c)}', M)
for n, c in enumerate(ANIOS):
    f = 89 + n
    M = 'solo sumaba dos de los cinco cultivos estacionales y, sin proyecto, uno de los dos permanentes'
    pon(BEN, f'Q{f}', f'{S_(18)}+{c}29+{c}39', M)
    pon(BEN, f'R{f}', f'{S_(53)}+{c}65+{c}75', M)
    pon(BEN, f'U{f}', f'{S_(21)}+{c}32+{c}42', M)
    pon(BEN, f'V{f}', f'{S_(56)}+{c}68+{c}78', M)
    pon(BEN, f'D{f}', f"{q(COS)}$H$121-{q(COS)}$C$121+IF({q(COS)}$G$109={n + 1},{q(COS)}$G$107,0)",
        'apuntaba a otro libro, y ponía la reposición siempre en el año 5 aunque 21 dijera otro')
pon(BEN, 'D88', f"{q(COS)}G63", 'apuntaba a otro libro')
pon(BEN, 'C104', 'IFERROR(IRR(E88:E98),"")', 'en la ficha en blanco daba error')
pon(BEN, 'C105', 'IFERROR(NPV(C85,E89:E98)/(-E88),"")', 'en la ficha en blanco daba error')
# --- 6. Rótulos con el método elegido
M = 'el formato solo tenía aspersión y goteo; el rótulo sigue ahora al método de 15.2'
for hoja, ref, antes, m, n in ((KC, 'C30', '', 82, 1), (KC, 'C56', '', 86, 2), (DEM, 'B41', 'CÁLCULO DE LA DEMANDA HÍDRICA ""CON PROYECTO"" - ', 82, 1),
                               (DEM, 'B72', 'CÁLCULO DE LA DEMANDA HÍDRICA ""CON PROYECTO"" - ', 86, 2)):
    pon(hoja, ref, (f'"{antes}"&' if antes else '') + f"IF({q(BAL)}E{m}=\"\",\"MÉTODO {n}\",{q(BAL)}E{m})", M)

VALORES = {
    COS: {'I64': '% público de las obras parcelarias (en blanco: 80 %)'},
    KC: {'C15': 'DETERMINACIÓN DEL Kc PONDERADO (los cultivos y las áreas salen de 15.1)',
         'C44': 'DETERMINACIÓN DEL Kc PONDERADO (escribe aquí el Kc de los cuatro cultivos con proyecto, sea cual sea su método)'},
    BEN: {'B23': 'CULTIVOS PERMANENTES (un año en blanco repite el valor del año anterior)', 'B59': 'CULTIVOS PERMANENTES (un año en blanco repite el valor del año anterior)'},
}
# Celda sin estilo propio → la celda del formato cuyo estilo toma.
ESTILOS = {COS: {'J64': 'D88', 'I64': 'B75'}}

# ---------------------------------------------------------------- celdas auxiliares de las reglas de revisión ("" = no aplica)
_f = lambda ref: f'{q(BAL)}{ref}'  # noqa: E731
_dif = lambda n, a, cab, ini, fin: (f"IF(OR({n}=\"\",{a}=\"\",COUNTIF({_f(cab)},{n})=0),\"\",ROUND({a}-MAX(INDEX({_f(f'$C${ini}:$F${fin}')},0,MATCH({n},{_f(cab)},0))),2))")  # noqa: E731
AUXILIARES = {
    P: {
        'XFD148': 'IF(OR(D141="",D148=""),"",D148-D141)', 'XFD149': 'IF(OR(D142="",D149=""),"",D149-D142)',   # población objetivo sobre la afectada
        'XFD162': 'IF(OR(G162="",H162=""),"",H162-G162)', 'XFD163': 'IF(OR(G163="",H163=""),"",H163-G163)',   # meta menos valor actual
    },
    BAL: {
        'XFD57': 'IF(OR(E57=0,E81=""),"",ROUND(E81+E85-E57,2))',                         # áreas por método = área a beneficiar
        'XFD62': 'IF(E57=0,"",ROUND(MAX(G63:G74)-E57,2))',                               # área de un mes, sin proyecto
        'XFD91': 'IF(E57=0,"",ROUND(MAX(G92:G103)-E57,2))',                              # área de un mes, con proyecto
        'XFD90': 'SUMPRODUCT((C91:F91<>"")*(C90:F90<>E82)*(C90:F90<>E86))',              # cultivos con un método que no es ninguno de los dos de 15.2
        'XFD82': 'IF(AND(E82<>"",E82=E86),1,"")',
        'XFD83': 'IF(E83="","",E83)', 'XFD87': 'IF(E87="","",E87)', 'XFD59': 'IF(E59="","",E59)',
        'XFD34': f'IF(OR(E34="",MAX({OFE}!G7:R7)=0),"",ROUND(MAX({OFE}!G7:R7)-E34,3))',  # caudal de un mes sobre el autorizado
        'XFD131': 'IF(OR(F49=0,H104=0),"",ROUND(MIN(C131:C142),0))',                     # peor mes del balance con proyecto
    },
    OFE: {'XFD11': 'IFERROR(ROUND(MAX(' + ','.join(f'IF({c}13>0,{c}11/{c}13,0)' for c in MES_O) + '),1),"")'},  # horas de riego por día
    COS: {
        **{f'XFD{r}': f'IF(SUM(D{r}:I{r})=0,"",ROUND(SUM(D{r}:I{r}),4))' for r in range(88, 92)},
        **{f'XFD{r}': f'IF(OR(I{r}="",J{r}=""),"",J{r}-I{r})' for r in range(52, 56)},
        'XFD64': f"IF(OR(H57=0,{q(P)}D148=\"\"),\"\",IF(J64=\"\",0.8,J64)*H57/{q(P)}D148)",  # aporte público a las obras parcelarias por familia
        'XFD107': 'IF(AND(G107>0,G109=""),1,"")',
    },
    BEN: {
        **{f'XFD{14 + j}': _dif(f'{c}14', f'{c}15', '$C$62:$F$62', 63, 74) for j, c in enumerate('CDEFG')},
        **{f'XFD{49 + j}': _dif(f'{c}49', f'{c}50', '$C$91:$F$91', 92, 103) for j, c in enumerate('CDEFG')},
        'XFD25': _dif('B25', 'C26', '$C$62:$F$62', 63, 74), 'XFD35': _dif('B35', 'C36', '$C$62:$F$62', 63, 74),
        'XFD61': _dif('B61', 'C62', '$C$91:$F$91', 92, 103), 'XFD71': _dif('B71', 'C72', '$C$91:$F$91', 92, 103),
        'XFD103': 'IF(OR(C89=0,D88=0),"",C103)',
    },
}

# ---------------------------------------------------------------- listas (las demás son las del formato)
METODOS = '"ASPERSIÓN,MICROASPERSIÓN,GOTEO,EXUDACIÓN,MULTICOMPUERTAS,MANGAS,CALIFORNIANO"'
MARCA = '"X"'
LISTAS = {
    P: {'F96': MARCA, 'H96': MARCA, 'E72': '"Costa,Sierra,Selva"', 'G82:G85': '"B,R,M"'},
    BAL: {'G10': '"10,15"', 'F29': '"SI,NO"', 'I29': '"SI,NO"', 'E82': METODOS, 'E86': METODOS, 'C90:F90': METODOS},
    SOS: {'C23:C24': MARCA, 'C50:C51': MARCA, 'D29:D42': '"BAJO,MEDIO,ALTO"'},
}

# ---------------------------------------------------------------- erratas de los rótulos y de las listas
TEXTOS = {
    'Descipción de la situación actual': 'Descripción de la situación actual', 'No comtempla': 'No contempla', 'Revestimiento con geomenbrana': 'Revestimiento con geomembrana',
    'Canal de mamposteria': 'Canal de mampostería', 'Tuberia de': 'Tubería de', 'asperión semifijo': 'aspersión semifijo', 'promerio': 'promedio', 'Tarfia de': 'Tarifa de',
    'Ubicación Hidrografica': 'Ubicación Hidrográfica', 'Vias de Acceso': 'Vías de Acceso', 'Organo Técnico': 'Órgano Técnico', 'Efectos Indirectas': 'Efectos Indirectos',
    'Caracteristicas (*)': 'Características (*)', 'PROFESION:': 'PROFESIÓN:', 'Medida en la punto de toma': 'Medida en el punto de toma',
    '>Rio<': '>Río<',
}
QUEDAN = ('LOCROJA', 'Locroja', 'TORERO', 'CANTELLA', 'CUETO', 'HUANCAVELICA', 'Huambasi')  # restos del ejemplo que no pueden quedar en el libro


def quitar_hojas(files, hojas):
    """b) Fuera los borradores; las hojas numeradas, primero; todas a la vista menos la de listas."""
    wb, rels = files['xl/workbook.xml'].decode('utf-8'), files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    etiquetas = {}
    for nombre in list(hojas):
        t = re.search(r'<sheet\b[^>]*name="' + re.escape(escapar(nombre)) + r'"[^>]*/>', wb).group(0)
        if nombre in QUITAR:
            rid = re.search(r'r:id="([^"]+)"', t).group(1)
            rels = re.sub(rf'<Relationship\b[^>]*\bId="{rid}"[^>]*/>', '', rels)
            ruta = hojas.pop(nombre)
            del files[ruta]
            files.pop(ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels', None)
        else:
            etiquetas[nombre] = re.sub(r'\s+state="[^"]*"', '', t) if nombre != SEL else t
    assert set(etiquetas) == set(ORDEN), set(etiquetas) ^ set(ORDEN)
    wb = re.sub(r'<sheets>.*?</sheets>', lambda m: '<sheets>' + ''.join(etiquetas[n] for n in ORDEN) + '</sheets>', wb, flags=re.S)
    nombres = ''.join(f'<definedName name="_xlnm.Print_Area" localSheetId="{k}">\'{escapar(n)}\'!{AREA_IMPRESION[n]}</definedName>' for k, n in enumerate(ORDEN) if n in AREA_IMPRESION)
    wb = re.sub(r'<definedNames>.*?</definedNames>', lambda m: f'<definedNames>{nombres}</definedNames>', wb, flags=re.S)
    files['xl/workbook.xml'], files['xl/_rels/workbook.xml.rels'] = wb.encode('utf-8'), rels.encode('utf-8')


def quitar_partes(files, hojas):
    """Botones, fotos del ejemplo, macros, impresoras y todo lo que ya nadie usa: se recorre el libro desde sus relaciones."""
    for nombre, ruta in hojas.items():
        rel = ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels'
        if rel in files:
            patron = r'<Relationship\b[^>]*Type="[^"]*/(?:printerSettings|ctrlProp|vmlDrawing' + ('' if nombre == BAL else '|drawing|image') + r')"[^>]*/>'
            files[rel] = re.sub(patron, '', files[rel].decode('utf-8')).encode('utf-8')
        s = re.sub(r'(<pageSetup\b[^>]*?)\s+r:id="[^"]*"', r'\1', files[ruta].decode('utf-8'))
        k = s.index('</sheetData>')
        resto = re.sub(r'<legacyDrawing\b[^>]*/>', '', s[k:])
        if '<controls>' in resto:
            resto = re.sub(r'<mc:AlternateContent\b.*</mc:AlternateContent>', '', resto, flags=re.S)
        s = s[:k] + resto
        files[ruta] = (s if nombre == BAL else re.sub(r'<drawing\b[^>]*/>', '', s)).encode('utf-8')
    rel = files[hojas[BAL].replace('worksheets/', 'worksheets/_rels/') + '.rels'].decode('utf-8')
    dib = 'xl/drawings/' + re.search(r'drawings/(drawing\d+\.xml)"', rel).group(1)
    s = files[dib].decode('utf-8')
    botones = [m for m in re.findall(r'<xdr:twoCellAnchor\b.*?</xdr:twoCellAnchor>', s, re.S) if 'graphicFrame' not in m]
    assert len(botones) == 2, len(botones)
    for b in botones:
        s = s.replace(b, '')
    files[dib] = s.encode('utf-8')
    wr = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    files['xl/_rels/workbook.xml.rels'] = re.sub(r'<Relationship\b[^>]*Type="[^"]*/(?:vbaProject|externalLink|calcChain)"[^>]*/>', '', wr).encode('utf-8')
    usadas, cola = {'[Content_Types].xml', '_rels/.rels'}, ['_rels/.rels']
    while cola:
        rel = cola.pop()
        base = os.path.dirname(os.path.dirname(rel))
        for t in re.findall(r'<Relationship\b[^>]*>', files[rel].decode('utf-8')):
            if 'TargetMode="External"' in t:
                continue
            d = re.search(r'\bTarget="([^"]+)"', t).group(1)
            d = d.lstrip('/') if d.startswith('/') else os.path.normpath(os.path.join(base, d)).replace('\\', '/')
            if d in usadas or d not in files:
                continue
            usadas.add(d)
            r = f'{os.path.dirname(d)}/_rels/{os.path.basename(d)}.rels'
            if r in files:
                usadas.add(r)
                cola.append(r)
    for n in [n for n in files if n not in usadas]:
        del files[n]
    for n in [n for n in files if n.startswith('xl/charts/chart')]:  # los números del ejemplo, guardados en el gráfico
        files[n] = re.sub(r'<c:pt\b.*?</c:pt>', '', files[n].decode('utf-8'), flags=re.S).encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    ct = re.sub(r'<Override\b[^>]*PartName="/([^"]+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in files else '', ct)
    ct = ct.replace('application/vnd.ms-excel.sheet.macroEnabled.main+xml', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml')
    files['[Content_Types].xml'] = ct.encode('utf-8')
    if 'docProps/app.xml' in files:  # nombraba las hojas quitadas
        files['docProps/app.xml'] = (b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                                     b'<Application>Microsoft Excel</Application></Properties>')
    core = files['docProps/core.xml'].decode('utf-8')
    files['docProps/core.xml'] = re.sub(r'(<dc:creator>|<cp:lastModifiedBy>)[^<]*', r'\1MIDAGRI', core).encode('utf-8')


def textos(files, hojas, cuenta):
    """g) Erratas; los textos que ya ninguna celda usa (nombres de personas del ejemplo) se vacían sin mover los demás."""
    ss = files['xl/sharedStrings.xml'].decode('utf-8')
    usados = {int(v) for ruta in hojas.values() for v in re.findall(r'<c\b[^>]*\bt="s"[^>]*><v>(\d+)</v>', files[ruta].decode('utf-8'))}
    k = -1

    def uno(m):
        nonlocal k
        k += 1
        if k not in usados:
            cuenta['textos_quitados'] += 1
            return '<si><t/></si>'
        return m.group(0)
    ss = re.sub(r'<si>.*?</si>|<si/>', uno, ss, flags=re.S)
    for mal, bien in TEXTOS.items():
        assert mal in ss, ('no está el texto', mal)
        cuenta['textos'] += ss.count(mal)
        ss = ss.replace(mal, bien)
    files['xl/sharedStrings.xml'] = ss.encode('utf-8')


def preparar(fuente, salida):
    tmp = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
    tmp.close()
    try:
        print('a) limpiar_libro:', H.limpiar(fuente, tmp.name))
        with zipfile.ZipFile(tmp.name) as z:
            files = {n: z.read(n) for n in z.namelist()}
            fechas = {i.filename: i.date_time for i in z.infolist()}
    finally:
        os.unlink(tmp.name)
    hojas = H.hojas_del_libro(files)
    quitar_hojas(files, hojas)
    estilos = H.Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = dict.fromkeys(('vaciadas', 'desbloqueadas', 'bloqueadas', 'formulas', 'agregadas', 'listas', 'listas_rotas', 'listas_repuestas',
                            'auxiliares', 'combinadas', 'estilos_columna', 'textos', 'textos_quitados'), 0)
    for nombre, ruta in hojas.items():
        xml = files[ruta].decode('utf-8')
        h = H.Hoja(xml)
        ingresos, editables = set(celdas(INGRESOS.get(nombre, []))), set(celdas(EDITABLES.get(nombre, [])))
        libres, vaciar = ingresos | editables, set(VACIAR.get(nombre, []))
        valores, formulas = VALORES.get(nombre, {}), FORMULAS.get(nombre, {})
        assert not ingresos & editables, (nombre, 'ingreso y editable', ingresos & editables)
        assert not ingresos & (set(valores) | set(formulas)), (nombre, 'ingreso con fórmula', ingresos & (set(valores) | set(formulas)))
        assert not vaciar & (set(valores) | set(formulas) | ingresos), (nombre, 'vaciar', vaciar & (set(valores) | set(formulas)))
        for m in re.finditer(r'<mergeCell\b[^>]*\bref="([^"]+)"', xml):
            tapadas = set(celdas([m.group(1)])[1:]) & (libres | set(formulas) | set(valores))
            assert not tapadas, (nombre, 'tapada por', m.group(1), tapadas)
        for ref, f in AUXILIARES.get(nombre, {}).items():
            c = h.celda(ref, crear=True)
            assert c[1] is None, ref
            c[1] = f'<f>{escapar(f)}</f>'
            cuenta['auxiliares'] += 1
        for ref in [*libres, *formulas, *valores]:
            h.celda(ref, crear=True)
        for ref, de in ESTILOS.get(nombre, {}).items():
            c = h.celda(ref)
            c[0] = H.con_estilo(c[0], H.estilo_de(h.celda(de)[0]))
        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{letras(col)}{n}'
                if ref in formulas:
                    cuenta['formulas' if dentro and '<f' in dentro else 'agregadas'] += 1
                    a, dentro = H.sin_tipo(a), f'<f>{escapar(formulas[ref])}</f>'
                elif ref in valores:
                    a, dentro = H.sin_tipo(a) + ' t="inlineStr"', f'<is><t>{escapar(valores[ref])}</t></is>'
                elif ref in ingresos or ref in vaciar:
                    cuenta['vaciadas'] += bool(dentro)
                    a, dentro = H.sin_tipo(a), None
                elif dentro is not None and '<f' in dentro and col < 16384:
                    dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
                    a = H.sin_tipo(a)
                    assert not re.search(r'#REF!|\[\d+\]', dentro), (nombre, ref, dentro)
                s, libre = H.estilo_de(a), ref in libres
                if estilos.bloqueado(s) == libre:
                    a = H.con_estilo(a, estilos.con_bloqueo(s, not libre))
                    cuenta['desbloqueadas' if libre else 'bloqueadas'] += 1
                c[0], c[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')
        nuevo = H.listas(h.xml(), LISTAS.get(nombre, {}), libres, cuenta)
        nuevo = H.proteger(H.bloquear_columnas_y_filas(nuevo, estilos, cuenta))
        compartidas = re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo)
        maestras = {re.search(r'\bsi="(\d+)"', t).group(1) for t in compartidas if ' ref="' in t}
        assert not {re.search(r'\bsi="(\d+)"', t).group(1) for t in compartidas} - maestras, (nombre, 'fórmulas compartidas sin maestra')
        nuevo = re.sub(r'\s+macro="[^"]*"|\s+tabSelected="[01]"|\s+topLeftCell="[^"]*"', '', nuevo)
        nuevo = re.sub(r'(<sheetPr\b[^>]*?)\s+codeName="[^"]*"', r'\1', nuevo)
        nuevo = re.sub(r'<selection\b[^>]*/>', '', nuevo)
        if nombre == P:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')
    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')
    quitar_partes(files, hojas)
    textos(files, hojas, cuenta)
    todo = '\n'.join(d.decode('utf-8') for n, d in files.items() if n.endswith('.xml'))
    assert not [x for x in QUEDAN if x in todo], ('restos del ejemplo', [x for x in QUEDAN if x in todo])
    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+activeTab="\d+"|\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<workbookView\b', '<workbookView activeTab="0"', wb, count=1)
    wb = re.sub(r'(<workbookPr\b[^>]*?)\s+codeName="[^"]*"', r'\1', wb)
    wb = re.sub(r'<mc:AlternateContent\b.*?</mc:AlternateContent>|<x15ac:absPath\b[^>]*/>|<externalReferences>.*?</externalReferences>', '', wb, flags=re.S)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')
    for n, d in files.items():
        if n.endswith(('.xml', '.rels')):
            ParserCreate().Parse(d, True)  # bien formado
    H.escribir(salida, files, fechas)
    print(f'b) hojas quitadas {len(QUITAR)}; quedan {len(hojas)}')
    print(f'c) celdas de ingreso {sum(len(set(celdas(r))) for r in INGRESOS.values())} ({cuenta["vaciadas"]} traían datos del ejemplo); editables con valor de fábrica '
          f'{sum(len(celdas(r)) for r in EDITABLES.values())}; bloqueadas {cuenta["bloqueadas"]}, desbloqueadas {cuenta["desbloqueadas"]}')
    print(f'd) fórmulas corregidas {cuenta["formulas"]}, agregadas {cuenta["agregadas"]}, auxiliares {cuenta["auxiliares"]}')
    for m, refs in MOTIVOS.items():
        print(f'   {len(refs):4}  {refs[0]}{" …" if len(refs) > 1 else ""}: {m}')
    print(f'e) celdas con lista {cuenta["listas"]}; g) erratas {cuenta["textos"]}, textos sin uso vaciados {cuenta["textos_quitados"]}')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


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
        H.recalcular(salida, collabora)
