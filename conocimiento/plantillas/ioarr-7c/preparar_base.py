"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 07-C oficial
(fuentes/mef/Formato7C_directiva001_2019EF6301.xlsx: «Registro de IOARR», Directiva N° 001-2019-EF/63.01).

El formato oficial es una sola hoja y trae cada cuadro con pocas filas y la indicación de repetirlas («…», «n», «se puede
incluir más de…»). En la plataforma no se insertan filas, así que la base los trae ya ampliados. Hace, en este orden:

  a) limpiar_libro.py: nombres rotos y vínculos.
  b) Amplía los cuadros (PLAN: filas; COLUMNAS: meses y años). Las filas nuevas copian el estilo de las del formato.
  c) Vacía los textos de muestra que estaban donde se escribe («Activo 1», «Acción n», las instrucciones dentro de los
     recuadros: pasan a la ayuda de cada campo) y el rótulo suelto de I73 (repetía C71 en minúsculas).
  d) Fórmulas que el formato deja a mano y son sumas o copias de otro cuadro: C.2 toma los activos de F.1 y de G.2; F.2, F.3,
     F.4 y G.3 toman los suyos; los totales; y los incrementos de capacidad de E.1 y E.2.1 ((final − diseño) ÷ diseño).
  e) Listas: tipo de IOARR, factor productivo, estado del activo, ámbito, nivel de gobierno, «Sí/No» y las casillas «X».
  f) Celdas auxiliares (columnas XFC y XFD) con las que la revisión comprueba topes y cuadres.
  g) Protección: solo quedan libres las celdas que se llenan. Papel A4 horizontal a lo ancho.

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

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato7C_directiva001_2019EF6301.xlsx')
SALIDA = os.path.join(AQUI, 'base.xlsx')
HOJA = 'Formato 07-C IOARR'

# ---------------------------------------------------------------- tamaño de los cuadros
INDICADORES, LUGARES, BLOQUES_D1 = 2, 4, 3
ACTIVOS, SIMPLES = 12, 8            # activos del registro completo (F) y del simplificado (G)
TERRENOS, INTERFERENCIAS, REPUESTOS, ACTIVOS_MASIVA, UPS = 3, 8, 10, 5, 30
MESES, MESES_G, ANIOS = 18, 12, 10

# Filas de origen, en el orden de la base. Una celda combinada dentro de un grupo se repite en cada copia.
# La fila 29 (rótulo y recuadro ancho) también sirve de molde para dos datos que el formato deja sin espacio.
PLAN = [
    R(1, 31), *[[32]] * INDICADORES, *[[33]] * INDICADORES, R(34, 75), *[[76]] * LUGARES, R(77, 86), *[[87]] * (ACTIVOS + SIMPLES), R(89, 95),
    *[[96, 29, *R(96, 107)]] * BLOQUES_D1, R(108, 231), *[[232]] * TERRENOS, R(233, 250), [29], R(252, 255), *[[256]] * INTERFERENCIAS, R(258, 274),
    *[[275]] * REPUESTOS, R(279, 377), *[[378]] * ACTIVOS_MASIVA, R(379, 388), *[[389]] * UPS, R(396, 407), *[[408]] * ACTIVOS, R(414, 431),
    *[[432]] * ACTIVOS, R(435, 448), *[[449]] * ACTIVOS, R(452, 462), *[[463]] * ACTIVOS, R(466, 493), *[[494]] * SIMPLES, R(500, 515), *[[516]] * SIMPLES, R(519, 561),
]
# (primera fila, última, columna que se repite, cuántas se agregan), con las filas del formato oficial.
COLUMNAS = [(430, 442, 'J', MESES - 7), (447, 451, 'J', MESES - 6), (461, 466, 'J', ANIOS - 7), (492, 499, 'K', MESES_G - 3), (514, 518, 'J', ANIOS - 7)]


def F(origen, copia=0):
    """Fila de la base que corresponde a una fila del formato (la copia k-ésima, si se repite)."""
    return [i + 1 for i, r in enumerate(r for g in PLAN for r in g) if r == origen][copia]


_c = lambda a, n: [letras(numero(a) + k) for k in range(n)]
# Primera fila de datos de cada cuadro, en la base.
CAL, COB, UBI, C2 = F(32), F(33), F(76), F(87)
D1 = [{'que': F(29, k + 1), 'si': F(99, k), 'no': F(101, k), 'inv': F(105, k), 'sin': F(107, k)} for k in range(BLOQUES_D1)]
TER, PI_INT, INT, REP, MAS, UP = F(232), F(29, BLOQUES_D1 + 1), F(256), F(275), F(378), F(389)
F1, ET, F2, F2O, F3, F4, F4T = F(408), F(414), F(432), F(437), F(449), F(463), F(466)
G2, ETG, G3 = F(494), F(500), F(516)
MES, MES3, ANIO, MESG = _c('E', MESES), _c('F', MESES), _c('E', ANIOS), _c('J', MESES_G)
TOT2, TOT3 = letras(numero('E') + MESES), letras(numero('F') + MESES)
TOTAL, CONTROL, SUB2, SUB2O, TOTAL2 = F(417), F(419), F(435), F(440), F(442)
TOTALG, CONTROLG = F(503), F(505)
MOD, FTE, MODG, FTEG = F(471), F(479), F(524), F(532)
FF1, FF2, FF3, FF4 = R(F1, F1 + ACTIVOS - 1), R(F2, F2 + ACTIVOS - 1), R(F3, F3 + ACTIVOS - 1), R(F4, F4 + ACTIVOS - 1)
FG2, FG3 = R(G2, G2 + SIMPLES - 1), R(G3, G3 + SIMPLES - 1)

# ---------------------------------------------------------------- celdas que se llenan
TEXTOS_LARGOS = [F(r) for r in (124, 129, 132, 148, 167, 200, 207, 223, 236, 244, 267, 282, 306, 313, 334, 346, 368)]
INGRESOS = [
    'C8', 'E10', 'E14', 'E15', 'I15', 'E19', 'E21', 'E23', 'E25', 'G27', 'F29', *cols('G I J', CAL, COB + INDICADORES - 1), f'F{F(35)}',
    *(f'H{F(r)}' for r in (43, 44, 45, 46, 49, 50, 51, 52, 55, 56, 57, 58, 61)), f'F{F(67)}', f'F{F(71)}', *cols('C D E F G', UBI, UBI + LUGARES - 1),
    *(x for b in D1 for x in (f'F{b["que"]}', f'D{b["si"]}', f'H{b["si"]}', f'L{b["si"]}', f'D{b["no"]}', f'H{b["no"]}', f'D{b["inv"]}', f'H{b["inv"]}', f'D{b["sin"]}')),
    f'H{F(113)}', f'H{F(115)}', *(f'C{r}' for r in TEXTOS_LARGOS), *cols('K', F(138), F(143)), *(f'H{F(r)}' for r in (150, 152, 154, 156)),
    *(f'H{F(r)}' for r in (173, 174, 175, 178, 179, 183, 186, 188, 190)), f'K{F(218)}', f'K{F(220)}', f'E{F(228)}', *cols('C D E F G', TER, TER + TERRENOS - 1),
    f'F{PI_INT}', *cols('C D', INT, INT + INTERFERENCIAS - 1), *cols('C E', REP, REP + REPUESTOS - 1), *(f'G{F(r)}' for r in (290, 292, 294, 296, 298, 321, 323, 325)),
    f'H{F(330)}', *(f'H{F(r)}' for r in (355, 357, 359, 361, 363)), *cols('C E', MAS, MAS + ACTIVOS_MASIVA - 1), f'E{F(381)}', f'E{F(383)}', *cols('C D F I K', UP, UP + UPS - 1),
    *cols('C D E F G H I J K', F1, F1 + ACTIVOS - 1), f'I{ET}:I{ET + 2}', f'I{CONTROL}', f'E{F(424)}', f'E{F(428)}', *cols(MES, F2, F2 + ACTIVOS - 1), *cols(MES, F2O, F2O + 2),
    *cols(MES3, F3, F3 + ACTIVOS - 1), f'G{F(455)}', f'G{F(459)}', *cols(ANIO, F4, F4 + ACTIVOS - 1), f'F{MOD}:F{MOD + 3}', f'F{FTE}:F{FTE + 4}',
    *cols('C D E F G H I', G2, G2 + SIMPLES - 1), *cols(MESG, G2, G2 + SIMPLES - 1), f'I{ETG}:I{ETG + 2}', f'I{CONTROLG}', f'G{F(512)}', *cols(ANIO, G3, G3 + SIMPLES - 1),
    f'F{MODG}:F{MODG + 3}', f'F{FTEG}:F{FTEG + 4}',
]
# Adjuntos (el Banco de Inversiones los pide como archivo) y la línea del convenio: los escribe la persona, no la IA.
EDITABLES = [f'D{F(80)}', f'F{F(134)}', f'E{F(239)}', f'F{F(343)}', f'E{F(374)}', f'B{F(554)}']

# ---------------------------------------------------------------- textos y números fijos
VALORES = {
    **{f'C{b["que"]}': f'Inversión {k + 1}: activo o tipo de inversión al que se refiere' for k, b in enumerate(D1)}, f'C{PI_INT}': 'Nombre del proyecto de inversión en formulación y evaluación',
    f'H{TOTAL}': 'COSTO TOTAL DE INVERSION (A)', f'H{CONTROL}': 'CONTROL CONCURRENTE* (hasta 2% de A)', f'G{TOTALG}': 'COSTO TOTAL DE INVERSION (A)', f'G{CONTROLG}': 'CONTROL CONCURRENTE* (hasta 2% de A)',
    f'I{F(330)}': '(soles)', **{f'{c}{F(431)}': k + 1 for k, c in enumerate(MES)}, **{f'{c}{F(448)}': k + 1 for k, c in enumerate(MES3)}, **{f'{c}{F(462)}': k + 1 for k, c in enumerate(ANIO)},
    **{f'{c}{F(493)}': f'mes {k + 1}' for k, c in enumerate(MESG)}, **{f'{c}{F(515)}': k + 1 for k, c in enumerate(ANIO)},
}

# ---------------------------------------------------------------- fórmulas
_copia = lambda ref: f'IF({ref}="","",{ref})'
_suma = lambda cs, r: f'IF(COUNT({cs[0]}{r}:{cs[-1]}{r})=0,"",SUM({cs[0]}{r}:{cs[-1]}{r}))'
_activo = lambda r: f'IF(E{r}="",IF(D{r}="","",D{r}),E{r})'  # una liberación de interferencias no lleva activo
_rg = lambda c: f'${c}${F1}:${c}${G2 + SIMPLES - 1}'         # de F.1 a G.2: las filas del medio no tienen número en XFC
FORMULAS = {
    f'H{F(158)}': f'IF(OR(N(H{F(152)})=0,N(H{F(156)})=0),"",H{F(156)}/H{F(152)}-1)', f'H{F(192)}': f'IF(OR(N(H{F(186)})=0,N(H{F(190)})=0),"",H{F(190)}/H{F(186)}-1)',
    f'I{TOTAL}': f'SUM(I{F1}:I{ET + 2})', f'I{TOTALG}': f'SUM(I{G2}:I{ETG + 2})', f'E{F(488)}': f'IF(OR(XFD2=0,C8=""),"",C8)',
    f'{TOT2}{SUB2}': f'SUM({TOT2}{F2}:{TOT2}{F2 + ACTIVOS - 1})', f'{TOT2}{SUB2O}': f'SUM({TOT2}{F2O}:{TOT2}{F2O + 2})', f'{TOT2}{TOTAL2}': f'{TOT2}{SUB2}+{TOT2}{SUB2O}',
    **{f'{TOT2}{F2O + k}': _suma(MES, F2O + k) for k in range(3)}, **{f'{c}{F4T}': f'IF(COUNT({c}{F4}:{c}{F4 + ACTIVOS - 1})=0,"",SUM({c}{F4}:{c}{F4 + ACTIVOS - 1}))' for c in ANIO},
}
for k in range(ACTIVOS + SIMPLES):
    m = f'MATCH({k + 1},{_rg("XFC")},0)'
    FORMULAS[f'C{C2 + k}'] = f'IFERROR(IF({m}<={ACTIVOS},"Sí","No"),"")'
    for c, de in zip('DEFG', 'CDEF'):
        FORMULAS[f'{c}{C2 + k}'] = f'IFERROR(T(INDEX({_rg(de)},{m})),"")'
for r1, r2, r3, r4 in zip(FF1, FF2, FF3, FF4):
    FORMULAS.update({f'C{r2}': _copia(f'D{r1}'), f'D{r2}': _copia(f'E{r1}'), f'{TOT2}{r2}': _suma(MES, r2), f'C{r3}': _copia(f'D{r1}'), f'D{r3}': _copia(f'E{r1}'),
                     f'E{r3}': _copia(f'G{r1}'), f'{TOT3}{r3}': _suma(MES3, r3), f'C{r4}': _activo(r1)})
for r2, r3 in zip(FG2, FG3):
    FORMULAS[f'C{r3}'] = _activo(r2)

TIPOS = ['Optimización', 'Ampliación marginal del servicio', 'Ampliación marginal de la edificación u obra civil', 'Ampliación marginal - Adquisición de terrenos',
         'Ampliación marginal - Liberación de interferencias', 'Reposición', 'Rehabilitación']
FACTORES = ['Infraestructura', 'Equipo', 'Mobiliario', 'Vehículo', 'Terreno', 'Intangible', 'Infraestructura natural']
_l = lambda xs: '"' + ','.join(xs) + '"'
assert max(len(_l(x)) for x in (TIPOS, FACTORES)) <= 255
X = '"X"'
LISTAS = {
    **{f'{c}:{c}': X for c in ('E14', 'E15', *(f'D{b[k]}' for b in D1 for k in ('si', 'no', 'inv', 'sin')))}, f'K{F(138)}:K{F(143)}': X,
    **{f'F{a}:F{a + n}': X for a, n in ((MOD, 3), (FTE, 4), (MODG, 3), (FTEG, 4))},
    **{f'H{F(r)}:H{F(r)}': _l(['Gobierno Nacional', 'Gobierno Regional', 'Gobierno Local']) for r in (43, 49, 55)},
    **{f'C{a}:C{a + n - 1}': _l(TIPOS) for a, n in ((F1, ACTIVOS), (G2, SIMPLES))}, **{f'F{a}:F{a + n - 1}': _l(FACTORES) for a, n in ((F1, ACTIVOS), (G2, SIMPLES))},
    f'G{F(292)}:G{F(292)}': _l(['Regular', 'Malo', 'Muy malo', 'Irrecuperable']), f'H{F(357)}:H{F(357)}': _l(['Regular', 'Malo', 'Muy malo']),
    f'E{F(383)}:E{F(383)}': _l(['Distrital', 'Provincial', 'Departamental', 'Nacional']),
}

# ---------------------------------------------------------------- celdas auxiliares de revisión
_n = lambda r: f'C{r}&D{r}&E{r}'
_tipo = lambda t: f'COUNTIF(C{F1}:C{F1 + ACTIVOS - 1},"{t}")'
_reh = lambda op: f'SUMPRODUCT((C{F1}:C{F1 + ACTIVOS - 1}="Rehabilitación")*(F{F1}:F{F1 + ACTIVOS - 1}{op}"Infraestructura"))'
_sin_masiva = lambda x: f'IF(AND({x}>0,XFD10=0),1,0)'
_ultimo = lambda cs, a, b: 'MAX(' + ','.join(f'IF(SUM({c}{a}:{c}{b})>0,{k + 1},0)' for k, c in enumerate(cs)) + ')'
_AT = f'{F1 + ACTIVOS - 1}'
AUXILIARES = {
    # 1 y 2: activos del registro completo y del simplificado; 3 a 9 y 11: qué partes de E corresponden; 10: inversión masiva
    'XFD1': f'COUNT(XFC{F1}:XFC{_AT})', 'XFD2': f'COUNT(XFC{G2}:XFC{G2 + SIMPLES - 1})',
    'XFD3': f'IF({_tipo(TIPOS[0])}>0,1,0)', 'XFD4': f'IF({_tipo(TIPOS[1])}>0,1,0)', 'XFD5': _sin_masiva(_tipo(TIPOS[2])), 'XFD6': f'IF({_tipo(TIPOS[3])}>0,1,0)',
    'XFD7': f'IF({_tipo(TIPOS[4])}>0,1,0)', 'XFD8': _sin_masiva(_tipo(TIPOS[5])), 'XFD9': _sin_masiva(_reh('=')), 'XFD11': _sin_masiva(_reh('<>')), 'XFD12': _sin_masiva(_tipo(TIPOS[6])),
    'XFD10': f'IF(COUNTA(C{MAS}:C{MAS + ACTIVOS_MASIVA - 1},D{UP}:D{UP + UPS - 1})>0,1,0)', 'XFD13': 'IF(AND(XFD1>0,XFD10=0),1,0)', 'XFD14': 'IF(XFD1>0,1,0)', 'XFD15': 'IF(XFD2>0,1,0)',
    'XFD16': f'IF(AND(XFD1+XFD2>0,XFD10=0),1,0)',
    **{f'XFC{r}': f'IF({_n(r)}="","",{1 if r == F1 else f"COUNT(XFC{F1}:XFC{r - 1})+1"})' for r in FF1},
    **{f'XFC{r}': f'IF({_n(r)}="","",COUNT(XFC{F1}:XFC{r - 1})+1)' for r in FG2},
    # contribución a la cobertura: solo optimización y ampliación marginal del servicio (Lineamientos, tabla 3.2)
    f'XFD{COB}': f'IF(AND(COUNT(J{COB}:J{COB + INDICADORES - 1})>0,XFD1+XFD2>0,COUNTIF(C{F1}:C{G2 + SIMPLES - 1},"{TIPOS[0]}")+COUNTIF(C{F1}:C{G2 + SIMPLES - 1},"{TIPOS[1]}")=0),1,0)',
    # rehabilitación ÷ dimensión de la UP
    f'XFD{F(325)}': f'IF(OR(N(G{F(323)})=0,N(G{F(325)})=0),"",G{F(325)}/G{F(323)})',
    # término antes del inicio (XFD) ; cronogramas contra el costo y la cantidad de F.1
    **{f'XFD{r}': f'IF(AND(N(J{r})>0,N(K{r})>0,N(K{r})<N(J{r})),1,0)' for r in FF1},
    **{f'XFD{b}': f'IF(COUNT({MES[0]}{b}:{MES[-1]}{b})>0,ROUND({TOT2}{b}-N(I{a}),2),"")' for a, b in zip(FF1, FF2)},
    **{f'XFD{F2O + k}': f'IF(COUNT({MES[0]}{F2O + k}:{MES[-1]}{F2O + k})>0,ROUND({TOT2}{F2O + k}-N(I{ET + k}),2),"")' for k in range(3)},
    **{f'XFD{b}': f'IF(COUNT({MES3[0]}{b}:{MES3[-1]}{b})>0,ROUND({TOT3}{b}-N(H{a}),2),"")' for a, b in zip(FF1, FF3)},
    f'XFD{TOTAL}': f'IF(AND({TOT2}{TOTAL2}>0,I{TOTAL}>0),ROUND({TOT2}{TOTAL2}-I{TOTAL},2),"")',
    f'XFD{ET}': f'IF(AND(XFD1>0,I{TOTAL}>0),SUM(I{F1}:I{_AT}),"")',
    f'XFD{F(428)}': f'IF(N(E{F(428)})=0,"",{_ultimo(MES, F2, F2O + 2)}-E{F(428)})',
    f'XFD{F(459)}': f'IF(OR(N(G{F(459)})=0,COUNT({ANIO[0]}{F4}:{ANIO[-1]}{F4 + ACTIVOS - 1})=0),"",{_ultimo(ANIO, F4, F4 + ACTIVOS - 1)}-G{F(459)})',
    # control concurrente: solo si el costo supera los 10 millones, y hasta el 2 %
    **{f'XFD{c}': f'IF(N(I{c})=0,"",IF(I{t}<=10000000,2,IF(I{c}>I{t}*0.02+0.5,1,0)))' for c, t in ((CONTROL, TOTAL), (CONTROLG, TOTALG))},
    **{f'XFD{r}': f'IF(COUNT({MESG[0]}{r}:{MESG[-1]}{r})>0,ROUND(SUM({MESG[0]}{r}:{MESG[-1]}{r})-N(I{r}),2),"")' for r in FG2},
    f'XFD{F(512)}': f'IF(OR(N(G{F(512)})=0,COUNT({ANIO[0]}{G3}:{ANIO[-1]}{G3 + SIMPLES - 1})=0),"",{_ultimo(ANIO, G3, G3 + SIMPLES - 1)}-G{F(512)})',
    f'XFD{MOD}': f'COUNTIF(F{MOD}:F{MOD + 3},"X")', f'XFD{MODG}': f'COUNTIF(F{MODG}:F{MODG + 3},"X")',
}

# ---------------------------------------------------------------- presentación
FECHA = A.FECHA
FORMATOS = {
    4: [*cols('J', CAL, COB + INDICADORES - 1), *(f'H{F(r)}' for r in (152, 154, 156, 173, 174, 178, 179, 186, 188, 190)), f'E{F(228)}', *(f'G{F(r)}' for r in (294, 298, 323, 325)), f'H{F(330)}',
        f'H{F(359)}', f'H{F(363)}', f'H{F1}:I{_AT}', f'I{ET}:I{TOTAL}', f'I{CONTROL}', *cols([*MES, TOT2], F2, TOTAL2), *cols([*MES3, TOT3], F3, F3 + ACTIVOS - 1), *cols(ANIO, F4, F4T),
        f'H{G2}:I{G2 + SIMPLES - 1}', *cols(MESG, G2, G2 + SIMPLES - 1), f'I{ETG}:I{TOTALG}', f'I{CONTROLG}', *cols(ANIO, G3, G3 + SIMPLES - 1)],
    10: [f'H{F(158)}', f'H{F(192)}'], FECHA: cols('J K', F1, F1 + ACTIVOS - 1),
    0: [*(f'G{F(r)}' for r in (290, 296)), *(f'H{F(r)}' for r in (355, 361)), f'E{F(428)}', f'G{F(459)}', f'G{F(512)}'],
}
ALTOS = {
    8: 54, 15: 36, **{r: 36 for r in (19, 21, 23, 25, 27, 29, F(35))}, **{CAL + k: 54 for k in range(2 * INDICADORES)}, **{F(r): 30 for r in (44, 45, 50, 51, 56, 57, 61)}, F(71): 45,
    **{UBI + k: 36 for k in range(LUGARES)}, **{C2 + k: 54 for k in range(ACTIVOS + SIMPLES)}, **{b['que']: 45 for b in D1}, **{b['si']: 36 for b in D1}, **{b['no']: 90 for b in D1}, **{b['inv']: 45 for b in D1},
    F(113): 36, F(115): 36, F(129): 220, F(132): 200, F(148): 260, F(167): 220, F(150): 36, F(183): 36, F(218): 75, F(220): 45, F(236): 220, **{TER + k: 36 for k in range(TERRENOS)}, PI_INT: 60,
    **{INT + k: 45 for k in range(INTERFERENCIAS)}, **{REP + k: 60 for k in range(REPUESTOS)}, **{MAS + k: 60 for k in range(ACTIVOS_MASIVA)}, F(381): 45, **{UP + k: 40 for k in range(UPS)},
    **{F(r) + k: a for r, n, a in ((124, 3, 75), (200, 5, 60), (207, 5, 60), (223, 3, 60), (244, 3, 50), (267, 5, 60), (282, 5, 36), (306, 5, 60), (313, 5, 60), (334, 5, 45), (346, 5, 45), (368, 5, 50)) for k in range(n)},
    **{r: 60 for r in FF1}, **{r: 40 for r in (*FF2, *FF3, *FF4, *FG3)}, **{r: 60 for r in FG2}, ET: 54, CONTROL: 36, F(488): 45, F(554): 36, F(421): 18,
}
COMBINAR = ['C8:J8', 'G27:K27', *(f'F{r}:J{r}' for r in (29, F(35), F(71), PI_INT, *(b['que'] for b in D1))), f'C{PI_INT}:E{PI_INT}', *(f'C{b["que"]}:E{b["que"]}' for b in D1), f'H{F(113)}:I{F(113)}', f'H{F(115)}:I{F(115)}',
            f'K{F(218)}:L{F(218)}', f'K{F(220)}:L{F(220)}', f'C{F(218)}:J{F(218)}', *(f'E{r}:L{r}' for r in (*R(REP, REP + REPUESTOS - 1), *R(MAS, MAS + ACTIVOS_MASIVA - 1))), f'E{F(488)}:J{F(488)}']
ANCHO_NUEVO = 15  # columnas que se agregan (un costo de más de un millón salía «###»)
ULTIMA = F(558)
# Lo que quita la preparación: filas «…» y «n» de cada cuadro y la 251 (su dato pasa a un recuadro ancho), celdas combinadas,
# textos sueltos, y los rótulos que conservan su propio ajuste de texto.
ESPERADAS = {88, 251, 257, *R(276, 278), *R(390, 395), *R(409, 413), 433, 434, 450, 451, 464, 465, *R(495, 499), 517, 518}
SEPARAR, VACIAR, SIN_AJUSTE = [], {f'I{F(73)}'}, {f'C{b["que"]}' for b in D1}


def preparar(fuente, salida):
    """Todo lo propio del formato está en las constantes de arriba: el Formato N° 07-D las cambia por las suyas."""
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
    assert list(hojas) == [HOJA], hojas
    ruta = hojas[HOJA]
    estilos = A.Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = dict.fromkeys(('vaciadas', 'desbloqueadas', 'bloqueadas', 'formulas', 'listas', 'listas_rotas', 'listas_repuestas', 'auxiliares', 'combinadas', 'estilos_columna', 'filas'), 0)

    q = A.Cuadro(files[ruta].decode('utf-8'))
    for f1, f2, col, n in COLUMNAS:
        q.columnas(f1, f2, col, n)
    antes = len(q.h.filas)
    q.comb = [m for m in q.comb if m not in [(*H.partir(a), *H.partir(b)) for a, b in (x.split(':') for x in SEPARAR)]]
    perdidas = q.repetir(PLAN)
    assert set(perdidas) <= ESPERADAS, set(perdidas) - ESPERADAS
    cuenta['filas'] = len(q.h.filas) - antes
    q.comb += [m for m in ((*H.partir(a), *H.partir(b)) for a, b in (x.split(':') for x in COMBINAR)) if m not in q.comb]
    h = q.h
    ingresos, editables = set(celdas(INGRESOS)), set(celdas(EDITABLES))
    libres = ingresos | editables
    assert not ingresos & editables
    tapadas = {f'{letras(c)}{r}' for c1, r1, c2, r2 in q.comb for r in range(r1, r2 + 1) for c in range(c1, c2 + 1) if (c, r) != (c1, r1)}
    for que, grupo in (('ingreso', libres), ('valor', set(VALORES)), ('fórmula', set(FORMULAS))):
        assert not grupo & tapadas, (que, 'tapado por una celda combinada', sorted(grupo & tapadas)[:9])
    assert not libres & (set(VALORES) | set(FORMULAS)) and not set(VALORES) & set(FORMULAS)
    formatos = {ref: f for f, rs in FORMATOS.items() for ref in celdas(rs)}
    for ref, f in AUXILIARES.items():
        c = h.celda(ref, crear=True)
        assert c[1] is None, ref
        c[1] = f'<f>{escapar(f)}</f>'
        cuenta['auxiliares'] += 1
    for ref in [*libres, *FORMULAS, *VALORES]:
        h.celda(ref, crear=True)
    centradas = {ref for ref in libres if any(ref in celdas([r]) for r in LISTAS)} | {f'C{C2 + k}' for k in range(ACTIVOS + SIMPLES)}
    for n, (fattrs, cs) in h.filas.items():
        for col, c in cs.items():
            a, dentro = c
            ref = f'{letras(col)}{n}'
            if ref in FORMULAS:
                cuenta['formulas'] += 1
                a, dentro = H.sin_tipo(a), f'<f>{escapar(FORMULAS[ref])}</f>'
            elif ref in VALORES:
                v = VALORES[ref]
                a, dentro = (H.sin_tipo(a), f'<v>{v}</v>') if isinstance(v, int) else (H.sin_tipo(a) + ' t="inlineStr"', f'<is><t>{escapar(v)}</t></is>')
            elif ref in ingresos or ref in VACIAR:
                cuenta['vaciadas'] += dentro is not None
                a, dentro = H.sin_tipo(a), None
            elif dentro is not None and '<f' in dentro and col < 16383:
                raise AssertionError((ref, 'fórmula del formato que no está en FORMULAS', dentro[:80]))
            s, libre = H.estilo_de(a), ref in libres
            nuevo = s
            if estilos.bloqueado(nuevo) == libre:
                nuevo = estilos.con_bloqueo(nuevo, not libre)
                cuenta['desbloqueadas' if libre else 'bloqueadas'] += 1
            if ref in formatos:
                nuevo = estilos.con_formato(nuevo, formatos[ref])
            if (ref in libres or ref in FORMULAS or ref in VALORES) and ref not in SIN_AJUSTE:
                nuevo = estilos.con_texto(nuevo)
            if ref in libres or ref in FORMULAS:
                nuevo = estilos.con_centro(nuevo, ref in centradas)
            if nuevo != s:
                a = H.con_estilo(a, nuevo)
            c[0], c[1] = a, dentro
        fm = re.search(r'\bs="(\d+)"', fattrs)
        if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
            h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')
    for r, alto in ALTOS.items():
        at = re.sub(r'\s(?:ht|customHeight|spans|hidden)="[^"]*"', '', h.filas[r][0])
        h.filas[r][0] = f'{at} ht="{alto}" customHeight="1"'

    x = q.xml()
    x = re.sub(r'<rowBreaks\b.*?</rowBreaks>|<colBreaks\b.*?</colBreaks>|<legacyDrawing\b[^>]*/>', '', x, flags=re.S)
    x = H.listas(x, LISTAS, libres, cuenta)
    # anchos: de M en adelante, las columnas de los meses
    cs = [m.group(0) for m in re.finditer(r'<col\b[^>]*/>', x[:x.index('<sheetData')])]
    dentro = [c for c in cs if int(re.search(r'\bmin="(\d+)"', c).group(1)) < numero('M')]
    dentro = [re.sub(r'\bmax="(\d+)"', lambda m: f'max="{min(int(m.group(1)), numero("L"))}"', c) for c in dentro]
    nuevas = f'<col min="{numero("M")}" max="{numero(TOT3)}" width="{ANCHO_NUEVO}" customWidth="1"/>'
    x = re.sub(r'<cols>.*?</cols>', f'<cols>{"".join(dentro)}{nuevas}</cols>', x, count=1, flags=re.S)
    x = H.bloquear_columnas_y_filas(x, estilos, cuenta)
    x = H.proteger(x)
    x = re.sub(r'\s+(?:tabSelected|topLeftCell|codeName|zoomScaleSheetLayoutView|zoomScaleNormal)="[^"]*"|\s+view="pageBreakPreview"', '', x)
    x = re.sub(r'\bzoomScale="\d+"', 'zoomScale="70"', x)
    x = re.sub(r'<selection\b[^>]*/>', '', x)
    x = re.sub(r'<sheetPr\s*/>|<sheetPr\b[^>]*>.*?</sheetPr>|<sheetPr\b[^>]*/>', '', x, flags=re.S)
    x = re.sub(r'<dimension\b[^>]*/>', '', x)
    i = x.index('<sheetViews')
    x = x[:i] + '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>' + x[i:]
    x = re.sub(r'<pageSetup\b[^>]*/>', '<pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/>', x)
    files[ruta] = x.encode('utf-8')

    st = estilos.a_xml()
    fecha = f'<numFmt numFmtId="{FECHA}" formatCode="dd/mm/yyyy"/>'
    m = re.search(r'<numFmts count="(\d+)">', st)
    assert not re.search(rf'numFmtId="{FECHA}"\s+formatCode', st)
    st = st.replace(m.group(0), f'<numFmts count="{int(m.group(1)) + 1}">{fecha}', 1) if m else re.sub(r'(<styleSheet\b[^>]*>)', rf'\1<numFmts count="1">{fecha}</numFmts>', st, count=1)
    files['xl/styles.xml'] = st.encode('utf-8')

    quitar_partes(files, ruta)
    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+(?:activeTab|firstSheet|codeName)="[^"]*"', '', wb)
    wb = re.sub(r'<mc:AlternateContent\b.*?</mc:AlternateContent>', '', wb, flags=re.S)
    wb, veces = re.subn(r"(<definedName\b[^>]*name=\"_xlnm\.Print_Area\"[^>]*>)[^<]*", rf"\g<1>'{HOJA}'!$B$2:${TOT3}${ULTIMA}", wb)
    assert veces == 1, veces
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    H.escribir(salida, files, fechas)
    print(f'b) filas agregadas {cuenta["filas"]}')
    print(f'c) celdas de ingreso {len(ingresos)} ({cuenta["vaciadas"]} traían un texto de muestra); bloqueadas {cuenta["bloqueadas"]}, desbloqueadas {cuenta["desbloqueadas"]}')
    print(f'd) fórmulas {cuenta["formulas"]}; auxiliares {cuenta["auxiliares"]}; celdas con lista {cuenta["listas"]}')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


def quitar_partes(files, ruta):
    """La impresora de quien guardó el libro, la cadena de cálculo y los datos del autor."""
    rel = ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels'
    if rel in files:
        files[rel] = re.sub(r'<Relationship\b[^>]*Type="[^"]*/printerSettings"[^>]*/>', '', files[rel].decode('utf-8')).encode('utf-8')
    wr = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    files['xl/_rels/workbook.xml.rels'] = re.sub(r'<Relationship\b[^>]*Type="[^"]*/calcChain"[^>]*/>', '', wr).encode('utf-8')
    for n in [n for n in files if 'printerSettings' in n or n == 'xl/calcChain.xml']:
        del files[n]
    ct = files['[Content_Types].xml'].decode('utf-8')
    files['[Content_Types].xml'] = re.sub(r'<Override\b[^>]*PartName="/([^"]+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in files else '', ct).encode('utf-8')
    if 'docProps/core.xml' in files:
        files['docProps/core.xml'] = re.sub(r'(<dc:creator>|<cp:lastModifiedBy>)[^<]*', r'\1MEF', files['docProps/core.xml'].decode('utf-8')).encode('utf-8')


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
