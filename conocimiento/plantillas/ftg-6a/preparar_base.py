"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 06-A oficial
(fuentes/mef/Formato06A_directiva001_2019EF6301.xlsm: «Ficha Técnica General Simplificada», Directiva N° 001-2019-EF/63.01).

El formato oficial trae cada cuadro con dos o tres filas y la indicación de ampliarlo («…», «n», «se podrán añadir más
localizaciones»). En la plataforma no se insertan filas, así que la base los trae ya ampliados. Hace, en este orden:

  a) limpiar_libro.py: quita el vínculo a un libro de otra computadora («Ficha ZF.xlsx») y los nombres rotos.
  b) Quita las macros, el MENÚ (botones de navegación que son macros) y tres hojas ocultas con restos de otro proyecto
     («DETALLE DEL COSTO TOTAL», «Hoja1» y «Hoja2», con #REF!).
  c) Amplía los cuadros (PLAN: filas; COLUMNAS: años y periodos). Las filas nuevas copian el estilo de las del formato.
  d) Vacía los textos de muestra que estaban donde se escribe («C.D 1:», «Servicio 1», «a1», «Acción "n"»). Los que
     numeran («C.D 1:», «Componente 1:») pasan a ser el formato de la celda: se ven al escribir, y no estorban al llenar.
  e) Casillas de verificación de 11.02 y 11.03 → celdas con lista «X» (una casilla no se puede llenar ni leer desde fuera).
  f) Fórmulas que el formato deja a mano y son sumas o copias de otro cuadro: totales, costos incrementales, 4.02 (que
     «proviene de la tabla 1.04»), las acciones de 8.04 y 8.05 (son las de 8.01) y las marcas del plan de 11.01.
     El costo total de cada acción (8.01) se escribe: el costo unitario puede ser por unidad física o por dimensión física.
  g) Celdas auxiliares (columna XFD) para las reglas de revisión de plantilla.json.
  h) Protección de hojas: solo se escribe en las celdas de ingreso. AREA DE ESTUDIO deja pegar el croquis.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import re
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_ciai', os.path.join(AQUI, '..', 'fte-ciai', 'preparar_base.py'))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
celdas, escapar, partir, letras, numero = H.celdas, H.escapar, H.partir, H.col_letras, H.col_num

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato06A_directiva001_2019EF6301.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')

P, AREA, UP, PROB, HORI, BREC, TECN = ('DATOS GENERALES', 'AREA DE ESTUDIO', 'UNIDAD PRODUCTORA', 'PROBLEMA-OBJETIVO', 'HORIZONTE DE EVALUACIÓN',
                                       'BRECHA DE SERVICIO', 'ANALISIS TÉCNICO')
COST, EVAL, SOST, GEST, AMBI, CONC, FIRM = 'COSTO TOTAL', 'EVALUACION SOCIAL', 'SOSTENIBILIDAD', 'GESTIÓN', 'IMPACTO AMBIENTAL', 'CONCLUSIONES', 'FIRMAS'
QUITAR = ['MENÚ', 'DETALLE DEL COSTO TOTAL', 'Hoja1', 'Hoja2']

# ---------------------------------------------------------------- tamaño de los cuadros
ACCIONES = [10, 6, 4, 4, 4]  # acciones por componente: el primero suele ser la infraestructura
MEDIDAS = 4                  # medidas de reducción del riesgo y de mitigación ambiental
CAUSAS, EFECTOS, SERVICIOS, LOCALIDADES, UPS, RIESGOS, INDICADORES = 5, 3, 6, 10, 6, 8, 3
PASOS_EJECUCION, IMPACTOS_E, IMPACTOS_F = 10, 5, 4
ANIOS, PERIODOS = 10, 12


def bloque(cab, ini, medio, fin, n):
    """Filas de origen de un componente con n acciones: su título, la primera, las del medio y la última."""
    return [cab, ini, *[medio] * (n - 2), fin]


_801 = [*(bloque(10, 11, 12, 13, n) for n in ACCIONES[:1]), *(bloque(14, 15, 16, 17, n) for n in ACCIONES[1:]), bloque(18, 19, 20, 21, MEDIDAS)]
_804 = [*(bloque(85, 86, 87, 88, n) for n in ACCIONES[:1]), *(bloque(89, 90, 91, 92, n) for n in ACCIONES[1:]), bloque(93, 94, 95, 96, MEDIDAS)]
TODAS = sum(ACCIONES) + MEDIDAS
R = lambda a, b: list(range(a, b + 1))
# Hoja → grupos de filas de origen, en el orden de la base. Una celda combinada dentro de un grupo se repite en cada copia.
PLAN = {
    P: [R(1, 47), *[[47]] * (INDICADORES - 1), R(48, 60)],
    AREA: [R(1, 11), *[[11]] * (LOCALIDADES - 3), R(12, 19), *[[19]] * (LOCALIDADES - 3), R(20, 40)],
    UP: [R(1, 15), *[[15]] * (UPS - 3), R(16, 40)],
    PROB: [R(1, 10), R(11, 13), *[R(14, 16)] * (CAUSAS - 2), R(17, 19), R(20, 22), R(23, 25), *[R(26, 28)] * (EFECTOS - 2), R(29, 31), R(32, 45),
           *([46, *[47] * (n - 2), 48] for n in ACCIONES[:1]), *([49, *[50] * (n - 2), 51] for n in ACCIONES[1:-1]), [52, *[53] * (ACCIONES[-1] - 2), 54],
           R(55, 58), R(59, 61), *[R(62, 64)] * (EFECTOS - 2), R(65, 67), R(68, 90)],
    BREC: [R(1, 16), *[[17]] * (SERVICIOS - 3), R(18, 28), *[[29]] * (SERVICIOS - 3), R(30, 40), *[[41]] * (SERVICIOS - 3), R(42, 50)],
    COST: [R(1, 9), *_801, R(23, 84), *_804, R(98, 125), [126], *[[127]] * (TODAS - 2), R(132, 140)],
    SOST: [R(1, 18), *[[19]] * (RIESGOS - 2), R(21, 30)],
    GEST: [R(1, 30), *[[31]] * (PASOS_EJECUCION - 2), R(32, 70)],
    AMBI: [R(1, 8), *[[9]] * (IMPACTOS_E - 1), R(10, 11), *[[12]] * (IMPACTOS_F - 1), R(13, 20)],
}
# Hoja → (primera fila, última, columna que se repite, cuántas se agregan), con las filas del formato oficial.
COLUMNAS = {
    BREC: [(5, 43, 'I', 2)],
    COST: [(45, 56, 'I', 1), (63, 71, 'G', 1), (81, 98, 'J', 4), (100, 108, 'E', 4), (121, 134, 'K', 5)],
    GEST: [(6, 35, 'K', 7)],
}


def filas_de(hoja, origen, copia=0):
    """Fila de la base que corresponde a una fila del formato (la copia k-ésima, si se repite)."""
    if hoja not in PLAN:
        return origen
    salidas = [i + 1 for i, r in enumerate(r for g in PLAN[hoja] for r in g) if r == origen]
    return salidas[copia]


F = filas_de
# Primera fila de datos de cada cuadro, en la base.
A201, A202, A303 = F(AREA, 10), F(AREA, 18), F(UP, 14)
A601, A602, A603, A604 = F(BREC, 9), F(BREC, 15), F(BREC, 27), F(BREC, 39)
SUB, OTROS, SUBO, TOTAL = F(COST, 24), F(COST, 33), F(COST, 39), F(COST, 41)
A802, A803, FECHA_OP, HOR_F = F(COST, 48), F(COST, 66), F(COST, 59), F(COST, 60)
INI_E, TIPO_P, NUM_P = F(COST, 77), F(COST, 78), F(COST, 79)
A804, SUB4, OTROS4, SUBO4, TOTAL4 = F(COST, 85), F(COST, 98), F(COST, 102), F(COST, 107), F(COST, 108)
AP_SI, AP_NO, A805 = F(COST, 115), F(COST, 117), F(COST, 126)
A1002, A111, A1102, A1103, A1104 = F(SOST, 18), F(GEST, 30), F(GEST, 41), F(GEST, 51), F(GEST, 61)
AMB_E, AMB_F = F(AMBI, 9), F(AMBI, 12)
CAUSA = [F(PROB, 11), *(F(PROB, 14, k) for k in range(CAUSAS - 2)), F(PROB, 17)]
EFECTO = [F(PROB, 23), F(PROB, 26), F(PROB, 29)]
FIN = [F(PROB, 59), F(PROB, 62), F(PROB, 65)]
OBJ, ALTERNATIVA = F(PROB, 39), [F(PROB, r) for r in (74, 77, 80)]


def _grupos(ini, con_titulo=True):
    """[(fila del título, [filas de sus acciones])] de los cinco componentes y de las medidas."""
    out, f = [], ini
    for n in [*ACCIONES, MEDIDAS]:
        out.append((f if con_titulo else None, list(range(f + con_titulo, f + con_titulo + n))))
        f += con_titulo + n
    return out


C801, C804, C805 = _grupos(F(COST, 10)), _grupos(A804), _grupos(A805, False)
MEDIO, _f = [], F(PROB, 46)
for _n in ACCIONES:
    MEDIO.append(list(range(_f, _f + _n)))
    _f += _n
ANIO_B = [letras(numero('F') + k) for k in range(ANIOS)]   # 6.02 a 6.04 y 8.03
ANIO_R = [letras(numero('H') + k) for k in range(ANIOS)]   # 8.02
PER_4 = [letras(numero('I') + k) for k in range(PERIODOS)]  # 8.04, acciones
PER_O = [letras(numero('D') + k) for k in range(PERIODOS)]  # 8.04, otros costos
PER_5 = [letras(numero('J') + k) for k in range(PERIODOS)]  # 8.05 y 11.01
TOT_4, TOT_O, TOT_5 = 'U', 'P', 'V'
PASOS = {'ET': (F(GEST, 9), F(GEST, 10), F(GEST, 11), F(GEST, 14), F(GEST, 15)), 'SUP': (F(GEST, 16), F(GEST, 17), F(GEST, 18), F(GEST, 21), F(GEST, 22)),
         'EJE': (F(GEST, 23), F(GEST, 24), F(GEST, 25), F(GEST, 28), F(GEST, 29))}
CIERRE = [F(GEST, r) for r in (33, 34, 35)]
PASO_ACCION = list(range(A111, A111 + PASOS_EJECUCION))
HOJAS_PASO = [r for ini, sel, a, b, x in PASOS.values() for r in (*range(a, b + 1), *([x] if ini != PASOS['EJE'][0] else []))] + PASO_ACCION + CIERRE


def cols(columnas, a, b):
    return [f'{c}{a}:{c}{b}' for c in (columnas.split() if isinstance(columnas, str) else columnas)]


ACC801 = [r for _, fs in C801 for r in fs]
ACC804 = [r for _, fs in C804 for r in fs]
ACC805 = [r for _, fs in C805 for r in fs]

# ---------------------------------------------------------------- celdas que se llenan
INGRESOS = {
    P: ['R9', 'R11', 'R13', 'R15', *(f'G{r}' for r in range(21, 30, 2)), 'B36', 'J36', 'Q36', 'M43', *cols('B M Q U Y', 47, 46 + INDICADORES), f'M{F(P, 50)}'],
    AREA: [*cols('C G K O S', A201, A201 + LOCALIDADES - 1), *cols('C G K O S', A202, A202 + LOCALIDADES - 1), f'T{F(AREA, 27)}', f'G{F(AREA, 28)}'],
    UP: ['F5', 'J7', *cols('C F I L O', A303, A303 + UPS - 1), f'B{F(UP, 21)}'],
    PROB: ['B7', 'F7', 'J7', 'M7', 'N7', *(f'{c}{r}' for r in CAUSA for c in 'BF'), *(f'J{r + k}' for r in CAUSA for k in range(3)),
           *(f'{c}{r}' for r in EFECTO for c in 'BF'), *(f'J{r + k}' for r in EFECTO for k in range(3)), f'B{OBJ}',
           *(f'C{fs[0]}' for fs in MEDIO), *(f'G{r}' for fs in MEDIO for r in fs), *(f'B{r}' for r in FIN), *(f'F{r + k}' for r in FIN for k in range(3)),
           *(f'B{r}' for r in ALTERNATIVA)],
    HORI: ['H7', 'J7', 'L7', 'H10', 'J10', 'L10'],
    BREC: [f'B{A601}', *(x for a in (A602, A603, A604) for x in cols(['B', 'C', 'E', *ANIO_B], a, a + SERVICIOS - 1)), f'B{F(BREC, 21)}', f'B{F(BREC, 33)}'],
    TECN: ['B10', 'B16', 'B22'],
    COST: [*(f'B{t}' for t, _ in C801[:-1]), *(f'{c}{r}' for r in ACC801 for c in 'BEGIJKLMN'), f'E{OTROS}:E{OTROS + 4}',
           *(f'B{A802 + 3 * k}' for k in range(3)), *cols(['D', 'F', *ANIO_R], A802, A802 + 8), f'G{FECHA_OP}', f'G{HOR_F}', *cols(ANIO_B, A803, A803 + 3),
           f'F{INI_E}', f'F{TIPO_P}', f'F{NUM_P}', *(f'{c}{r}' for r in ACC804 for c in PER_4), *cols(PER_O, OTROS4, OTROS4 + 4),
           f'C{AP_SI}', f'C{AP_NO}', f'H{AP_SI}', *cols(PER_5, A805, A805 + TODAS - 1)],
    EVAL: ['F9:H15'],
    SOST: ['G7:G10', 'K7:K10', *cols('B E H J L', A1002, A1002 + RIESGOS - 1)],
    GEST: ['F4', 'G4', *(f'B{r}' for r in PASO_ACCION), *(f'{c}{r}' for r in HOJAS_PASO for c in 'FGH'),
           f'G{A1102}:G{A1102 + 4}', f'G{A1103}:G{A1103 + 4}', f'B{A1104}'],
    AMBI: [*cols('B F I', AMB_E, AMB_E + IMPACTOS_E - 1), *cols('B F I', AMB_F, AMB_F + IMPACTOS_F - 1)],
    CONC: ['B6'],
}
EDITABLES = {AREA: [f'B{F(AREA, 26)}'], FIRM: ['E10', 'J10', 'E17', 'J17']}  # el croquis y las firmas

# ---------------------------------------------------------------- textos y números fijos
VALORES = {
    AREA: {f'B{a + k}': k + 1 for a in (A201, A202) for k in range(LOCALIDADES)},
    UP: {f'B{A303 + k}': k + 1 for k in range(UPS)},
    PROB: {**{f'B{fs[0]}': k + 1 for k, fs in enumerate(MEDIO)},
           **{f'A{r}': f'C.D {k + 1}' for k, r in enumerate(CAUSA)}, **{f'A{r}': f'E.D {k + 1}' for k, r in enumerate(EFECTO)}, **{f'A{r}': f'F.D {k + 1}' for k, r in enumerate(FIN)}},
    HORI: {'J6': 'Alternativa 2', 'L6': 'Alternativa 3'},
    BREC: {f'{c}{F(BREC, r)}': f'Año {k + 1}' for r in (13, 25, 37) for k, c in enumerate(ANIO_B)},
    COST: {**{f'{c}{F(COST, 46)}': k + 1 for k, c in enumerate(ANIO_R)}, **{f'{c}{F(COST, 64)}': k + 1 for k, c in enumerate(ANIO_B)},
           **{f'{c}{F(COST, 82)}': k + 1 for k, c in enumerate(PER_4)}, **{f'{c}{F(COST, 100)}': k + 1 for k, c in enumerate(PER_O)},
           **{f'{c}{F(COST, 123)}': f'Periodo {k + 1}' for k, c in enumerate(PER_5)}, **{f'{c}{F(COST, 124)}': 'Meta física' for c in PER_5},
           f'B{C801[-1][0]}': 'Medidas de reducción del riesgo y de mitigación ambiental', f'B{C804[-1][0]}': 'Medidas de la gestión del riesgo y de las medidas de mitigación',
           **{f'A{t}': f'Comp. {k + 1}' for cs in (C801, C804) for k, (t, _) in enumerate(cs[:-1])},
           **{f'A{r}': (f'{k + 1}.{j + 1}' if k < len(ACCIONES) else f'M.{j + 1}') for cs in (C801, C804, C805) for k, (_, fs) in enumerate(cs) for j, r in enumerate(fs)}},
    EVAL: {'G7': 'Alternativa 2', 'H7': 'Alternativa 3'},
    GEST: {f'{c}{F(GEST, 7)}': k + 1 for k, c in enumerate(PER_5)},
}
# Numeración que se ve delante de lo que se escribe (formato de celda «"C.D 1: "@»).
PREFIJOS = {
    PROB: {**{f'B{r}': f'C.D {k + 1}: ' for k, r in enumerate(CAUSA)}, **{f'J{r + j}': f'C.I. {k + 1}.{j + 1}: ' for k, r in enumerate(CAUSA) for j in range(3)},
           **{f'B{r}': f'E.D {k + 1}: ' for k, r in enumerate(EFECTO)}, **{f'J{r + j}': f'E.I. {k + 1}.{j + 1}: ' for k, r in enumerate(EFECTO) for j in range(3)},
           **{f'B{r}': f'F.D {k + 1}: ' for k, r in enumerate(FIN)}, **{f'F{r + j}': f'F.I. {k + 1}.{j + 1}: ' for k, r in enumerate(FIN) for j in range(3)},
           **{f'B{r}': f'Alternativa {k + 1}: ' for k, r in enumerate(ALTERNATIVA)}},
    COST: {f'B{t}': f'Componente {k + 1}: ' for k, (t, _) in enumerate(C801[:-1])},
    AMBI: {f'B{a + k}': f'Impacto {k + 1}: ' for a, n in ((AMB_E, IMPACTOS_E), (AMB_F, IMPACTOS_F)) for k in range(n)},
}

# ---------------------------------------------------------------- fórmulas
_c = lambda celda, hoja=None: (f"'{hoja}'!" if hoja else '') + celda


def _suma(columnas, r):
    rg = f'{columnas[0]}{r}:{columnas[-1]}{r}'
    return f'IF(COUNT({rg})=0,"",SUM({rg}))'


def _copia(ref):
    return f'IF({ref}="","",{ref})'


FORMULAS = {
    PROB: {f'F{OBJ}': _copia(f"'{P}'!B47"), f'J{OBJ}': _copia('J7'), f'M{OBJ}': _copia(f"'{P}'!M47"), f'N{OBJ}': _copia(f"'{P}'!Y47")},
    HORI: {f'{c}12': f'H7+H10'.replace('H', c) for c in 'HJL'},
    COST: {f'M{SUB}': f'SUM(N{C801[0][0]}:N{C801[-1][1][-1]})', f'E{SUBO}': f'SUM(E{OTROS}:E{OTROS + 4})', f'E{TOTAL}': f'E{SUBO}+M{SUB}',
           **{f'{c}{A803 + 4 + k}': f'IF(COUNT({c}{A803 + k},{c}{A803 + 2 + k})=0,"",N({c}{A803 + 2 + k})-N({c}{A803 + k}))' for c in ANIO_B for k in (0, 1)},
           f'{TOT_4}{SUB4}': f'SUM({TOT_4}{A804}:{TOT_4}{C804[-1][1][-1]})', f'{TOT_O}{SUBO4}': f'SUM({TOT_O}{OTROS4}:{TOT_O}{OTROS4 + 4})', f'{TOT_O}{TOTAL4}': f'{TOT_4}{SUB4}+{TOT_O}{SUBO4}',
           **{f'{TOT_O}{OTROS4 + k}': _suma(PER_O, OTROS4 + k) for k in range(5)}, f'H{AP_NO}': f'E{TOTAL}-N(H{AP_SI})'},
    GEST: {},
}
for (t1, f1), (t4, f4), (_, f5) in zip(C801, C804, C805):
    if t1 != C801[-1][0]:
        FORMULAS[COST][f'B{t4}'] = f'IF(B{t1}="","","Componente {C801.index((t1, f1)) + 1}: "&B{t1})'
    for r1, r4, r5 in zip(f1, f4, f5):
        FORMULAS[COST].update({f'{c}{r4}': _copia(f'{c}{r1}') for c in 'BEG'})
        FORMULAS[COST].update({f'B{r5}': _copia(f'B{r1}'), f'D{r5}': _copia(f'E{r1}'), f'F{r5}': _copia(f'G{r1}'), f'H{r5}': f'IF(N(L{r1})>0,K{r1},IF(I{r1}="","",I{r1}))',
                               f'{TOT_4}{r4}': _suma(PER_4, r4), f'{TOT_5}{r5}': _suma(PER_5, r5)})

# 11.01: los títulos toman la primera y la última fecha de sus actividades; las marcas salen de las fechas. Cada periodo dura
# lo necesario para que el plan quepa en 12 columnas: 1, 2, 3, 4, 6 o 12 meses.
_TIT = {}
for ini, sel, a, b, x in PASOS.values():
    fin = PASO_ACCION[-1] if ini == PASOS['EJE'][0] else x
    _TIT[sel] = (a, b)
    if ini == PASOS['EJE'][0]:
        _TIT[x] = (PASO_ACCION[0], PASO_ACCION[-1])
    _TIT[ini] = (sel, fin)
for t, (a, b) in _TIT.items():
    FORMULAS[GEST][f'F{t}'] = f'IF(COUNT(F{a}:F{b})=0,"",MIN(F{a}:F{b}))'
    FORMULAS[GEST][f'G{t}'] = f'IF(COUNT(G{a}:G{b})=0,"",MAX(G{a}:G{b}))'
_G1, _GN = F(GEST, 9), CIERRE[-1]
FILAS_PLAN = [r for r in range(_G1, _GN + 1)]
AUX_INI, AUX_MES, AUX_PASO = 'XFD1', 'XFD2', 'XFD3'
_AUX_PLAN = {
    AUX_INI: f'IF(COUNT(F{_G1}:F{_GN})=0,0,MIN(F{_G1}:F{_GN}))',
    AUX_MES: f'IF(OR(XFD1=0,COUNT(G{_G1}:G{_GN})=0),0,(YEAR(MAX(G{_G1}:G{_GN}))-YEAR(XFD1))*12+MONTH(MAX(G{_G1}:G{_GN}))-MONTH(XFD1)+1)',
    AUX_PASO: 'IF(XFD2<=12,1,IF(XFD2<=24,2,IF(XFD2<=36,3,IF(XFD2<=48,4,IF(XFD2<=72,6,12)))))',
}
_mes = lambda ref: f'((YEAR({ref})-YEAR($XFD$1))*12+MONTH({ref})-MONTH($XFD$1))'
for r in FILAS_PLAN:
    for k, c in enumerate(PER_5):
        FORMULAS[GEST][f'{c}{r}'] = (f'IF(AND(N($F{r})>0,N($G{r})>=N($F{r})),IF(AND(INT({_mes(f"$F{r}")}/$XFD$3)<={k},INT({_mes(f"$G{r}")}/$XFD$3)>={k}),"X",""),"")')
FORMULAS[GEST][f'J{F(GEST, 6)}'] = ('IF(XFD1=0,"Periodo (se marca solo, con las fechas)","Periodo (cada uno de "&XFD3&IF(XFD3=1," mes"," meses")&", desde "&MONTH(XFD1)&"/"&YEAR(XFD1)&")")')

LISTAS = {
    P: {'R9:R9': '"Gobierno Nacional,Gobierno Regional,Gobierno Local"'},
    COST: {f'F{TIPO_P}:F{TIPO_P}': '"Meses,Bimestres,Trimestres,Cuatrimestres,Semestres,Años"', f'C{AP_SI}:C{AP_SI}': '"X"', f'C{AP_NO}:C{AP_NO}': '"X"'},
    SOST: {f'H{A1002}:H{A1002 + RIESGOS - 1}': '"Baja,Media,Alta"', f'J{A1002}:J{A1002 + RIESGOS - 1}': '"Bajo,Moderado,Mayor"'},
    GEST: {f'G{A1102}:G{A1102 + 4}': '"X"', f'G{A1103}:G{A1103 + 4}': '"X"'},
}

# ---------------------------------------------------------------- g) celdas auxiliares de revisión
AUXILIARES = {
    GEST: {**_AUX_PLAN, **{f'XFD{r}': f'IF(AND(N(F{r})>0,N(G{r})>0,N(G{r})<N(F{r})),1,0)' for r in HOJAS_PASO},
           f'XFD{A1102}': f'COUNTIF(G{A1102}:G{A1102 + 4},"X")', f'XFD{A1103}': f'COUNTIF(G{A1103}:G{A1103 + 4},"X")',
           'XFD4': 'IF(AND(XFD2>0,N(F4)*12+N(G4)>0),N(F4)*12+N(G4)-XFD2,"")'},
    COST: {
        # costo total de la acción que no es costo unitario × cantidad (ni × dimensión física): la diferencia menor
        **{f'XFD{r}': f'IF(AND(N(M{r})>0,N(N{r})>0,OR(N(J{r})>0,N(L{r})>0)),IF(MIN(ABS(M{r}*N(J{r})-N{r}),ABS(M{r}*N(L{r})-N{r}),ABS(M{r}*N(J{r})*N(L{r})-N{r}))<=MAX(1,N{r}*0.001),0,'
                      f'ROUND(MIN(ABS(M{r}*N(J{r})-N{r}),ABS(M{r}*N(L{r})-N{r})),2)),"")' for r in ACC801},
        # cronograma − costo de la acción; meta programada − meta de 8.01
        **{f'XFD{r4}': f'IF(COUNT({PER_4[0]}{r4}:{PER_4[-1]}{r4})>0,ROUND({TOT_4}{r4}-N(N{r1}),2),"")' for r1, r4 in zip(ACC801, ACC804)},
        **{f'XFD{OTROS4 + k}': f'IF(COUNT({PER_O[0]}{OTROS4 + k}:{PER_O[-1]}{OTROS4 + k})>0,ROUND({TOT_O}{OTROS4 + k}-N(E{OTROS + k}),2),"")' for k in range(5)},
        **{f'XFD{r5}': f'IF(COUNT({PER_5[0]}{r5}:{PER_5[-1]}{r5})>0,ROUND({TOT_5}{r5}-IF(N(L{r1})>0,L{r1},N(J{r1})),2),"")' for r1, r5 in zip(ACC801, ACC805)},
        f'XFD{SUB4}': f'IF(AND({TOT_4}{SUB4}>0,M{SUB}>0),ROUND({TOT_4}{SUB4}-M{SUB},2),"")',
        f'XFD{TOTAL4}': f'IF(AND({TOT_O}{TOTAL4}>0,E{TOTAL}>0),ROUND({TOT_O}{TOTAL4}-E{TOTAL},2),"")',
        # último periodo con montos, para compararlo con el número de periodos
        f'XFD{NUM_P}': 'MAX(' + ','.join([f'IF(SUM({c}{A804}:{c}{C804[-1][1][-1]})+SUM({o}{OTROS4}:{o}{OTROS4 + 4})>0,{k + 1},0)' for k, (c, o) in enumerate(zip(PER_4, PER_O))]) + ')',
        f'XFD{AP_SI}': f'IF(AND(C{AP_SI}="X",C{AP_NO}="X"),2,IF(OR(C{AP_SI}="X",C{AP_NO}="X"),1,0))',
        f'XFD{A803}': f'IF(COUNT({ANIO_B[0]}{A803 + 2}:{ANIO_B[-1]}{A803 + 3})>0,COUNT({ANIO_B[0]}{A803 + 2}:{ANIO_B[-1]}{A803 + 2}),"")',
        f'XFD{TOTAL}': f"IF(AND(SUM('{AMBI}'!I{AMB_E}:I{AMB_E + IMPACTOS_E - 1})>0,E{TOTAL}>0),ROUND(SUM('{AMBI}'!I{AMB_E}:I{AMB_E + IMPACTOS_E - 1})-SUM(N{C801[-1][1][0]}:N{C801[-1][1][-1]}),2),\"\")",
    },
    # brecha que no es la demanda menos la oferta del mismo servicio no se puede comprobar (la descripción cambia): solo signos
    BREC: {f'XFD{A604 + k}': f'IF(COUNT(F{A604 + k}:O{A604 + k})>0,COUNTIF(F{A604 + k}:O{A604 + k},"<0"),"")' for k in range(SERVICIOS)},
    P: {'XFD47': "IF(AND(ISNUMBER(Y47),ISNUMBER('PROBLEMA-OBJETIVO'!N7),TRIM(B47)=TRIM('PROBLEMA-OBJETIVO'!F7)),ROUND(Y47-'PROBLEMA-OBJETIVO'!N7,4),\"\")"},
}

# ---------------------------------------------------------------- presentación
FECHA = 299  # dd/mm/aaaa fijo: la fecha corta (14) sale como mes/día/año donde el sistema está en inglés
FMT = {'monto': 4, 'pct': 10, 'mes': 17, 'entero': 1, 'general': 0}
FORMATOS = {
    HORI: {0: ['H7', 'J7', 'L7', 'H10', 'J10', 'L10', 'H12', 'J12', 'L12']},
    BREC: {4: [x for a in (A602, A603, A604) for x in cols(ANIO_B, a, a + SERVICIOS - 1)]},
    COST: {4: [f'J{ACC801[0]}:J{ACC801[-1]}', f'L{ACC801[0]}:N{ACC801[-1]}', f'M{SUB}', f'E{OTROS}:E{OTROS + 4}', f'E{SUBO}', f'E{TOTAL}', *cols(ANIO_R, A802, A802 + 8), *cols(ANIO_B, A803, A803 + 5),
               *(f'{c}{r}' for r in ACC804 for c in [*PER_4, TOT_4]), f'{TOT_4}{SUB4}', *cols([*PER_O, TOT_O], OTROS4, OTROS4 + 4), f'{TOT_O}{SUBO4}', f'{TOT_O}{TOTAL4}', f'H{AP_SI}', f'H{AP_NO}',
               *cols([*PER_5, TOT_5], A805, A805 + TODAS - 1)],
           49: [f'G{FECHA_OP}', f'F{INI_E}']},
    EVAL: {4: ['F9:H9', 'F11:H15'], 10: ['F10:H10']},
    GEST: {FECHA: cols('F G', _G1, _GN)},
    AMBI: {4: [*cols('I', AMB_E, AMB_E + IMPACTOS_E - 1), *cols('I', AMB_F, AMB_F + IMPACTOS_F - 1)]},
    P: {0: [*cols('Y', 47, 46 + INDICADORES), f'M{F(P, 50)}'], 1: cols('U', 47, 46 + INDICADORES)},
    AREA: {49: [*cols('S', A201, A201 + LOCALIDADES - 1), *cols('S', A202, A202 + LOCALIDADES - 1)]},
}
# Alto de las filas donde va un texto largo (el formato las trae de una línea).
ALTOS = {
    P: {36: 60, 43: 30, **{47 + k: 45 for k in range(INDICADORES)}},
    UP: {F(UP, 21): 120, F(UP, 22): 120, **{A303 + k: 30 for k in range(UPS)}},
    PROB: {7: 75, OBJ: 75, **{r + k: 36 for r in [*CAUSA, *EFECTO, *FIN] for k in range(3)}, **{r: 30 for fs in MEDIO for r in fs}, **{r + k: 36 for r in ALTERNATIVA for k in range(3)}},
    BREC: {A601: 110, F(BREC, 21): 130, F(BREC, 33): 130, **{a + k: 36 for a in (A602, A603, A604) for k in range(SERVICIOS)}},
    TECN: {10: 130, 16: 130, 22: 130},
    COST: {**{r: 36 for r in [*ACC801, *ACC804, *ACC805]}, **{A802 + k: 27 for k in range(9)}, **{t: 24 for cs in (C801, C804) for t, _ in cs}},
    SOST: {**{r: 70 for r in R(7, 10)}, **{A1002 + k: 60 for k in range(RIESGOS)}},
    GEST: {**{r: 27 for r in PASO_ACCION}, A1104: 110},
    AMBI: {**{AMB_E + k: 36 for k in range(IMPACTOS_E)}, **{AMB_F + k: 36 for k in range(IMPACTOS_F)}},
    CONC: {r: 75 for r in R(6, 9)},
}
# Celdas que el formato deja sin combinar: «AÑOS (Soles)» de 8.03, las acciones de 4.02 y la última medida de 8.01.
COMBINAR = {COST: [f'E{OTROS + 3}:F{OTROS + 3}', f'F{F(COST, 63)}:O{F(COST, 63)}', f'E{ACC801[-1]}:F{ACC801[-1]}', f'G{ACC801[-1]}:H{ACC801[-1]}'],
            PROB: [f"G{r}:J{r}" for fs in MEDIO for r in fs]}
ANCHOS = {COST: ('I', 'V', 13)}  # un costo de más de un millón salía «###»
CENTRADAS = {BREC: cols(ANIO_B, A602, A604 + SERVICIOS - 1), GEST: cols(PER_5, F(GEST, 9), CIERRE[-1])}
AREA_IMPRESION = {P: f'$A$1:$AC${F(P, 53)}', AREA: f'$A$1:$AB${F(AREA, 29)}', UP: f'$B$1:$U${F(UP, 23)}', PROB: f'$A$1:$Q${F(PROB, 82)}', HORI: '$A$1:$N$13',
                  BREC: f'$B$1:$P${F(BREC, 43)}', TECN: '$A$1:$N$22', COST: f'$B$1:$W${F(COST, 134)}', EVAL: '$B$1:$M$18', SOST: f'$B$1:$O${F(SOST, 23)}',
                  GEST: f'$B$1:$U${F(GEST, 61)}', AMBI: f'$B$1:$J${F(AMBI, 14)}', CONC: '$A$1:$N$10', FIRM: '$A$1:$N$19'}
TEXTOS = {}


# ================================================================ ampliar cuadros
class Cuadro:
    """Una hoja con sus celdas combinadas aparte, para insertar columnas en unas filas y repetir filas."""

    def __init__(self, xml):
        self.h = H.Hoja(xml)
        m = re.search(r'<mergeCells\b[^>]*>(.*?)</mergeCells>', self.h.despues, re.S)
        self.comb = [(*partir(a), *partir(b)) for a, b in (x.split(':') for x in re.findall(r'\bref="([^"]+)"', m.group(1)))] if m else []
        self.h.despues = re.sub(r'<mergeCells\b.*?</mergeCells>', '', self.h.despues, flags=re.S)
        # una celda tapada por su celda combinada no muestra nada: sin contenido (quedaban «Provincia», «Valor:», «a2»)
        for c1, r1, c2, r2 in self.comb:
            for r in range(r1, r2 + 1):
                for c in range(c1, c2 + 1):
                    x = self.h.filas.get(r, [0, {}])[1].get(c)
                    if x and (c, r) != (c1, r1):
                        x[0], x[1] = H.sin_tipo(x[0]), None

    @staticmethod
    def _en(attrs, col, fila):
        return re.sub(r'\br="[A-Z]+\d+"', f'r="{letras(col)}{fila}"', attrs)

    def columnas(self, f1, f2, col, n):
        """Inserta n columnas después de `col` solo en las filas f1..f2; las nuevas copian el estilo de `col`."""
        k = numero(col)
        for r in range(f1, f2 + 1):
            if r not in self.h.filas:
                continue
            cs = self.h.filas[r][1]
            nuevas = {}
            for c, (a, dentro) in cs.items():
                nuevas[c + n if c > k else c] = [self._en(a, c + n if c > k else c, r), dentro]
            if k in cs:
                for j in range(1, n + 1):
                    nuevas[k + j] = [H.sin_tipo(self._en(cs[k][0], k + j, r)), None]
            self.h.filas[r][1] = nuevas
        out = []
        for c1, r1, c2, r2 in self.comb:
            if r1 < f1 or r2 > f2 or c2 < k:
                out.append((c1, r1, c2, r2))
            elif c1 == c2 == k:
                out += [(k + j, r1, k + j, r2) for j in range(n + 1)]
            elif c1 > k:
                out.append((c1 + n, r1, c2 + n, r2))
            else:
                out.append((c1, r1, c2 + n, r2) if c2 > k else (c1, r1, c2, r2))
        self.comb = out

    def repetir(self, plan):
        filas, comb, sale = {}, [], 0
        imagen = {}  # fila de origen → filas de la base
        for g in plan:
            ini = sale + 1
            for r in g:
                sale += 1
                imagen.setdefault(r, []).append(sale)
                if r in self.h.filas:
                    attrs, cs = self.h.filas[r]
                    filas[sale] = [re.sub(r'\br="\d+"', f'r="{sale}"', attrs), {c: [self._en(a, c, sale), d] for c, (a, d) in cs.items()}]
            for c1, r1, c2, r2 in self.comb:
                if r1 in g and r2 in g:
                    a = [ini + i for i, r in enumerate(g) if r == r1]
                    b = [ini + i for i, r in enumerate(g) if r == r2]
                    comb += [(c1, x, c2, x) for x in a] if r1 == r2 else [(c1, a[0], c2, b[-1])]
        for c1, r1, c2, r2 in self.comb:
            if r1 in imagen and r2 in imagen and not any(r1 in g and r2 in g for g in plan):
                comb.append((c1, imagen[r1][0], c2, imagen[r2][-1]))
        perdidas = [r for r in self.h.filas if r not in imagen and any(d for _, d in self.h.filas[r][1].values())]
        self.h.filas, self.comb = filas, comb
        return perdidas

    def xml(self):
        vistos = set()
        for c1, r1, c2, r2 in self.comb:
            cs = {(c, r) for c in range(c1, c2 + 1) for r in range(r1, r2 + 1)}
            assert not vistos & cs, ('celdas combinadas que se pisan', letras(c1), r1, letras(c2), r2)
            vistos |= cs
        m = ''.join(f'<mergeCell ref="{letras(a)}{b}:{letras(c)}{d}"/>' for a, b, c, d in self.comb if (a, b) != (c, d))
        i = re.search(r'<(?:phoneticPr|conditionalFormatting|dataValidations|hyperlinks|printOptions|pageMargins|pageSetup)\b', self.h.despues).start()
        self.h.despues = self.h.despues[:i] + f'<mergeCells count="{m.count("<mergeCell ")}">{m}</mergeCells>' + self.h.despues[i:]
        return self.h.xml()


class Estilos(H.Estilos):
    def con_texto(self, i):
        """El mismo estilo con ajuste de línea y centrado en vertical."""
        xf = self.xf(i)
        m = re.search(r'<alignment\b([^>]*)/>', xf)
        a = re.sub(r'\s(?:wrapText|shrinkToFit|vertical)="[^"]*"', '', m.group(1)) if m else ''
        nueva = f'<alignment{a} vertical="center" wrapText="1"/>'
        if m:
            xf = xf.replace(m.group(0), nueva)
        elif xf.endswith('/>'):
            xf = xf[:-2] + f'>{nueva}</xf>'
        else:
            xf = re.sub(r'^(<xf\b[^>]*>)', rf'\1{nueva}', xf)
        xf = re.sub(r'\sapplyAlignment="[^"]*"', '', xf).replace('<xf', '<xf applyAlignment="1"', 1)
        return self._nuevo(('t', i), xf)


    def con_centro(self, i, centrada):
        """El mismo estilo, centrado en vertical (y en horizontal, si se pide)."""
        xf = self.xf(i)
        m = re.search(r'<alignment\b([^>]*)/>', xf)
        a = re.sub(r'\s(?:vertical%s)="[^"]*"' % ('|horizontal|indent' if centrada else ''), '', m.group(1)) if m else ''
        nueva = f'<alignment{a}{" horizontal=" + chr(34) + "center" + chr(34) if centrada else ""} vertical="center"/>'
        if m:
            xf = xf.replace(m.group(0), nueva)
        else:
            xf = xf[:-2] + f'>{nueva}</xf>' if xf.endswith('/>') else re.sub(r'^(<xf\b[^>]*>)', rf'\1{nueva}', xf)
        xf = re.sub(r'\sapplyAlignment="[^"]*"', '', xf).replace('<xf', '<xf applyAlignment="1"', 1)
        return self._nuevo(('c', i, centrada), xf)


def quitar_hojas(files, hojas):
    """b) Las hojas de QUITAR, con sus dibujos y controles, y las macros."""
    wb = files['xl/workbook.xml'].decode('utf-8')
    orden = list(hojas)
    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    for nombre in QUITAR:
        t = re.search(r'<sheet\b[^>]*name="' + re.escape(escapar(nombre)) + r'"[^>]*/>', wb).group(0)
        rid = re.search(r'r:id="([^"]+)"', t).group(1)
        wb = wb.replace(t, '')
        rels = re.sub(rf'<Relationship\b[^>]*\bId="{rid}"[^>]*/>', '', rels)
        ruta = hojas.pop(nombre)
        files.pop(ruta)
        files.pop(ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels', None)
    quedan = [n for n in orden if n not in QUITAR]
    assert quedan == list(AREA_IMPRESION), quedan
    nombres = ''.join(f'<definedName name="_xlnm.Print_Area" localSheetId="{k}">\'{escapar(n)}\'!{AREA_IMPRESION[n]}</definedName>' for k, n in enumerate(quedan))
    wb = re.sub(r'<definedNames>.*?</definedNames>', f'<definedNames>{nombres}</definedNames>', wb, flags=re.S)
    files['xl/workbook.xml'], files['xl/_rels/workbook.xml.rels'] = wb.encode('utf-8'), rels.encode('utf-8')


def quitar_partes(files, hojas):
    """Controles, impresoras, macros y todo lo que ya nadie usa: se recorre el libro desde sus relaciones."""
    for nombre, ruta in hojas.items():
        rel = ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels'
        if rel in files:
            patron = r'<Relationship\b[^>]*Type="[^"]*/(?:printerSettings|ctrlProp|vmlDrawing' + ('' if nombre == P else '|drawing|image') + r')"[^>]*/>'
            files[rel] = re.sub(patron, '', files[rel].decode('utf-8')).encode('utf-8')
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
    ct = files['[Content_Types].xml'].decode('utf-8')
    ct = re.sub(r'<Override\b[^>]*PartName="/([^"]+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in files else '', ct)
    ct = ct.replace('application/vnd.ms-excel.sheet.macroEnabled.main+xml', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml')
    files['[Content_Types].xml'] = ct.encode('utf-8')
    if 'docProps/app.xml' in files:  # nombraba las hojas quitadas
        files['docProps/app.xml'] = (b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                                     b'<Application>Microsoft Excel</Application></Properties>')
    core = files['docProps/core.xml'].decode('utf-8')
    files['docProps/core.xml'] = re.sub(r'(<dc:creator>|<cp:lastModifiedBy>)[^<]*', r'\1MEF', core).encode('utf-8')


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
    estilos = Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = dict.fromkeys(('vaciadas', 'desbloqueadas', 'bloqueadas', 'formulas', 'agregadas', 'listas', 'listas_rotas', 'listas_repuestas',
                            'auxiliares', 'combinadas', 'estilos_columna', 'filas'), 0)
    propios = {}  # texto de la numeración → numFmtId

    for nombre, ruta in hojas.items():
        q = Cuadro(files[ruta].decode('utf-8'))
        for f1, f2, col, n in COLUMNAS.get(nombre, []):
            q.columnas(f1, f2, col, n)
        if nombre in PLAN:
            antes = len(q.h.filas)
            perdidas = q.repetir(PLAN[nombre])
            # quedan fuera la fila «n» que da estilo a la última y la línea única de medidas (ahora con su título y cuatro filas)
            assert not [r for r in perdidas if (nombre, r) not in {(COST, 22), (COST, 97), (SOST, 20)}], (nombre, perdidas)
            cuenta['filas'] += len(q.h.filas) - antes
        if nombre == HORI:  # tercera alternativa: copia de la segunda
            for r in (6, 7, 10, 12):
                q.h.filas[r][1][numero('L')] = [Cuadro._en(q.h.filas[r][1][numero('J')][0], numero('L'), r), None]
            q.comb = [m for m in q.comb if not (m[0] == numero('L') and m[1] in (6, 7, 10, 12))]
        q.comb += [m for m in ((*partir(a), *partir(b)) for a, b in (x.split(':') for x in COMBINAR.get(nombre, []))) if m not in q.comb]
        h = q.h
        ingresos, editables = set(celdas(INGRESOS.get(nombre, []))), set(celdas(EDITABLES.get(nombre, [])))
        libres = ingresos | editables
        assert not ingresos & editables
        tapadas = {f'{letras(c)}{r}' for c1, r1, c2, r2 in q.comb for r in range(r1, r2 + 1) for c in range(c1, c2 + 1) if (c, r) != (c1, r1)}
        valores, formulas, prefijos = VALORES.get(nombre, {}), FORMULAS.get(nombre, {}), PREFIJOS.get(nombre, {})
        for que, grupo in (('ingreso', libres), ('valor', set(valores)), ('fórmula', set(formulas))):
            assert not grupo & tapadas, (nombre, que, 'tapado por una celda combinada', sorted(grupo & tapadas)[:9])
        assert not libres & (set(valores) | set(formulas)), (nombre, 'ingreso con valor o fórmula', libres & (set(valores) | set(formulas)))
        centradas = set(celdas(CENTRADAS.get(nombre, [])))
        formatos = {ref: f for f, rs in FORMATOS.get(nombre, {}).items() for ref in celdas(rs)}
        for ref, f in AUXILIARES.get(nombre, {}).items():
            c = h.celda(ref, crear=True)
            assert c[1] is None, ref
            c[1] = f'<f>{escapar(f)}</f>'
            cuenta['auxiliares'] += 1
        for ref in [*libres, *formulas, *valores]:
            h.celda(ref, crear=True)
        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{letras(col)}{n}'
                if ref in formulas:
                    cuenta['formulas' if dentro and '<f' in dentro else 'agregadas'] += 1
                    a, dentro = H.sin_tipo(a), f'<f>{escapar(formulas[ref])}</f>'
                elif ref in valores:
                    v = valores[ref]
                    a, dentro = (H.sin_tipo(a), f'<v>{v}</v>') if isinstance(v, int) else (H.sin_tipo(a) + ' t="inlineStr"', f'<is><t>{escapar(v)}</t></is>')
                elif ref in ingresos:
                    if dentro:
                        cuenta['vaciadas'] += 1
                    a, dentro = H.sin_tipo(a), None
                elif dentro is not None and '<f' in dentro and col < 16384:
                    raise AssertionError((nombre, ref, 'fórmula del formato que no está en FORMULAS', dentro[:80]))
                s, libre = H.estilo_de(a), ref in libres
                nuevo = s
                if estilos.bloqueado(nuevo) == libre:
                    nuevo = estilos.con_bloqueo(nuevo, not libre)
                    cuenta['desbloqueadas' if libre else 'bloqueadas'] += 1
                if ref in prefijos:
                    nuevo = estilos.con_formato(nuevo, propios.setdefault(prefijos[ref], 300 + len(propios)))
                elif ref in formatos:
                    nuevo = estilos.con_formato(nuevo, formatos[ref])
                if (ref in ingresos and formatos.get(ref, 49) == 49) or (ref in formulas and ref not in formatos and nombre in (COST, PROB) and ref not in (f'M{SUB}',)) or (nombre == COST and ref in (f'B{C801[-1][0]}', f'B{C804[-1][0]}')):
                    nuevo = estilos.con_texto(nuevo)
                if ref in centradas or ref in ingresos or ref in formulas:
                    nuevo = estilos.con_centro(nuevo, ref in centradas)
                if nuevo != s:
                    a = H.con_estilo(a, nuevo)
                c[0], c[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')
        # el texto de muestra «a» de la celda C17 y la indicación de 13.01 (que pasa a la ayuda del campo) ya no están
        if nombre == P:
            c = h.celda('C17')
            assert c[1], 'C17 ya no trae la «a»'
            c[0], c[1] = H.sin_tipo(c[0]), None
        for r, alto in ALTOS.get(nombre, {}).items():
            at = re.sub(r'\s(?:ht|customHeight|spans)="[^"]*"', '', h.filas[r][0])
            h.filas[r][0] = f'{at} ht="{alto}" customHeight="1"'

        nuevo = q.xml()
        nuevo = re.sub(r'<conditionalFormatting\b.*?</conditionalFormatting>', '', nuevo, flags=re.S)  # solo había una, con #REF!
        nuevo = re.sub(r'<rowBreaks\b.*?</rowBreaks>|<legacyDrawing\b[^>]*/>', '', nuevo, flags=re.S)
        nuevo = re.sub(r'<mc:AlternateContent\b(?:(?!</controls>).)*<controls>.*?</controls>.*?</mc:AlternateContent>', '', nuevo, flags=re.S)
        assert '<control' not in nuevo, nombre
        if nombre != P:
            nuevo = re.sub(r'<drawing\b[^>]*/>', '', nuevo)
        nuevo = H.listas(nuevo, LISTAS.get(nombre, {}), libres, cuenta)
        nuevo = H.bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = H.proteger(nuevo)
        if nombre == AREA:
            nuevo = nuevo.replace(' objects="1"', '', 1)
        nuevo = re.sub(r'\s+(?:macro|tabSelected|topLeftCell|codeName|zoomScaleSheetLayoutView|zoomScaleNormal)="[^"]*"', '', nuevo)
        nuevo = re.sub(r'\s+view="pageBreakPreview"', '', nuevo)
        nuevo = re.sub(r'\bzoomScale="\d+"', 'zoomScale="85"', nuevo)
        nuevo = re.sub(r'<selection\b[^>]*/>', '', nuevo)
        # a lo ancho en una sola hoja de papel, sin la impresora de quien lo guardó
        nuevo = re.sub(r'<sheetPr\s*/>|<sheetPr\b[^>]*>.*?</sheetPr>', '', nuevo, flags=re.S)
        i = nuevo.index('<dimension') if '<dimension' in nuevo else nuevo.index('<sheetViews')
        nuevo = nuevo[:i] + '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>' + nuevo[i:]
        orientacion = 'landscape' if nombre in (COST, GEST, BREC) else 'portrait'
        nuevo = re.sub(r'<pageSetup\b[^>]*/>', f'<pageSetup paperSize="9" orientation="{orientacion}" fitToWidth="1" fitToHeight="0"/>', nuevo)
        nuevo = re.sub(r'<dimension\b[^>]*/>', '', nuevo)
        if nombre in ANCHOS:
            a, b, ancho = ANCHOS[nombre]
            assert '<cols>' not in nuevo
            nuevo = nuevo.replace('<sheetData>', f'<cols><col min="{numero(a)}" max="{numero(b)}" width="{ancho}" customWidth="1"/></cols><sheetData>', 1)
        if nombre == P:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')

    # el marco de 1.04 crece con las filas de indicadores
    rel = files[hojas[P].replace('worksheets/', 'worksheets/_rels/') + '.rels'].decode('utf-8')
    dib = 'xl/drawings/' + re.search(r'drawings/(drawing\d+\.xml)"', rel).group(1)
    d = files[dib].decode('utf-8')
    d, veces = re.subn(r'(<xdr:row>)52(</xdr:row>)', rf'\g<1>{52 + INDICADORES - 1}\2', d)
    assert veces == 1, veces
    files[dib] = re.sub(r'\bmacro="[^"]*"', 'macro=""', d).encode('utf-8')

    st = estilos.a_xml()
    extra = f'<numFmt numFmtId="{FECHA}" formatCode="dd/mm/yyyy"/>' + ''.join(f'<numFmt numFmtId="{i}" formatCode="{escapar(chr(34) + t + chr(34) + "@").replace(chr(34), "&quot;")}"/>' for t, i in propios.items())
    m = re.search(r'<numFmts count="(\d+)">', st)
    assert not re.search(r'numFmtId="(?:3\d\d|299)"\s+formatCode', st)
    st = st.replace(m.group(0), f'<numFmts count="{int(m.group(1)) + len(propios) + 1}">{extra}', 1)
    files['xl/styles.xml'] = st.encode('utf-8')

    quitar_partes(files, hojas)
    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+(?:activeTab|firstSheet)="\d+"', '', wb)
    wb = re.sub(r'\s+codeName="[^"]*"', '', wb)
    wb = re.sub(r'<mc:AlternateContent\b.*?</mc:AlternateContent>', '', wb, flags=re.S)  # carpeta de la computadora de quien lo guardó
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    H.escribir(salida, files, fechas)
    total = sum(len(set(celdas(r))) for r in INGRESOS.values())
    print(f'b) hojas quitadas {len(QUITAR)}; quedan {len(hojas)}')
    print(f'c) filas agregadas {cuenta["filas"]}')
    print(f'd) celdas de ingreso {total} ({cuenta["vaciadas"]} traían un texto de muestra); bloqueadas {cuenta["bloqueadas"]}, desbloqueadas {cuenta["desbloqueadas"]}')
    print(f'f) fórmulas del formato {cuenta["formulas"]}, agregadas {cuenta["agregadas"]}; auxiliares {cuenta["auxiliares"]}; celdas con lista {cuenta["listas"]}')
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
