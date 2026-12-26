"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 07-D oficial
(fuentes/mef/Formato7D.xlsx: «Registro de IOARR - Estado de Emergencia», Directiva N° 001-2019-EF/63.01).

Es un formato hermano del 07-C y se prepara igual (ver ../ioarr-7c/preparar_base.py, que hace el trabajo): cuadros ampliados,
textos de muestra vaciados, fórmulas de totales y copias, listas, celdas auxiliares y protección. Aquí van solo las
diferencias: no tiene brecha, situación registral, terrenos, interferencias ni costo de mantenimiento, y el incremento de
capacidad se calcula sobre la capacidad ACTUAL (el 07-D no pide la de diseño).

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_7c', os.path.join(AQUI, '..', 'ioarr-7c', 'preparar_base.py'))
C7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C7)
A, H, cols, R, celdas = C7.A, C7.H, C7.cols, C7.R, C7.celdas
letras, numero = C7.letras, C7.numero

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato7D.xlsx')
SALIDA = os.path.join(AQUI, 'base.xlsx')
HOJA = 'Formato 07 -D'

# ---------------------------------------------------------------- tamaño de los cuadros
LUGARES, ACTIVOS, SIMPLES = 4, 12, 8
REPUESTOS, ACTIVOS_MASIVA, UPS = 10, 5, 30
MESES, MESES_G = 18, 12

# La fila 60 (rótulo y recuadro ancho) sirve de molde para el sustento del registro fuera de plazo (fila 13).
PLAN = [
    R(1, 12), [60], R(14, 64), *[[65]] * LUGARES, R(66, 74), *[[75]] * (ACTIVOS + SIMPLES), R(77, 190), *[[191]] * REPUESTOS, R(195, 288),
    *[[289]] * ACTIVOS_MASIVA, R(290, 296), *[[297]] * UPS, R(304, 314), *[[315]] * ACTIVOS, R(321, 339), *[[340]] * ACTIVOS, R(343, 356),
    *[[357]] * ACTIVOS, R(360, 383), *[[384]] * SIMPLES, R(390, 428),
]
COLUMNAS = [(338, 350, 'J', MESES - 7), (355, 359, 'J', MESES - 6), (382, 389, 'K', MESES_G - 3)]


def F(origen, copia=0):
    """Fila de la base que corresponde a una fila del formato (la copia k-ésima, si se repite)."""
    return [i + 1 for i, r in enumerate(r for g in PLAN for r in g) if r == origen][copia]


_c = lambda a, n: [letras(numero(a) + k) for k in range(n)]
FUERA = F(60)                       # sustento del registro dentro de los 30 días posteriores
UBI, C2, UPN = F(65), F(75), F(60, 1)
REP, MAS, UP = F(191), F(289), F(297)
F1, ET, F2, F2O, F3 = F(315), F(321), F(340), F(345), F(357)
G2, ETG = F(384), F(390)
MES, MES3, MESG = _c('E', MESES), _c('F', MESES), _c('J', MESES_G)
TOT2, TOT3 = letras(numero('E') + MESES), letras(numero('F') + MESES)
TOTAL, CONTROL, SUB2, SUB2O, TOTAL2, TOTALG = F(324), F(326), F(343), F(348), F(350), F(393)
MOD, FTE, MODG, FTEG = F(364), F(371), F(399), F(407)
FF1, FF2, FF3, FG2 = R(F1, F1 + ACTIVOS - 1), R(F2, F2 + ACTIVOS - 1), R(F3, F3 + ACTIVOS - 1), R(G2, G2 + SIMPLES - 1)

# ---------------------------------------------------------------- celdas que se llenan
TEXTOS = {99: 3, 104: 1, 107: 1, 119: 1, 137: 3, 168: 5, 175: 3, 183: 5, 197: 5, 220: 5, 228: 5, 240: 5, 252: 3, 272: 5}  # fila: alto en filas
INGRESOS = [
    'C7', 'E9', 'E11', f'F{FUERA}', *(f'E{F(r)}' for r in (17, 19, 21, 23, 25, 27)), *(f'H{F(r)}' for r in (32, 33, 34, 35, 38, 39, 40, 41, 44, 45, 46, 47, 50)),
    f'F{F(56)}', f'F{UPN}', *cols('C D E F G', UBI, UBI + LUGARES - 1), f'H{F(84)}', f'D{F(87)}', f'H{F(90)}', *(f'C{F(r)}' for r in TEXTOS), *cols('K', F(111), F(114)),
    *(f'H{F(r)}' for r in (123, 125, 127, 145, 146, 147, 150, 151, 155, 157, 159, 236, 259, 261, 263, 265, 267)), *cols('C E', REP, REP + REPUESTOS - 1), *(f'G{F(r)}' for r in (205, 207, 209, 211, 213)),
    *cols('C E', MAS, MAS + ACTIVOS_MASIVA - 1), *cols('C D F I', UP, UP + UPS - 1), *cols('C D E F G H I J K', F1, F1 + ACTIVOS - 1), f'I{ET}:I{ET + 2}', f'I{CONTROL}',
    f'E{F(332)}', f'E{F(336)}', *cols(MES, F2, F2 + ACTIVOS - 1), *cols(MES, F2O, F2O + 2), *cols(MES3, F3, F3 + ACTIVOS - 1), f'F{MOD}:F{MOD + 2}', f'F{FTE}:F{FTE + 4}',
    *cols('C D E F G H I', G2, G2 + SIMPLES - 1), *cols(MESG, G2, G2 + SIMPLES - 1), f'I{ETG}:I{ETG + 2}', f'F{MODG}:F{MODG + 2}', f'F{FTEG}:F{FTEG + 4}',
]
# Adjuntos (el Banco de Inversiones los pide como archivo) y la línea del convenio: los escribe la persona, no la IA.
EDITABLES = [f'D{F(69)}', f'F{F(121)}', f'F{F(249)}', *(f'E{F(r)}' for r in (281, 283, 285)), f'B{F(425)}']

VALORES = {
    f'C{FUERA}': 'Sustento del registro dentro de los 30 días posteriores al plazo de la declaratoria de emergencia (solo en ese caso)', f'I{F(236)}': '(soles)',
    f'H{TOTAL}': 'COSTO TOTAL DE INVERSION (A)', f'H{CONTROL}': 'CONTROL CONCURRENTE* (hasta 2% de A)', f'G{TOTALG}': 'COSTO TOTAL DE INVERSION',
    **{f'{c}{F(339)}': k + 1 for k, c in enumerate(MES)}, **{f'{c}{F(356)}': k + 1 for k, c in enumerate(MES3)}, **{f'{c}{F(383)}': f'mes {k + 1}' for k, c in enumerate(MESG)},
}

# ---------------------------------------------------------------- fórmulas
_copia, _suma = C7._copia, C7._suma
_rg = lambda c: f'${c}${F1}:${c}${G2 + SIMPLES - 1}'
FORMULAS = {
    f'H{F(a)}': f'IF(OR(N(H{F(b)})=0,N(H{F(c)})=0),"",H{F(c)}/H{F(b)}-1)' for a, b, c in ((129, 125, 127), (161, 157, 159))
}
FORMULAS.update({
    f'I{TOTAL}': f'SUM(I{F1}:I{ET + 2})', f'I{TOTALG}': f'SUM(I{G2}:I{ETG + 2})', f'{TOT2}{SUB2}': f'SUM({TOT2}{F2}:{TOT2}{F2 + ACTIVOS - 1})',
    f'{TOT2}{SUB2O}': f'SUM({TOT2}{F2O}:{TOT2}{F2O + 2})', f'{TOT2}{TOTAL2}': f'{TOT2}{SUB2}+{TOT2}{SUB2O}', **{f'{TOT2}{F2O + k}': _suma(MES, F2O + k) for k in range(3)},
})
for k in range(ACTIVOS + SIMPLES):
    m = f'MATCH({k + 1},{_rg("XFC")},0)'
    FORMULAS[f'C{C2 + k}'] = f'IFERROR(IF({m}<={ACTIVOS},"Sí","No"),"")'
    for c, de in zip('DEFG', 'CDEF'):
        FORMULAS[f'{c}{C2 + k}'] = f'IFERROR(T(INDEX({_rg(de)},{m})),"")'
for r1, r2, r3 in zip(FF1, FF2, FF3):
    FORMULAS.update({f'C{r2}': _copia(f'D{r1}'), f'D{r2}': _copia(f'E{r1}'), f'{TOT2}{r2}': _suma(MES, r2), f'C{r3}': _copia(f'D{r1}'), f'D{r3}': _copia(f'E{r1}'),
                     f'E{r3}': _copia(f'G{r1}'), f'{TOT3}{r3}': _suma(MES3, r3)})

TIPOS = ['Optimización', 'Ampliación marginal del servicio', 'Ampliación marginal de la edificación u obra civil', 'Reposición', 'Rehabilitación']  # R.D. 005-2020, art. 1
FACTORES, X, _l = C7.FACTORES, C7.X, C7._l
LISTAS = {
    f'K{F(111)}:K{F(114)}': X, **{f'F{a}:F{a + n}': X for a, n in ((MOD, 2), (FTE, 4), (MODG, 2), (FTEG, 4))},
    **{f'H{F(r)}:H{F(r)}': _l(['Gobierno Nacional', 'Gobierno Regional', 'Gobierno Local']) for r in (32, 38, 44)},
    **{f'C{a}:C{a + n - 1}': _l(TIPOS) for a, n in ((F1, ACTIVOS), (G2, SIMPLES))}, **{f'F{a}:F{a + n - 1}': _l(FACTORES) for a, n in ((F1, ACTIVOS), (G2, SIMPLES))},
    f'G{F(207)}:G{F(207)}': _l(['Regular', 'Malo', 'Muy malo', 'Irrecuperable']), f'H{F(261)}:H{F(261)}': _l(['Regular', 'Malo', 'Muy malo']),
}

# ---------------------------------------------------------------- celdas auxiliares de revisión
_n = C7._n
_AT = f'{F1 + ACTIVOS - 1}'
_tipo = lambda t: f'COUNTIF(C{F1}:C{_AT},"{t}")'
_reh = lambda op: f'SUMPRODUCT((C{F1}:C{_AT}="Rehabilitación")*(F{F1}:F{_AT}{op}"Infraestructura"))'
_sin_masiva, _ultimo = C7._sin_masiva, C7._ultimo
DIAS = f'XFD{F(332)}'               # días entre el primer inicio y el último término de la ejecución física
AUXILIARES = {
    # 1 y 2: activos del registro completo y del simplificado; 3 a 5, 8, 9, 11 y 12: qué partes de E corresponden; 10: inversión masiva
    'XFD1': f'COUNT(XFC{F1}:XFC{_AT})', 'XFD2': f'COUNT(XFC{G2}:XFC{G2 + SIMPLES - 1})', 'XFD3': _sin_masiva(_tipo(TIPOS[0])), 'XFD4': f'IF({_tipo(TIPOS[1])}>0,1,0)', 'XFD5': _sin_masiva(_tipo(TIPOS[2])),
    'XFD8': _sin_masiva(_tipo(TIPOS[3])), 'XFD9': _sin_masiva(_reh('=')), 'XFD11': _sin_masiva(_reh('<>')), 'XFD12': _sin_masiva(_tipo(TIPOS[4])),
    'XFD10': f'IF(COUNTA(C{MAS}:C{MAS + ACTIVOS_MASIVA - 1},F{UP}:F{UP + UPS - 1})>0,1,0)', 'XFD14': 'IF(XFD1>0,1,0)', 'XFD15': 'IF(XFD2>0,1,0)',
    **{f'XFC{r}': f'IF({_n(r)}="","",{1 if r == F1 else f"COUNT(XFC{F1}:XFC{r - 1})+1"})' for r in FF1},
    **{f'XFC{r}': f'IF({_n(r)}="","",COUNT(XFC{F1}:XFC{r - 1})+1)' for r in FG2},
    **{f'XFD{r}': f'IF(AND(N(J{r})>0,N(K{r})>0,N(K{r})<N(J{r})),1,0)' for r in FF1},
    DIAS: f'IF(OR(COUNT(J{F1}:J{_AT})=0,COUNT(K{F1}:K{_AT})=0),"",MAX(K{F1}:K{_AT})-MIN(J{F1}:J{_AT})+1)',
    **{f'XFD{b}': f'IF(COUNT({MES[0]}{b}:{MES[-1]}{b})>0,ROUND({TOT2}{b}-N(I{a}),2),"")' for a, b in zip(FF1, FF2)},
    **{f'XFD{F2O + k}': f'IF(COUNT({MES[0]}{F2O + k}:{MES[-1]}{F2O + k})>0,ROUND({TOT2}{F2O + k}-N(I{ET + k}),2),"")' for k in range(3)},
    **{f'XFD{b}': f'IF(COUNT({MES3[0]}{b}:{MES3[-1]}{b})>0,ROUND({TOT3}{b}-N(H{a}),2),"")' for a, b in zip(FF1, FF3)},
    f'XFD{TOTAL}': f'IF(AND({TOT2}{TOTAL2}>0,I{TOTAL}>0),ROUND({TOT2}{TOTAL2}-I{TOTAL},2),"")', f'XFD{ET}': f'IF(AND(XFD1>0,XFD10=0,I{TOTAL}>0),SUM(I{F1}:I{_AT}),"")',
    f'XFD{F(336)}': f'IF(N(E{F(336)})=0,"",{_ultimo(MES, F2, F2O + 2)}-E{F(336)})', f'XFD{CONTROL}': f'IF(N(I{CONTROL})=0,"",IF(I{TOTAL}<=10000000,2,IF(I{CONTROL}>I{TOTAL}*0.02+0.5,1,0)))',
    **{f'XFD{r}': f'IF(COUNT({MESG[0]}{r}:{MESG[-1]}{r})>0,ROUND(SUM({MESG[0]}{r}:{MESG[-1]}{r})-N(I{r}),2),"")' for r in FG2},
}

# ---------------------------------------------------------------- presentación
FORMATOS = {
    4: [*(f'H{F(r)}' for r in (125, 127, 145, 146, 150, 151, 157, 159, 236, 263, 267)), *(f'G{F(r)}' for r in (209, 213)), f'H{F1}:I{_AT}', f'I{ET}:I{TOTAL}', f'I{CONTROL}', *cols([*MES, TOT2], F2, TOTAL2),
        *cols([*MES3, TOT3], F3, F3 + ACTIVOS - 1), f'H{G2}:I{G2 + SIMPLES - 1}', *cols(MESG, G2, G2 + SIMPLES - 1), f'I{ETG}:I{TOTALG}'],
    10: [f'H{F(129)}', f'H{F(161)}'], C7.FECHA: cols('J K', F1, F1 + ACTIVOS - 1), 0: [*(f'G{F(r)}' for r in (205, 211)), *(f'H{F(r)}' for r in (259, 265)), f'E{F(336)}'],
}
_alto = {99: 240, 104: 220, 107: 200, 119: 260, 137: 220, 168: 270, 175: 270, 183: 300, 197: 180, 220: 300, 228: 300, 240: 225, 252: 200, 272: 250}
ALTOS = {
    7: 54, 11: 54, FUERA: 110, **{F(r): 45 for r in (17, 19, 21, 23, 25, 27)}, **{F(r): 30 for r in (33, 34, 39, 40, 45, 46, 50)}, UPN: 45, **{UBI + k: 36 for k in range(LUGARES)}, F(84): 36, F(87): 36, F(90): 36,
    **{C2 + k: 54 for k in range(ACTIVOS + SIMPLES)}, F(123): 36, F(155): 36, F(147): 30, **{REP + k: 60 for k in range(REPUESTOS)}, **{MAS + k: 60 for k in range(ACTIVOS_MASIVA)}, **{UP + k: 40 for k in range(UPS)},
    **{F(r) + k: round(_alto[r] / n) for r, n in TEXTOS.items() for k in range(n)}, **{r: 60 for r in (*FF1, *FG2)}, **{r: 40 for r in (*FF2, *FF3)}, ET: 54, F2O: 36, TOTAL: 36, CONTROL: 36, 9: 30, F(56): 30, F(338): 24, F(425): 36,
}
COMBINAR = ['C7:J7', *(f'{a}{r}:{b}{r}' for r in (FUERA, UPN) for a, b in (('F', 'J'),)), f'C{FUERA}:E{FUERA}', *(f'H{F(r)}:I{F(r)}' for r in (84, 90)), *(f'C{F2O + k}:D{F2O + k}' for k in range(3)), f'C{F(137)}:L{F(139)}',
            *(f'E{r}:L{r}' for r in (*R(REP, REP + REPUESTOS - 1), *R(MAS, MAS + ACTIVOS_MASIVA - 1)))]
# Lo que quita la preparación (con las filas del formato oficial en SEPARAR): celdas combinadas vacías o que pisan un recuadro.
ESPERADAS = {13, 76, *R(192, 194), *R(298, 303), *R(316, 320), 341, 342, 358, 359, *R(385, 389)}
SEPARAR = ['C138:L138', 'M2:M3', 'M281:M285', 'G17:G27', 'H13:I13', 'C13:D13']
VACIAR, SIN_AJUSTE = {f'C{F(138)}'}, set()
ULTIMA = F(428)


def preparar(fuente, salida):
    """El trabajo es el del 07-C, con las constantes de este formato."""
    for n in ('HOJA', 'PLAN', 'COLUMNAS', 'C2', 'ACTIVOS', 'SIMPLES', 'INGRESOS', 'EDITABLES', 'VALORES', 'FORMULAS', 'LISTAS', 'AUXILIARES', 'FORMATOS', 'ALTOS', 'COMBINAR', 'ESPERADAS',
              'SEPARAR', 'VACIAR', 'SIN_AJUSTE', 'ULTIMA', 'TOT3'):
        assert hasattr(C7, n), n
        setattr(C7, n, globals()[n])
    C7.preparar(fuente, salida)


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
