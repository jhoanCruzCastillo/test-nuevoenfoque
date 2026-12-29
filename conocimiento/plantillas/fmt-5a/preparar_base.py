"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 05-A oficial
(fuentes/mef/Formato05A_directiva001_2019EF6301.xlsx: «Registro de idea de Proyecto o Programa de Inversión»).

El libro oficial trae tres hojas a la vista (el formato, la verificación de la OPMI y el test de riesgo) y siete ocultas con
catálogos. Hace, en este orden:

  a) limpiar_libro.py (nombres rotos y vínculos) y quita las hojas ocultas, los controles, las notas y los dibujos.
  b) Amplía los cuadros (PLAN): el formato trae una fila y la indicación «se podrán añadir más».
  c) Cambia los botones de opción y las marcas «(   )» por casillas que se marcan con X, y vacía los datos de muestra
     («Australia», «VIVIENDA_Y_DESARROLLO_URBANO», ceros) y los comentarios internos de quien revisó el formato.
  d) Corrige el test de riesgo, que no calculaba lo que dice el Anexo N° 10 (ver TEST más abajo), y pone la UIT de 2026.
  e) Listas propias en vez de las encadenadas con INDIRECT; la Política General de Gobierno vigente (D.S. N° 127-2026-PCM).
  f) Celdas auxiliares (columna XFD) para la revisión, y las listas largas en la columna XFA.
  g) Protección: solo quedan libres las celdas que se llenan. Papel A3 horizontal a lo ancho.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import re
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_6a', os.path.join(AQUI, '..', 'ftg-6a', 'preparar_base.py'))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
H = A.H
celdas, escapar, letras, numero, cols, R = H.celdas, H.escapar, H.col_letras, H.col_num, A.cols, A.R

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato05A_directiva001_2019EF6301.xlsx')
SALIDA = os.path.join(AQUI, 'base.xlsx')
P, OPMI, TEST = 'Formato 05A IDEA PI_PROG', 'VERIFICACION OPMI', 'TEST'
A.P = P
OCULTAS, ZOOM, PAPEL = {25, 26}, 60, 8  # filas ocultas que no pasan a la base; aumento en pantalla; papel (8: A3, 9: A4). El 05-B los cambia.
ANCHOS = {}  # {hoja: {número de columna: ancho}}: columnas que se ensanchan
A.QUITAR = ['ANEXO 02', 'LINEAMIENTO', 'PAISES', 'ESTRUCTURA DE COSTOS', 'fUNCIONES', 'tipologias PmP', 'Hoja2']

# ---------------------------------------------------------------- tamaño de los cuadros
SECUNDARIAS, SERVICIOS, FUNCIONES = 3, 2, 3    # UF, UEI y UE secundarias; servicios adicionales; responsabilidad funcional secundaria
LUGARES, UPS, UPS_FUERA, GEO = 6, 12, 2, 4     # área de influencia, unidades productoras, en el exterior y las tablas de GeoInvierte
DIRECTOS, INDIRECTOS, BRECHAS, PLANES, HIPOTESIS, ALTERNATIVAS = 4, 3, 6, 3, 3, 4

# Filas de origen, en el orden de la base. La 25 y la 26 están ocultas y repiten el título de la metodología BIM.
PLAN = [
    R(1, 24), R(27, 72), *[[73]] * SECUNDARIAS, R(74, 84), *[[85]] * SECUNDARIAS, R(86, 94), *[[95]] * SECUNDARIAS, R(96, 107), *[[108, 109]] * SERVICIOS,
    R(110, 113), *[[114]] * FUNCIONES, R(115, 122), *[[123]] * LUGARES, R(124, 137), *[[138]] * UPS, R(139, 148), *[[149]] * UPS_FUERA, R(150, 158), *[[159]] * GEO,
    R(160, 164), *[[165]] * GEO, R(166, 170), *[[171]] * GEO, R(172, 177), *[[178]] * DIRECTOS, *[[179]] * INDIRECTOS, R(180, 184), *[[185]] * BRECHAS, R(186, 193),
    *[[194]] * PLANES, R(195, 201), *[[202]] * HIPOTESIS, R(203, 206), *[[207]] * ALTERNATIVAS, R(208, 255), *[[256]] * SECUNDARIAS, R(257, 263), *[[264]] * SECUNDARIAS, R(265, 412),
]


def F(origen, copia=0):
    """Fila de la base que corresponde a una fila del formato (la copia k-ésima, si se repite)."""
    return [i + 1 for i, r in enumerate(r for g in PLAN for r in g) if r == origen][copia]


def c(ref, copia=0):
    """Celda de la base que corresponde a una celda del formato: c('J214') → 'J259'."""
    m = re.fullmatch(r'([A-Z]+)(\d+)', ref)
    return f'{m.group(1)}{F(int(m.group(2)), copia)}'


tramo = lambda r, n: R(F(r), F(r) + n - 1)
UFS, UEIS, UES, FUN2 = tramo(73, SECUNDARIAS), tramo(85, SECUNDARIAS), tramo(95, SECUNDARIAS), tramo(114, FUNCIONES)
AREA, UP, UPX = tramo(123, LUGARES), tramo(138, UPS), tramo(149, UPS_FUERA)
ANP, ECO, PEL = tramo(159, GEO), tramo(165, GEO), tramo(171, GEO)
DIR, IND, BRE, PLA = tramo(178, DIRECTOS), tramo(179, INDIRECTOS), tramo(185, BRECHAS), tramo(194, PLANES)
HIP, ALT, ENT2, UE2 = tramo(202, HIPOTESIS), tramo(207, ALTERNATIVAS), tramo(256, SECUNDARIAS), tramo(264, SECUNDARIAS)
RIE, BEN = R(F(277), F(286)), R(F(291), F(296))
FACTOR, OTROS, PROG = R(F(214), F(220)), R(F(225), F(228)), R(F(239), F(242))
DOC, ELA, MOD, FTE, FIN = R(F(310), F(313)), R(F(324), F(326)), R(F(330), F(336)), R(F(340), F(344)), R(F(351), F(355))
PROYECTO, PROGRAMA = c('K8'), c('S8')
_en = lambda columnas, filas: [f'{x}{r}' for r in filas for x in columnas.split()]

# ---------------------------------------------------------------- celdas que se llenan
MARCAS = [PROYECTO, PROGRAMA, *(c(x) for x in 'M21 O21 W21 Y21 AF21 AH21 M22 O22 M23 O23 M24 O24 D29 F29 D32 F32 H32 D37 J37 R37 R49 AB49 AK49 H118 K118 R118 V118 AA118 M247 O247'.split()),
          *_en('B', [*RIE, *BEN]), *_en('D', [*DOC, *ELA, *MOD, *FTE, *FIN])]
NIVELES = [c('J59'), c('J66'), c('J78'), *_en('B', [*UFS, *UEIS])]
MONTOS = [*_en('J', [*FACTOR, *OTROS, *PROG]), c('H320'), c('H376')]
FECHAS = [c('M44'), c('K50'), c('H379'), c('K379')]
INGRESOS = {
    P: [*MARCAS, *NIVELES, *MONTOS, *FECHAS, *(c(x) for x in 'J10 J12 D39 D44 H44 C50 F50 P51 P53 AA53 AE53 AL53 AN53'.split()),
        *(c(f'J{r}') for r in (60, 61, 62, 63, 67, 68, 69, 70, 79, 80, 81, 82, 90, 91, 92)), *_en('E G N AA', [*UFS, *UEIS]), *_en('B J Q', UES),
        *(c(f'F{r}') for r in R(101, 106)), *(c(f'F{r}', k) for k in range(SERVICIOS) for r in (108, 109)), *_en('B F M X AD AM', FUN2),
        *_en('E H N W AC', AREA), c('E128'), c('J128'), *_en('B F S W AD AL AM AO', UP), *_en('B S W AC', UPX), *_en('B F', [*ANP, *ECO, *PEL]),
        *_en('B G H J K P V AA', [*DIR, *IND]), *_en('B F O R V AA', BRE), *_en('B G R AA', PLA), *_en('B F', HIP), *_en('B', ALT),
        c('E253'), c('H253'), c('R253'), *_en('B F L', ENT2), c('E261'), c('J261'), *_en('B F', UE2), c('E268'), *_en('G', [*RIE, *BEN])],
    TEST: ['E4:E16'],
}
# Lo que escribe la persona y no la IA: los archivos adjuntos, las fechas del registro, la verificación de la OPMI y la UIT.
EDITABLES = {
    P: [c('C131'), c('E152'), c('K152'), c('F360'), c('F362')],
    OPMI: [*_en('M O', [6, 7, 8, 9, 11]), 'B13', 'B14', 'B15'],
    TEST: ['F1'],
}
UIT = 5500  # D.S. N° 301-2025-EF: la UIT de 2026. La persona la cambia cuando el Ejecutivo publica la nueva.

# ---------------------------------------------------------------- textos y números fijos
PMP = ['Infraestructura hidráulica', 'Drenaje pluvial y movilidad urbana', 'Aprovechamiento de las aguas residuales domésticas tratadas para riego agrícola',
       'Aprovechamiento de las aguas residuales domésticas tratadas (para riego de parques y jardines, áreas recreativas)', 'Sistemas de información críticos',
       'Servicios de protección ribereñas y habilitación de espacios públicos urbanos', 'Muelle pesquero artesanal - embarcaderos', 'Infraestructura de drenaje pluvial y espacios públicos verdes',
       'Infraestructura compartida para servicios públicos, telecomunicaciones y seguridad']
EJES = ['Eje 1: Reducir la inseguridad ciudadana que vulnera la vida, la integridad y las actividades económicas de la población.',
        'Eje 2: Reducir la vulnerabilidad de la población, de los ecosistemas y los medios de vida frente a desastres y al cambio climático.',
        'Eje 3: Fortalecer el desarrollo integral de las personas y sus oportunidades a lo largo del curso de vida.',
        'Eje 4: Elevar la productividad del país, con empleo formal e integración económica del territorio.',
        'Eje 5: Consolidar la gobernabilidad democrática y el Estado de derecho para fortalecer las instituciones y gestionar los conflictos.']
VALORES = {
    P: {
        c('J8'): 'PROYECTO DE INVERSIÓN', c('N8'): 'PROGRAMA DE INVERSIÓN', c('C29'): 'SI', c('E29'): 'NO',
        **{f'E{r}': 'Directos' for r in DIR}, **{f'E{r}': 'Indirectos' for r in IND},
        c('B116'): 'IDENTIFICACIÓN DEL PROYECTO DE INVERSIÓN (solo para proyectos de inversión)',
        c('B192'): '6.1 Política General de Gobierno', c('R192'): '6.2 Plan Estratégico Institucional',  # el formato las numera 5.1 y 5.2
        c('B195'): 'Nota: Acorde a: Decreto Supremo que aprueba la Política General de Gobierno 2026-2031 / DECRETO SUPREMO N° 127-2026-PCM',
        **{f'XFA{k + 1}': x for k, x in enumerate(PMP)}, **{f'XFA{k + 21}': x for k, x in enumerate(EJES)},
    },
    OPMI: {'B20': '** Aprobado mediante Decreto Supremo N° 127-2026-PCM (Política General de Gobierno 2026-2031).'},
    TEST: {
        'F1': UIT,
        # Anexo N° 10, tabla 03: la fuente primaria vale 1 y la secundaria 0; el formato los trae al revés.
        'J22': 0, 'J23': 1,
        'A42': 'Riesgo alto,Monto alto', 'A43': 'Riesgo medio,Monto alto', 'A44': 'Riesgo bajo,Monto alto',
        # los montos del formato son de la UIT de 2022
        'B33': 'Más de 15 000 y menos de 407 000 UIT', 'B34': 'Desde 407 000 UIT',
    },
}
VACIAR = {P: [*(c(x) for x in 'AL43 Z133 AL155 R169 Z217 AK228 AQ149 AQ150 AQ151 AQ172 AQ173 AQ174 AQ186 AQ188 AQ233 F360 F362'.split()), f'AQ{F(185)}', *_en('AP', UP)]}

# ---------------------------------------------------------------- fórmulas
SA, SB, TOTAL, TOTALP = c('J221'), c('J229'), c('J231'), c('J243')
OPCIONES = [(22, 23), (24, 25), (26, 29), (30, 31), (32, 33), (34, 36), (37, 38), (39, 40), (41, 43), (44, 45), (46, 47), (48, 49), (50, 51)]
FORMULAS = {
    P: {
        SA: f'SUM(J{FACTOR[0]}:J{FACTOR[-1]})', SB: f'SUM(J{OTROS[0]}:J{OTROS[-1]})', TOTAL: f'{SA}+{SB}', TOTALP: f'SUM(J{PROG[0]}:J{PROG[-1]})',
        c('F304'): 'IF(COUNTA(TEST!E4:E16)=0,"Realizar test",TEST!D18)', c('L304'): 'IF(COUNTA(TEST!E4:E16)=0,"Realizar test",TEST!F18)',
    },
    # El test oficial busca cada respuesta en la lista de las trece preguntas: un «No.» de la 7, la 8 o la 11 tomaba el puntaje de la 2
    # (1 en vez de 0) y un «Sí.» el suyo (0 en vez de 1). Aquí cada pregunta busca solo entre sus opciones. Además, 407 000 UIT
    # justas son monto alto (tabla 02), un test con las trece respuestas en 0 es riesgo bajo y uno incompleto no da resultado.
    TEST: {
        **{f'F{4 + k}': f'IF(E{4 + k}="","Seleccione una opción",VLOOKUP(E{4 + k},$I${a}:$J${b},2,FALSE))' for k, (a, b) in enumerate(OPCIONES)},
        'F17': 'SUM(F4:F16)', 'D18': 'IF(COUNT(F4:F16)<13,"Test incompleto",IF(F17<4.6,"Riesgo bajo",IF(F17<8.6,"Riesgo medio","Riesgo alto")))',
        'F18': 'IF(COUNT(F4:F16)<13,"Test incompleto",VLOOKUP(D25,A36:B44,2,FALSE))', 'D24': f"'{P}'!{TOTAL}", 'E24': 'IF(D24<=B32,A32,IF(D24<D32,A33,A34))', 'D25': 'CONCATENATE(D18,",",E24)',
        **{f'C{r}': '15000*$F$1' for r in (27, 28, 29)}, **{f'D{r}': '407*1000*$F$1' for r in (27, 28, 29, 32)}, 'E27': 'IF($D$24<=C27,1,0)', 'B32': 'C27',
    },
}

_l = lambda xs: '"' + ','.join(xs) + '"'
X = '"X"'
LISTAS = {
    P: {**{f'{m}:{m}': X for m in MARCAS}, **{f'{n}:{n}': _l(['Gobierno Nacional', 'Gobierno Regional', 'Gobierno Local']) for n in NIVELES}, f'{c("D44")}:{c("D44")}': _l(['Modelo 1', 'Modelo 2']),
        **{f'{x}:{x}': f'$XFA$1:$XFA${len(PMP)}' for x in (c('D39'), c('P51'))}, f'B{PLA[0]}:B{PLA[-1]}': f'$XFA$21:$XFA${20 + len(EJES)}',
        **{f'S{a[0]}:S{a[-1]}': _l(['LINEAL', 'NO LINEAL']) for a in (UP, UPX)}, f'O{BRE[0]}:O{BRE[-1]}': _l(['CALIDAD', 'COBERTURA'])},
    OPMI: {f'{x}{r}:{x}{r}': X for x in 'MO' for r in (6, 7, 8, 9, 11)},
    TEST: {f'E{4 + k}:E{4 + k}': f'$I${a}:$I${b}' for k, (a, b) in enumerate(OPCIONES)},
}

# ---------------------------------------------------------------- celdas auxiliares de revisión
_x = lambda ref: f'{ref}="X"'
_si = lambda cond: f'IF({cond},1,0)'
PRED, MULTI, FTS, FTEST, FTB, PERFIL = c('J37'), c('R37'), *(f'D{r}' for r in DOC)
CREA, RECU, AMPL, MEAM, MEJO = c('V118'), c('K118'), c('H118'), c('R118'), c('AA118')
_perfil = f'OR({_x(PRED)},{_x(MULTI)},{_x(PROGRAMA)},{TOTAL}>=407000*TEST!F1,{_x(f"D{MOD[2]}")},{_x(f"D{FTE[2]}")})'
_algo = lambda columnas, r: '&'.join(f'{x}{r}' for x in columnas.split())
AUXILIARES = {P: {
    # corresponde el test: proyecto que no va por monto, enfoque ni financiamiento a otra vía (Anexo N° 10, tabla 01)
    c('XFD301'): _si(f'AND({_x(PROYECTO)},OR({_x(FTB)},{_x(PERFIL)}),NOT({_perfil}),{TOTAL}>750*TEST!F1)'),
    # documento técnico: 1 simplificada con más de 750 UIT; 2 falta el perfil; 3 baja y mediana con complejidad alta; 4 menos de 750 UIT sin la simplificada; 5 perfil sin necesitarlo
    c('XFD310'): f'IF({TOTAL}+{TOTALP}=0,0,IF(AND({_x(FTS)},{TOTAL}>750*TEST!F1),1,IF(AND({_perfil},COUNTA(D{DOC[0]}:D{DOC[2]})>0),2,IF(AND({_x(FTB)},{c("L304")}="Alta complejidad"),3,'
                 f'IF(AND({_x(PROYECTO)},NOT({_perfil}),{TOTAL}<750*TEST!F1,COUNTA({FTB}:{PERFIL})>0),4,IF(AND({_x(PERFIL)},NOT({_perfil}),OR({c("L304")}="Baja Complejidad",{c("L304")}="Mediana Complejidad")),5,0))))))',
    c('XFD243'): _si(f'AND({TOTAL}>0,{TOTALP}>0)'),
    # la naturaleza de 4.1 y el tipo de UP de 4.3 contra las preguntas 3 y 4 del test
    c('XFD118'): f'IF(OR(TEST!E6="",COUNTA({AMPL},{RECU},{MEAM},{CREA},{MEJO})=0),0,IF(OR(AND({_x(CREA)},TEST!E6="Creación."),AND({_x(RECU)},TEST!E6="Recuperación."),AND(OR({_x(AMPL)},{_x(MEAM)}),TEST!E6="Ampliación."),'
                 f'AND(OR({_x(MEJO)},{_x(MEAM)}),TEST!E6="Mejoramiento.")),0,1))',
    c('XFD136'): f'IF(OR(TEST!E7="",COUNTA(S{UP[0]}:S{UP[-1]})=0),0,IF((COUNTIF(S{UP[0]}:S{UP[-1]},"LINEAL")>0)=(LEFT(TEST!E7,9)="UP lineal"),0,1))',
    c('XFD158'): _si(f'AND(COUNTA(F{ANP[0]}:F{ANP[-1]},F{ECO[0]}:F{ECO[-1]})>0,B{RIE[2]}<>"X")'),
    c('XFD157'): _si(f'AND(COUNTA(F{ANP[0]}:F{ANP[-1]})>0,TEST!E10="No.")'),
    # unidades productoras: 1 lineal sin coordenada, 2 sin nombre; XFC: sin código y no es una creación
    **{f'XFD{r}': f'IF(AND(S{r}="LINEAL",AO{r}=""),1,IF(AND({_algo("B S W AD AL AM AO", r)}<>"",F{r}=""),2,0))' for r in UP},
    # (la primera de un PRED es la gobernanza de la red, que no tiene código)
    **{f'XFC{r}': _si(f'AND(F{r}<>"",B{r}="",{CREA}<>"X"' + (f',{PRED}<>"X")' if r == UP[0] else ')')) for r in UP},
    c('XFD137'): _si(f'AND({_x(PRED)},COUNTA(F{UP[0]}:F{UP[-1]})<2)'),
    # el año de la población: hasta cinco años de antigüedad
    **{f'XFD{r}': f'IF(N(J{r})=0,0,IF(OR(J{r}<YEAR(TODAY())-5,J{r}>YEAR(TODAY())+1),1,0))' for r in (*DIR, *IND)},
    # riesgos y beneficios: la marca y la descripción van juntas
    **{f'XFD{r}': _si(f'({_x(f"B{r}")})<>(G{r}<>"")') for r in (*RIE, *BEN)},
    # quién asume la operación y mantenimiento
    c('XFD253'): _si(f'AND({_x(c("O247"))},E{F(253)}&H{F(253)}&{c("E268")}="")'), c('XFD261'): _si(f'AND({_x(c("M247"))},E{F(261)}&J{F(261)}="")'),
    c('XFD379'): _si(f'AND(N({c("H379")})>0,N({c("K379")})>0,N({c("K379")})<N({c("H379")}))'),
}}

# ---------------------------------------------------------------- presentación
FECHA = A.FECHA
FORMATOS = {P: {4: [*MONTOS, SA, SB, TOTAL, TOTALP, *_en('R AA', BRE)], 3: _en('H', [*DIR, *IND]), 1: _en('J', [*DIR, *IND]), FECHA: [*FECHAS, c('F360'), c('F362')],
                49: [c('J12'), c('H44'), c('J91'), *_en('J', UES), *_en('B', UP), c('E253'), *_en('B', ENT2), c('E261'), *_en('B', UE2)]}}
_copias = lambda filas, alto: {r: alto for r in filas}
ALTOS = {
    P: {
        F(8): 24, F(10): 45, F(39): 30, F(44): 36, F(49): 24, F(50): 60, F(51): 40, F(53): 75, **{F(r): 27 for r in (*R(59, 63), *R(66, 70), *R(78, 82), *R(90, 92), *R(101, 106))}, **_copias([*UFS, *UEIS, *UES], 45),
        **{F(r, k): 27 for k in range(SERVICIOS) for r in (108, 109)}, **_copias(FUN2, 60), **_copias([*AREA, *UPX], 33), F(128): 33, **_copias(UP, 48), **_copias([*ANP, *ECO, *PEL], 36), **_copias([*DIR, *IND], 48),
        **_copias(BRE, 90), **_copias(PLA, 90), **_copias([*HIP, *ALT], 75), F(253): 45, **_copias([*ENT2, *UE2], 36), F(261): 40, F(268): 30, F(156): 40, **_copias([*RIE, *BEN], 90), F(376): 24, F(379): 24,
    },
    OPMI: {13: 40, 14: 40, 15: 40}, TEST: {r: 42 for r in R(4, 16)},
}
SEPARAR = {P: ['M8:W8', 'Z33:AK38', 'AL43:AL46', 'Z133:Z135', 'J133:R134', 'AL155:AL159', 'R162:AK165', 'Z39:AA41', 'AB73:AK73', 'AB85:AK85', 'W137:AB137', 'W138:AB138', 'Z217:AL217', 'R373:AC378', 'AB276:AC277', 'AB278:AC279', 'K342:M344', 'K352:N353']}
COMBINAR = {P: [*(f'{a}:{b}' for a, b in ((c('N8'), c('R8')), (c('W137'), c('AC137')))), *(f'AA{r}:AK{r}' for r in (*UFS, *UEIS)), *(f'W{r}:AC{r}' for r in UP), *(f'B{r}:AM{r}' for r in ALT)]}
# Celda sin recuadro que ahora es una casilla o un rótulo → celda del formato de la que copia el aspecto (con filas de la base).
ASPECTO = {P: {**{c(x): c('M21') for x in ('K8', 'S8', 'D29', 'F29')}, **{c(x): c('K21') for x in ('J8', 'N8', 'C29', 'E29')}}}
CENTRADAS = {P: [*MARCAS, *NIVELES[3:], *_en('S', [*UP, *UPX]), *_en('O', BRE), *_en('J', [*DIR, *IND]), c('F304'), c('L304')], OPMI: _en('M O', [6, 7, 8, 9, 11]), TEST: ['F1', *(f'F{r}' for r in R(4, 18))]}
ULTIMA = F(412)
A.AREA_IMPRESION = {P: f'$A$3:$AO${ULTIMA}', OPMI: '$A$1:$V$27', TEST: '$B$1:$G$25'}


class Estilos(A.Estilos):
    """Además, el mismo estilo con la letra en negro: el formato deja en rojo o en azul varias celdas que se llenan."""

    def __init__(self, xml):
        super().__init__(xml)
        self.mf = re.search(r'<fonts\b[^>]*>(.*?)</fonts>', xml, re.S)
        self.fuentes = [x.group(0) for x in re.finditer(r'<font>.*?</font>|<font\s*/>', self.mf.group(1), re.S)]
        self.cuantas = len(self.fuentes)

    def en_negro(self, i):
        xf = self.xf(i)
        k = int(re.search(r'\bfontId="(\d+)"', xf).group(1))
        if not re.search(r'<color\b(?! theme="1"\s*/>)', self.fuentes[k]):
            return i
        negra = re.sub(r'<color\b[^>]*/>', '', self.fuentes[k])
        if negra not in self.fuentes:
            self.fuentes.append(negra)
        return self._nuevo(('n', i), re.sub(r'\bfontId="\d+"', f'fontId="{self.fuentes.index(negra)}"', xf))

    def a_xml(self):
        x = super().a_xml()
        nuevas = self.fuentes[self.cuantas:]
        cabeza = re.sub(r'\bcount="\d+"', f'count="{len(self.fuentes)}"', re.match(r'<fonts\b[^>]*>', self.mf.group(0)).group(0))
        return x.replace(self.mf.group(0), f'{cabeza}{self.mf.group(1)}{"".join(nuevas)}</fonts>', 1)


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
    A.quitar_hojas(files, hojas)
    estilos = Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = dict.fromkeys(('vaciadas', 'desbloqueadas', 'bloqueadas', 'formulas', 'listas', 'listas_rotas', 'listas_repuestas', 'auxiliares', 'combinadas', 'estilos_columna', 'filas'), 0)
    par = lambda x: (*H.partir(x.split(':')[0]), *H.partir(x.split(':')[1]))

    for nombre, ruta in hojas.items():
        q = A.Cuadro(files[ruta].decode('utf-8'))
        sobran = {par(x) for x in SEPARAR.get(nombre, [])}
        assert sobran <= set(q.comb), (nombre, 'no están combinadas', sobran - set(q.comb))
        q.comb = [m for m in q.comb if m not in sobran]
        if nombre == P:
            antes = len(q.h.filas)
            perdidas = q.repetir(PLAN)
            assert set(perdidas) <= OCULTAS, perdidas
            cuenta['filas'] = len(q.h.filas) - antes
        q.comb += [par(x) for x in COMBINAR.get(nombre, []) if par(x) not in q.comb]
        h = q.h
        ingresos, editables = set(celdas(INGRESOS.get(nombre, []))), set(celdas(EDITABLES.get(nombre, [])))
        libres, vaciar = ingresos | editables, set(celdas(VACIAR.get(nombre, [])))
        valores, formulas = VALORES.get(nombre, {}), FORMULAS.get(nombre, {})
        assert not ingresos & editables and not ingresos & (set(valores) | set(formulas)) and not set(valores) & set(formulas) and not vaciar & set(valores), nombre
        tapadas = {f'{letras(k)}{r}' for c1, r1, c2, r2 in q.comb for r in range(r1, r2 + 1) for k in range(c1, c2 + 1) if (k, r) != (c1, r1)}
        for que, grupo in (('ingreso', libres), ('valor', set(valores)), ('fórmula', set(formulas))):
            assert not grupo & tapadas, (nombre, que, 'tapado por una celda combinada', sorted(grupo & tapadas)[:9])
        for ref, f in AUXILIARES.get(nombre, {}).items():
            x = h.celda(ref, crear=True)
            assert x[1] is None, ref
            x[1] = f'<f>{escapar(f)}</f>'
            cuenta['auxiliares'] += 1
        for ref in [*libres, *formulas, *valores]:
            h.celda(ref, crear=True)
        for ref, de in ASPECTO.get(nombre, {}).items():
            x = h.celda(ref, crear=True)
            x[0] = H.con_estilo(x[0], H.estilo_de(h.celda(de)[0]))
        centradas = set(celdas(CENTRADAS.get(nombre, [])))
        formatos = {ref: f for f, rs in FORMATOS.get(nombre, {}).items() for ref in celdas(rs)}
        for n, (fattrs, cs) in h.filas.items():
            for col, x in cs.items():
                a, dentro = x
                ref = f'{letras(col)}{n}'
                if ref in formulas:
                    cuenta['formulas'] += 1
                    a, dentro = H.sin_tipo(a), f'<f>{escapar(formulas[ref])}</f>'
                elif ref in valores:
                    v = valores[ref]
                    a, dentro = (H.sin_tipo(a), f'<v>{v}</v>') if isinstance(v, (int, float)) else (H.sin_tipo(a) + ' t="inlineStr"', f'<is><t>{escapar(v)}</t></is>')
                elif ref in ingresos or ref in vaciar:
                    cuenta['vaciadas'] += dentro is not None
                    a, dentro = H.sin_tipo(a), None
                elif dentro is not None and '<f' in dentro and col < 16383:
                    raise AssertionError((nombre, ref, 'fórmula del formato que no está en FORMULAS', dentro[:80]))
                s, libre = H.estilo_de(a), ref in libres
                nuevo = s
                if estilos.bloqueado(nuevo) == libre:
                    nuevo = estilos.con_bloqueo(nuevo, not libre)
                    cuenta['desbloqueadas' if libre else 'bloqueadas'] += 1
                if ref in formatos:
                    nuevo = estilos.con_formato(nuevo, formatos[ref])
                if libre or (ref in formulas and nombre == P):
                    nuevo = estilos.con_centro(estilos.con_texto(estilos.en_negro(nuevo)), ref in centradas)
                elif ref in centradas:
                    nuevo = estilos.con_centro(nuevo, True)
                if nuevo != s:
                    a = H.con_estilo(a, nuevo)
                x[0], x[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')
        for r, alto in ALTOS.get(nombre, {}).items():
            at = re.sub(r'\s(?:ht|customHeight|spans|hidden)="[^"]*"', '', h.filas[r][0])
            h.filas[r][0] = f'{at} ht="{alto}" customHeight="1"'

        x = q.xml()
        for n, ancho in ANCHOS.get(nombre, {}).items():  # se parte el grupo de columnas que la contiene
            g = next(m for m in re.finditer(r'<col min="(\d+)" max="(\d+)" width="[^"]*"([^>]*?)/>', x) if int(m[1]) <= n <= int(m[2]))
            uno = lambda a, b, w: re.sub(r'width="[^"]*"', f'width="{w}"', g[0].replace(f'min="{g[1]}" max="{g[2]}"', f'min="{a}" max="{b}"')) if a <= b else ''
            antes = re.search(r'width="([^"]*)"', g[0])[1]
            x = x.replace(g[0], uno(int(g[1]), n - 1, antes) + uno(n, n, ancho) + uno(n + 1, int(g[2]), antes), 1)
        x = re.sub(r'<rowBreaks\b.*?</rowBreaks>|<colBreaks\b.*?</colBreaks>|<legacyDrawing\b[^>]*/>|<drawing\b[^>]*/>|<conditionalFormatting\b.*?</conditionalFormatting>', '', x, flags=re.S)
        x = re.sub(r'<mc:AlternateContent\b(?:(?!</controls>).)*<controls>.*?</controls>.*?</mc:AlternateContent>|<controls>.*?</controls>', '', x, flags=re.S)
        assert '<control' not in x, nombre
        x = re.sub(r'<dataValidations\b.*?</dataValidations>', '', x, flags=re.S)  # sus filas son las del formato sin ampliar: todas van en LISTAS
        x = H.listas(x, LISTAS.get(nombre, {}), libres, cuenta)
        x = H.bloquear_columnas_y_filas(x, estilos, cuenta)
        x = H.proteger(x)
        x = re.sub(r'\s+(?:tabSelected|topLeftCell|codeName|zoomScaleSheetLayoutView|zoomScaleNormal)="[^"]*"|\s+view="pageBreakPreview"', '', x)
        x = re.sub(r'\bzoomScale="\d+"', f'zoomScale="{ZOOM if nombre == P else 85}"', x)
        x = re.sub(r'<selection\b[^>]*/>', '', x)
        x = re.sub(r'<sheetPr\s*/>|<sheetPr\b[^>]*/>|<sheetPr\b[^>]*>.*?</sheetPr>', '', x, flags=re.S)
        x = re.sub(r'<dimension\b[^>]*/>', '', x)
        i = x.index('<sheetViews')
        x = x[:i] + '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>' + x[i:]
        papel = f'<pageSetup paperSize="{PAPEL if nombre == P else 9}" orientation="landscape" fitToWidth="1" fitToHeight="{0 if nombre == P else 1}"/>'
        x = re.sub(r'<pageSetup\b[^>]*/>', papel, x) if '<pageSetup' in x else re.sub(r'(<pageMargins\b[^>]*/>)', rf'\1{papel}', x)
        if nombre == P:
            x = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', x, count=1)
        files[ruta] = x.encode('utf-8')
        rel = ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels'
        if rel in files:  # sin dibujos, notas ni controles
            files[rel] = re.sub(r'<Relationship\b[^>]*Type="[^"]*/(?:drawing|image|control|comments|vmlDrawing)"[^>]*/>', '', files[rel].decode('utf-8')).encode('utf-8')

    st = estilos.a_xml()
    fecha = f'<numFmt numFmtId="{FECHA}" formatCode="dd/mm/yyyy"/>'
    m = re.search(r'<numFmts count="(\d+)">', st)
    assert not re.search(rf'numFmtId="{FECHA}"\s+formatCode', st)
    st = st.replace(m.group(0), f'<numFmts count="{int(m.group(1)) + 1}">{fecha}', 1) if m else st.replace('<fonts', f'<numFmts count="1">{fecha}</numFmts><fonts', 1)
    files['xl/styles.xml'] = st.encode('utf-8')
    A.quitar_partes(files, hojas)
    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+(?:activeTab|firstSheet|codeName)="[^"]*"', '', wb)
    wb = re.sub(r'<mc:AlternateContent\b.*?</mc:AlternateContent>|<xr:revisionPtr\b[^>]*/>', '', wb, flags=re.S)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    H.escribir(salida, files, fechas)
    print(f'b) hojas {list(hojas)}; filas agregadas {cuenta["filas"]}')
    print(f'c) celdas de ingreso {sum(len(set(celdas(x))) for x in INGRESOS.values())}; vaciadas {cuenta["vaciadas"]}; bloqueadas {cuenta["bloqueadas"]}, desbloqueadas {cuenta["desbloqueadas"]}')
    print(f'd) fórmulas {cuenta["formulas"]}; auxiliares {cuenta["auxiliares"]}; celdas con lista {cuenta["listas"]}')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


if __name__ == '__main__':
    argv = sys.argv[1:]
    collabora = None
    if '--collabora' in argv:
        i = argv.index('--collabora')
        collabora = argv[i + 1]
        del argv[i:i + 2]
    sys.stdout.reconfigure(encoding='utf-8')
    destino = argv[1] if len(argv) > 1 else SALIDA
    preparar(argv[0] if argv else FUENTE, destino)
    if collabora:
        H.recalcular(destino, collabora)
    # H.escribir pone la entidad de la ficha de la que se tomó.
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from quitar_nombres import main as poner_entidad
    poner_entidad(destino, 'MEF')
