"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 07-A oficial
(fuentes/mef/Formato07A_directiva001_2019EF6301.xlsx: «Registro de Proyecto de Inversión»).

El libro oficial trae una sola hoja, sin fórmulas, listas ni protección. Usa el proceso del Formato N° 05-A
(../fmt-5a/preparar_base.py) con los datos de este formato. Hace:

  a) Amplía los cuadros (PLAN): servicios con brecha, unidades productoras, localizaciones, alternativas y acciones.
     Las localizaciones van una al lado de otra (D a M). Los años de la brecha y de la operación (hasta 10) y los periodos
     de los cronogramas (hasta 9) se extienden hasta la columna N, que el formato deja libre.
  b) Fórmulas en los totales y subtotales, los años de la brecha y el monto financiado con recursos públicos.
  c) Quita los textos de muestra («Acción 1», «Año 20..», «A+B») y corrige erratas.
  d) Listas y la X de las casillas; celdas auxiliares (columna XFD) para la revisión.
  e) Protección: solo quedan libres las celdas que se llenan. Papel A4 horizontal a lo ancho.

El 7A nace lleno desde la ficha técnica del proyecto: ver backend/formato7a.mjs y mapa.json.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_5a_para_7a', os.path.join(AQUI, '..', 'fmt-5a', 'preparar_base.py'))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
A, H, R, celdas = M.A, M.H, M.R, M.celdas

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato07A_directiva001_2019EF6301.xlsx')
SALIDA = os.path.join(AQUI, 'base.xlsx')
P = 'Formato 01 F&E'

# ---------------------------------------------------------------- tamaño de los cuadros
SERVICIOS, UPS, SERV_CAP, ACCIONES = 3, 4, 3, 30
LUGARES = 'D E F G H I J K L M'.split()       # diez localizaciones, una por columna (y dos grupos en el ámbito de influencia)
PERIODOS = 'E F G H I J K L M'.split()        # nueve periodos; el total pasa de la J a la N
ANIOS = 'E F G H I J K L M N'.split()         # diez años
PLAN = [
    R(1, 33), *[R(34, 42)] * SERVICIOS, R(43, 76), *[[77]] * UPS, R(78, 80), *[[81]] * UPS, R(82, 113), R(109, 113), R(114, 154),
    *[[155]] * SERV_CAP, R(157, 166), *[[167]] * SERV_CAP, R(169, 178), *[[179]] * ACCIONES, R(182, 384),
]
M.PLAN, M.P, A.P = PLAN, P, P
M.OCULTAS, M.ZOOM, M.PAPEL = {156, 168, 180, 181}, 80, 9  # filas repetidas del formato que reemplaza PLAN
A.QUITAR = []
M.ANCHOS = {P: {11: 15.5, 12: 15.5, 13: 15.5}}
F, c = M.F, M.c

BLOQUE = [F(34, k) for k in range(SERVICIOS)]
CODIGOS, NOMBRES_UP = R(F(77), F(77) + UPS - 1), R(F(81), F(81) + UPS - 1)
AMBITO = [F(109), F(109, 1)]                  # primera fila de cada grupo de localizaciones del ámbito de influencia
CAP, BRE = R(F(155), F(155) + SERV_CAP - 1), R(F(167), F(167) + SERV_CAP - 1)
ACC = R(F(179), F(179) + ACCIONES - 1)
OTRAS = R(F(182), F(188))                     # «Otras acciones de…», una fila por factor
OTROS = R(F(195), F(198))
FIN_FACTOR, FIN_OTROS, METAS = R(F(214), F(220)), R(F(223), F(226)), R(F(245), F(251))
OYM = R(F(269), F(272))
CRIT = R(F(278), F(284))
PEL = R(F(301), F(315))
MOD, FTE, DOC = R(F(328), F(332)), R(F(342), F(346)), R(F(351), F(354))
ALT = R(F(145), F(147))
NACIONAL = c('D106')
TOTAL, SUB_A, SUB_B, CONCURRENTE = c('D201'), c('J189'), c('D199'), c('D203')
INICIO_OP = c('E264')
ORGANOS = {'OPMI': R(F(50), F(53)), 'UF': R(F(57), F(60)), 'UEI': R(F(64), F(67))}

# ---------------------------------------------------------------- celdas que se llenan
_en = lambda columnas, filas: [f'{x}{r}' for r in filas for x in (columnas.split() if isinstance(columnas, str) else columnas)]
MARCAS = [c('E17'), c('E18'), NACIONAL, c('D236'), c('D238'), *_en('G', [*MOD, *FTE]), *_en('E', DOC), c('D361'), c('D363')]
FECHAS = [*_en('K L M N', [*ACC, *OTRAS]), c('E208'), INICIO_OP]
MONTOS = [*_en('J', [*ACC, *OTRAS]), *_en('D', OTROS), CONCURRENTE, *_en(PERIODOS, [*FIN_FACTOR, *FIN_OTROS]), c('H236'), c('F258'), c('G258'), *_en('E F G', [F(259)]), *_en(ANIOS, OYM),
          *_en('E F G', [CRIT[0], *CRIT[2:]]), c('H317')]
INGRESOS = {P: [
    *MARCAS, *FECHAS, *MONTOS, c('C11'), c('I13'), c('E20'), *(c(f'E{r}') for r in (25, 27, 29, 31)), *(x for b in BLOQUE for x in (f'F{b}', f'G{b + 2}', f'G{b + 4}', f'I{b + 4}', f'K{b + 4}', f'M{b + 4}', f'G{b + 6}')),
    c('F43'), *_en('G', [r for g in ORGANOS.values() for r in g]), c('G71'), *_en('I', [*CODIGOS, *NOMBRES_UP]), c('D84'), c('D86'),
    *_en(LUGARES, R(F(90), F(94))), *_en(LUGARES, [r for a in AMBITO for r in R(a, a + 3)]),
    c('C127'), *(c(f'H{r}') for r in R(130, 133)), *(c(f'F{r}') for r in R(137, 140)), *_en('E', ALT), *_en('C D E F G', CAP), c('D164'), *_en('C D', BRE), *_en(ANIOS, BRE),
    *_en('B C D E F G H I', ACC), *_en('F G H I', OTRAS), c('E209'), c('E210'), *_en(['D', *PERIODOS], METAS), c('E265'), *_en('E F G', [CRIT[1]]),
    c('C293'), *_en('E F', PEL), c('H319'), c('H321'), *_en('F H I', DOC), c('C367'),
]}
# Lo que escribe la persona y no la IA ni la generación: los archivos adjuntos y el convenio.
EDITABLES = {P: [c('D100'), c('D118'), c('E337'), c('B379')]}

# ---------------------------------------------------------------- textos y números fijos
FACTORES = ['Infraestructura', 'Equipo', 'Mobiliario', 'Vehículo', 'Terreno', 'Intangibles', 'Infraestructura natural']
VALORES = {P: {
    c('B4'): 'REGISTRO DE PROYECTO DE INVERSIÓN',
    **{f'{x}{r}': k + 1 for r in (F(89), F(108)) for k, x in enumerate(LUGARES)}, **{f'{x}{F(113)}': k + 11 for k, x in enumerate(LUGARES)},
    c('C89'): 'Localización N°',
    c('C94'): 'Coordenada UTM (este; norte)',
    **{f'C{r}': f'Código de la unidad productora {k + 2}' for k, r in enumerate(CODIGOS[1:])}, **{f'C{r}': f'Nombre de la unidad productora {k + 2}' for k, r in enumerate(NOMBRES_UP[1:])},
    c('C138'): 'Unidad de medida de los beneficiarios directos:',
    c('C188'): 'Otras acciones de infraestructura natural',
    **{f'{x}{r}': k + 1 for r in (F(213), F(222), F(243)) for k, x in enumerate(PERIODOS)}, **{f'{x}{F(244)}': 'Meta física' for x in PERIODOS},
    c('N212'): 'Costo estimado de inversión a precios de mercado (Soles)', c('N242'): 'Total meta física',
    **{f'{x}{F(268)}': k + 1 for k, x in enumerate(ANIOS)},
    c('C194'): 'Otros costos', c('C203'): 'Control concurrente*  (hasta el 2 % de A+B)', c('C189'): 'SUBTOTAL (A)', c('C199'): 'SUBTOTAL (B)', c('C201'): 'COSTO TOTAL DE INVERSIÓN (A+B)',
    **{f'E{r}': n for r, n in zip(OTRAS, FACTORES)},
}}
VACIAR = {P: [*(f'B{r}' for r in (*CODIGOS[1:], *NOMBRES_UP[1:])), *_en(['H', 'I'], [F(166)])]}
VACIAR[P] = [x for x in VACIAR[P] if x not in {f'{a}{F(166)}' for a in ANIOS}]

# ---------------------------------------------------------------- fórmulas
_suma = lambda x, filas: f'SUM({x}{filas[0]}:{x}{filas[-1]})'
FORMULAS = {P: {
    **{f'{x}{F(166)}': f'IF(N({INICIO_OP})>0,"Año "&(YEAR({INICIO_OP})+{k}),"Año {k + 1}")' for k, x in enumerate(ANIOS)},
    SUB_A: f'SUM(J{ACC[0]}:J{OTRAS[-1]})', SUB_B: _suma('D', OTROS), TOTAL: f'{SUB_A}+{SUB_B}',
    **{f'N{r}': f'SUM(E{r}:M{r})' for r in (*FIN_FACTOR, *FIN_OTROS, *METAS)},
    c('N221'): _suma('N', FIN_FACTOR), c('N227'): _suma('N', FIN_OTROS), c('N228'): f'{c("N221")}+{c("N227")}',
    c('H238'): f'MAX(0,{TOTAL}-N({c("H236")}))', c('E258'): TOTAL,
}}

X = '"X"'
_l = lambda xs: '"' + ','.join(xs) + '"'
LISTAS = {P: {
    **{f'{m}:{m}': X for m in MARCAS}, **{f'G{g[0]}:G{g[0]}': _l(['Gobierno Nacional', 'Gobierno Regional', 'Gobierno Local']) for g in ORGANOS.values()},
    f'{c("D84")}:{c("D84")}': _l(['Creación', 'Ampliación', 'Mejoramiento', 'Recuperación', 'Mejoramiento y ampliación']),
    f'E{ACC[0]}:E{ACC[-1]}': _l(FACTORES), f'{c("E209")}:{c("E209")}': _l(['Mes', 'Bimestre', 'Trimestre', 'Cuatrimestre', 'Semestre', 'Año']), f'E{PEL[0]}:E{PEL[-1]}': _l(['Bajo', 'Medio', 'Alto', 'Muy alto']),
}}

# ---------------------------------------------------------------- celdas auxiliares de revisión
_si = lambda cond: f'IF({cond},1,0)'
_largo = lambda ref, n: _si(f'LEN({ref})>{n}')
_mal = lambda a, b: f'ABS({a}-{b})>1'
D84 = c('D84')
AUXILIARES = {P: {
    c('XFD17'): f'IF(COUNTA({c("E17")}:{c("E18")})>1,1,IF(AND({c("E18")}="X",{c("E20")}=""),2,0))',
    # límites de texto del aplicativo del Banco de Inversiones
    c('XFD127'): _largo(c('C127'), 200), c('XFD130'): _largo(c('H130'), 100), c('XFD137'): _largo(c('F137'), 500), **{f'XFD{r}': _largo(f'E{r}', 3000) for r in ALT},
    c('XFD293'): _largo(c('C293'), 3000), c('XFD367'): _largo(c('C367'), 1000),
    c('XFD140'): _si(f'AND(N({c("F139")})>0,N({c("F140")})>0,N({c("F140")})<N({c("F139")}))'),
    # la capacidad con proyecto supera a la actual, salvo en el mejoramiento a secas
    **{f'XFD{r}': _si(f'AND({D84}<>"",{D84}<>"Mejoramiento",G{r}<>"",N(G{r})<=N(E{r}))') for r in CAP},
    # acciones: 1 costo sin acción o sin factor; 2 una fecha de término anterior a su inicio
    **{f'XFD{r}': f'IF(AND(N(J{r})>0,OR(C{r}="",E{r}="")),1,IF(OR(AND(N(K{r})>0,N(L{r})>0,L{r}<K{r}),AND(N(M{r})>0,N(N{r})>0,N{r}<M{r})),2,0))' for r in ACC},
    c('XFD203'): f'IF(N({CONCURRENTE})=0,0,IF({TOTAL}<=10000000,1,IF({CONCURRENTE}>0.02*{TOTAL},2,0)))',
    c('XFD210'): _si(f'N({c("E210")})>{len(PERIODOS)}'),
    # 5.1 y 5.2 contra el cronograma: por factor, por otro costo y en total
    **{f'XFD{r}': _si(_mal(f'(SUMIF($E${ACC[0]}:$E${OTRAS[-1]},$E${o},$J${ACC[0]}:$J${OTRAS[-1]}))', f'N{r}')) for r, o in zip(FIN_FACTOR, OTRAS)},
    **{f'XFD{r}': _si(_mal(f'N(D{o})', f'N{r}')) for r, o in zip(FIN_OTROS, OTROS)}, c('XFD228'): _si(f'AND({TOTAL}>0,{_mal(TOTAL, c("N228"))})'),
    # aporte: 1 las dos marcas; 2 «sí» sin monto; 3 «no» con monto; 4 mayor que el costo
    c('XFD236'): f'IF(COUNTA({c("D236")},{c("D238")})>1,1,IF(AND({c("D236")}="X",N({c("H236")})<=0),2,IF(AND({c("D238")}="X",N({c("H236")})>0),3,IF(AND({TOTAL}>0,N({c("H236")})>{TOTAL}),4,0))))',
    c('XFD264'): _si(f'AND(N({INICIO_OP})>0,MAX(N{ACC[0]}:N{OTRAS[-1]})>N({INICIO_OP}))'),
    # peligros: 1 nivel medio o mayor sin medida; 2 medida sin nivel; XFC: la medida supera los 200 caracteres
    **{f'XFD{r}': f'IF(AND(E{r}<>"",E{r}<>"Bajo",F{r}=""),1,IF(AND(E{r}="",F{r}<>""),2,0))' for r in PEL}, **{f'XFC{r}': _largo(f'F{r}', 200) for r in PEL},
    c('XFD317'): _si(f'AND(COUNTA(F{PEL[0]}:F{PEL[-1]})>0,N({c("H317")})<=0)'),
    c('XFD350'): _si(f'COUNTA(E{DOC[0]}:E{DOC[-1]})>1'), c('XFD361'): _si(f'COUNTA({c("D361")},{c("D363")})>1'),
}}

# ---------------------------------------------------------------- presentación
FECHA = A.FECHA
FORMATOS = {P: {4: [*MONTOS, SUB_A, SUB_B, TOTAL, *_en('N', [*FIN_FACTOR, *FIN_OTROS, *METAS, F(221), F(227), F(228)]), c('H238'), c('E258'), *_en(ANIOS, BRE), *_en('E F G', CAP), *_en('G I', [*ACC, *OTRAS]), *_en(PERIODOS, METAS),
                    *(x for b in BLOQUE for x in (f'M{b + 4}', f'G{b + 6}')), c('H132')],
                3: [c('F139'), c('F140')], 1: [c('D164'), c('E210'), c('E265'), *(f'K{b + 4}' for b in BLOQUE)], 10: _en('E F G', [CRIT[1]]), FECHA: FECHAS,
                49: [c('I13'), c('E20'), *_en('I', CODIGOS), *_en('H I', DOC)]}}
ALTOS = {P: {
    F(11): 45, F(43): 30, F(84): 22, F(86): 30, F(89): 16, **{r: 30 for r in (F(90), F(91), F(92), F(93), F(94))}, **{r: 30 for a in AMBITO for r in R(a, a + 3)}, **{r: 24 for g in ORGANOS.values() for r in g}, F(71): 24,
    **{r: 20 for r in CODIGOS}, **{r: 28 for r in NOMBRES_UP}, F(127): 26, F(128): 26, **{F(r): 32 for r in R(130, 133)}, F(137): 32, **{r: 110 for r in ALT}, **{r: 40 for r in (*CAP, *BRE)}, **{r: 45 for r in ACC}, F(264): 34, F(203): 32, F(253): 32, F(267): 16, **{r: 18 for r in (*OYM, *FIN_FACTOR, *FIN_OTROS, *METAS, *OTROS)},
    F(293): 60, F(294): 60, F(295): 60, **{r: 40 for r in PEL}, F(319): 34, F(367): 50, F(368): 50, F(369): 50, **{r: 30 for r in DOC}, F(379): 34,
}}
SEPARAR = {P: ['B178:B188', 'J212:J213', 'E212:I212', 'K212:L212', 'K214:L223', 'C221:I221', 'C227:I227', 'C228:I228', 'J242:J244', 'E242:I242', 'E267:K267']}
_h = lambda x, r, y: f'{x}{r}:{y}{r}'
COMBINAR = {P: [
    f'B{F(177)}:B{F(178)}', _h('C', F(11), 'K'), *(_h('E', F(r), 'H') for r in (25, 27, 29, 31)), *(x for b in BLOQUE for x in (_h('F', b, 'J'), _h('G', b + 2, 'J'))), _h('F', F(43), 'J'),
    *(_h('G', F(r), 'K') for r in (52, 53, 59, 60, 66, 67, 71)), *(_h('I', r, 'M') for r in (*CODIGOS, *NOMBRES_UP)), _h('D', F(84), 'F'), _h('D', F(86), 'H'),
    f'C{F(127)}:J{F(128)}', *(_h('H', F(r), 'J') for r in R(130, 133)), *(_h('E', r, 'K') for r in ALT), f'N{F(212)}:N{F(213)}', _h('E', F(212), 'M'), *(_h('C', F(r), 'M') for r in (221, 227, 228)),
    f'N{F(242)}:N{F(244)}', _h('E', F(242), 'M'), _h('E', F(267), 'N'), f'C{F(293)}:K{F(295)}', *(_h('F', r, 'J') for r in PEL), *(_h('H', F(r), 'I') for r in (317, 319, 321)), f'C{F(367)}:K{F(369)}', _h('B', F(379), 'K'),
]}


def _aspecto():
    """El recuadro de las celdas nuevas, copiado de una celda del formato (el total de la J pasa a la N antes de pisar la J)."""
    a = {}
    for r in (*R(F(212), F(228)), *R(F(242), F(251))):
        medio = 'F' if r in (F(212), F(242)) else 'H'
        a[f'N{r}'] = f'J{r}'
        for x in 'I J K L M'.split():
            a[f'{x}{r}'] = f'{medio}{r}'
    for r in (F(166), *BRE):
        for x in 'I J K L M N'.split():
            a[f'{x}{r}'] = f'H{r}'
    for r in R(F(267), F(272)):
        for x in 'L M N'.split():
            a[f'{x}{r}'] = f'J{r}'
    for r in (*R(F(90), F(94)), *(r for g in AMBITO for r in R(g, g + 3))):
        for x in LUGARES[1:]:
            a[f'{x}{r}'] = f'D{r}'
    for r in (F(89), F(108), F(113)):
        for x in LUGARES:
            a[f'{x}{r}'] = c('E213')
    for r in ACC:
        a[f'B{r}'] = f'C{r}'
    a[f'B{F(178)}'] = f'B{F(177)}'
    for r in OTRAS:  # el formato dejó sin recuadro algunas de estas
        for x in 'H I J'.split():
            a[f'{x}{r}'] = f'G{r}'
    caja = c('D84')
    for r, cols in ((F(84), 'E F'), (F(86), 'E F G H'), *((F(r), 'F G H') for r in (25, 27, 29, 31)), *((r, 'J K L M') for r in (*CODIGOS, *NOMBRES_UP)), *((F(r), 'H I J') for r in R(130, 133)), *((F(r), 'H I') for r in (317, 319, 321))):
        for x in cols.split():
            a[f'{x}{r}'] = caja
    return a


ASPECTO = {P: _aspecto()}
CENTRADAS = {P: [*MARCAS, *FECHAS, *_en(LUGARES, [F(89), F(108), F(113)]), *_en('E', PEL), *_en('E F H', ACC), c('E209'), c('E210'), *_en(ANIOS, [F(166)]), *_en('N', [F(212), F(242)])]}
A.AREA_IMPRESION = {P: f'$A$2:$N${F(384) + 1}'}

for _n in 'INGRESOS EDITABLES VALORES VACIAR LISTAS FORMULAS AUXILIARES FORMATOS ALTOS SEPARAR COMBINAR ASPECTO CENTRADAS'.split():
    setattr(M, _n, globals()[_n])


if __name__ == '__main__':
    argv = sys.argv[1:]
    collabora = None
    if '--collabora' in argv:
        i = argv.index('--collabora')
        collabora = argv[i + 1]
        del argv[i:i + 2]
    sys.stdout.reconfigure(encoding='utf-8')
    destino = argv[1] if len(argv) > 1 else SALIDA
    M.preparar(argv[0] if argv else FUENTE, destino)
    if collabora:
        H.recalcular(destino, collabora)
    sys.path.insert(0, os.path.dirname(AQUI))
    from quitar_nombres import main as poner_entidad
    poner_entidad(destino, 'MEF')
