"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 06-B oficial
(fuentes/mef/Formato06B_directiva001_2019EF6301.xlsm: «Ficha Técnica General para proyectos de inversión de baja y
mediana complejidad», Directiva N° 001-2019-EF/63.01).

Usa las herramientas del Formato N° 06-A (plantillas/ftg-6a/preparar_base.py). Hace, en este orden:

  a) limpiar_libro.py: quita el vínculo a un libro de otra computadora («Parámetros de evaluación social») y los nombres rotos.
  b) Quita las macros, el MENÚ, la franja de botones de cada hoja (filas 1 a 9) y tres hojas ocultas de trabajo.
  c) Amplía los cuadros (PLAN: filas; COLUMNAS: años y periodos). Las filas nuevas copian el estilo de las del formato.
  d) Vacía los textos de muestra de las celdas donde se escribe («Activo 1», «Servicio 1», «Aulas»…). Los que numeran
     («C.D 1:», «Ae 1») pasan a ser el formato de la celda: se ven al escribir, y no estorban al llenar.
  e) Casillas de verificación (3.05, 3.06, 3.08, 3.09, 12.02, 12.03, 12.05 y 18.01) → celdas con lista «X». Las casillas «Sí / No»
     de 11.01 y 11.02 → una celda con la lista Sí, No.
  f) Fórmulas que el formato deja a mano y son sumas o copias de otro cuadro: 5.02 (el indicador «proviene de la tabla 1.04»),
     8.06, 9.04 y 9.05 (las acciones son las de 9.01), los totales de 9.03, 10.02 y 10.03, los costos de operación y
     mantenimiento de la sección 11 (son los de 9.03), el índice de cobertura, la tarifa, el VAN privado y las marcas de 12.01.
  g) Los factores de corrección de 10.02 que dependen del bien, la región o el combustible se escriben: el formato traía
     1 (mano de obra calificada) y 0.66 (combustibles), que ya no son los del Anexo N° 11 vigente.
  h) Celdas auxiliares (columna XFD; XFC para una lista) para las reglas de revisión de plantilla.json.
  i) Protección de hojas: solo se escribe en las celdas de ingreso. AREA DE ESTUDIO y UNIDAD PRODUCTORA dejan pegar el croquis.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import re
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_6a_para_6b', os.path.join(AQUI, '..', 'ftg-6a', 'preparar_base.py'))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
H, Cuadro, Estilos = A.H, A.Cuadro, A.Estilos
celdas, escapar, partir, letras, numero, cols, R = H.celdas, H.escapar, H.partir, H.col_letras, H.col_num, A.cols, A.R

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato06B_directiva001_2019EF6301.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')

P, AREA, UP, INVO, PROB, HORI, BREC, TECN = ('DATOS GENERALES', 'AREA DE ESTUDIO', 'UNIDAD PRODUCTORA', 'INVOLUCRADOS', 'PROBLEMA-OBJETIVO',
                                             'HORIZONTE DE EVALUACIÓN', 'BRECHA DE SERVICIO', 'ANALISIS TÉCNICO')
COST, EVAL, SOST, GEST, AMBI, MARC = 'COSTO TOTAL', 'EVALUACION SOCIAL', 'SOSTENIBILIDAD', 'GESTIÓN', 'IMPACTO AMBIENTAL', 'MARCO LOGICO'
CONC, FIRM, ANEX, PROT = 'CONCLUSIONES', 'FIRMAS', 'ANEXOS', 'Protocolo final'
A.QUITAR = QUITAR = ['MENÚ', 'DETALLE DEL COSTO TOTAL', 'Hoja1', 'Hoja2']

# ---------------------------------------------------------------- tamaño de los cuadros
ACCIONES = [10, 6, 4, 4, 4]  # acciones por componente, como en el Formato N° 06-A
MEDIDAS = 4                  # medidas de reducción del riesgo y de mitigación ambiental
INDICADORES, LOCALIDADES, SUELOS, SERV_PUB, UPS, PROCESOS, EXPUESTOS = 3, 10, 4, 6, 6, 4, 6
MANTENIDOS, AGENTES, CAUSAS, EFECTOS, ACC_ALT = 9, 8, 5, 3, 5
SERVICIOS, OFERTAS, ACTIVOS_O, REINVERSIONES, RIESGOS = 6, 4, 3, 6, 8
PASOS_EJECUCION, IMPACTOS_E, IMPACTOS_F, ML_COMP, ML_ACC, BENEFICIOS, TARIFAS = 10, 5, 4, 5, 8, 7, 4
ANIOS, PERIODOS = 10, 12
TODAS = sum(ACCIONES) + MEDIDAS
PELIGROS = ['Inundaciones', 'Movimientos en masa', 'Lluvias intensas', 'Helada', 'Nevadas', 'Friaje', 'Sismos', 'Sequías', 'Vulcanismo', 'Tsunamis',
            'Incendios forestales', 'Erosión', 'Vientos fuertes', 'Incendios urbanos', 'Radiación solar', 'Otros']

_med = lambda a, b, c, n: [a, *[b] * (n - 2), c]
PLAN = {
    P: [R(10, 55), *[[55]] * (INDICADORES - 1), R(56, 62)],
    AREA: [R(10, 21), *[[21]] * (LOCALIDADES - 3), R(22, 29), *[[29]] * (LOCALIDADES - 3), R(30, 46), *[[46]] * (SUELOS - 2), R(47, 59), *[[59]] * (SERV_PUB - 2), R(60, 83)],
    UP: [R(10, 25), *[[25]] * (UPS - 3), R(26, 35), *[[34]] * (PROCESOS - 3), R(36, 41), *[R(42, 51)] * PROCESOS, R(63, 93), *[[93]] * (SERVICIOS - 4), R(94, 114), [114],
         R(115, 133), *[[133]] * (EXPUESTOS - 3), R(134, 137)],
    INVO: [R(10, 50), *[[50]] * (AGENTES - 5), R(51, 55)],
    PROB: [R(10, 19), R(20, 22), *[R(23, 25)] * (CAUSAS - 2), R(26, 28), R(29, 31), R(32, 34), R(35, 37), R(38, 40), R(41, 54),
           _med(55, 56, 57, ACCIONES[0]), *(_med(58, 59, 60, n) for n in ACCIONES[1:-1]), _med(61, 62, 63, ACCIONES[-1]), R(64, 81),
           *(_med(a, a + 1, a + 2, ACC_ALT) for a in (82, 85, 88))],
    HORI: [R(10, 32)],
    BREC: [R(10, 34), *[[34]] * (SERVICIOS - 3), R(35, 46), *[[46]] * (SERVICIOS - 4), R(47, 52), *([53, 54], *[[55, 56]] * (ACTIVOS_O - 1), [57, 58]) * OFERTAS,
           R(59, 71), *[[71]] * (SERVICIOS - 4), R(72, 80), *[[80]] * (SERVICIOS - 4), R(81, 83)],
    TECN: [R(10, 54), *[R(80, 95)] * PROCESOS, R(96, 110), *[[111, 112, 112]] * 3, R(114, 123), *[[126]] * TODAS, R(134, 136)],
    COST: [R(10, 18), [19, 20, *[21] * (ACCIONES[0] - 1)], *([22, 23, *[24] * (n - 1)] for n in ACCIONES[1:]), [25, *[26] * MEDIDAS], R(28, 54), *[[54]] * (REINVERSIONES - 3), R(55, 93),
           [94, *[95] * ACCIONES[0]], *([97, *[98] * n] for n in ACCIONES[1:]), [103, *[104] * MEDIDAS], R(105, 134), *[[135]] * TODAS, R(142, 144)],
    EVAL: [R(10, 41), *[R(42, 48)] * (len(ACCIONES) + 1), R(50, 53), [53], R(54, 99), *[R(100, 118)] * 3, R(119, 150)],
    SOST: [R(10, 89), *[[89]] * (RIESGOS - 4), R(90, 93)],
    GEST: [R(10, 40), *[[40]] * (PASOS_EJECUCION - 3), R(41, 90)],
    AMBI: [R(10, 17), *[[18]] * (IMPACTOS_E - 1), R(20, 21), *[[22]] * (IMPACTOS_F - 1), R(24, 27)],
    MARC: [R(10, 17), _med(18, 19, 20, ML_COMP), _med(21, 22, 23, ML_ACC)],
}
SOBRAN = {UP: R(52, 62), TECN: [*R(55, 79), 113, 124, 125, *R(127, 133)], COST: [27, 96, 99, 100, 101, 102, *R(136, 141)], EVAL: [49], AMBI: [19, 23]}
# Hoja → (primera fila, última, columna que se repite, cuántas se agregan), con las filas del formato oficial.
COLUMNAS = {
    BREC: [(42, 47, 'J', 2), (67, 72, 'J', 2), (76, 81, 'J', 2)],
    COST: [(50, 55, 'L', 1), (62, 80, 'L', 1), (90, 105, 'M', 4), (107, 117, 'H', 4), (130, 141, 'M', 5)],
    GEST: [(15, 44, 'L', 7)],
}
# Celdas combinadas del formato que se rehacen a mano (COMBINAR), porque su grupo de filas se repite.
DESCOMBINAR = {BREC: ['B53:C56', 'D53:D54', 'E53:F54', 'G53:H54', 'L53:M54', 'D55:D56', 'E55:F56', 'G55:H56', 'L55:M56']}


def filas_de(hoja, origen, copia=0):
    """Fila de la base que corresponde a una fila del formato (la copia k-ésima, si se repite)."""
    if hoja not in PLAN:
        return origen
    return [i + 1 for i, r in enumerate(r for g in PLAN[hoja] for r in g) if r == origen][copia]


F = filas_de
# Primera fila de datos de cada cuadro, en la base.
A104, A104C = F(P, 55), F(P, 58)
A201, A202, LEY2, FUE2 = F(AREA, 19), F(AREA, 27), F(AREA, 36), F(AREA, 37)
SUELO, CLIMA, ACCESO, SPUB, PELI = F(AREA, 45), F(AREA, 49), F(AREA, 52), F(AREA, 58), F(AREA, 67)
A301, A302, A303, A304 = F(UP, 14), F(UP, 16), F(UP, 23), F(UP, 33)
C305 = [F(UP, 42, k) for k in range(PROCESOS)]
PLAN_O, DOC_O, A306, A307, A308, A309 = F(UP, 69), F(UP, 71), F(UP, 76), F(UP, 90), F(UP, 100), F(UP, 122)
MAPA, LEY3, A310, FUE3 = F(UP, 131), F(UP, 131), F(UP, 133), F(UP, 135)
FACTORES_UP = [('infraestructura', 0, 3), ('equipamiento', 3, 3), ('vehículos', 6, 3), ('otro factor', 9, 1)]
A401, A402, A403 = F(INVO, 16), F(INVO, 24), F(INVO, 46)
A501, OBJ = F(PROB, 16), F(PROB, 48)
CAUSA = [F(PROB, 20), *(F(PROB, 23, k) for k in range(CAUSAS - 2)), F(PROB, 26)]
EFECTO, FIN = [F(PROB, r) for r in (32, 35, 38)], [F(PROB, r) for r in (68, 71, 74)]
ALTERNATIVA = [F(PROB, r) for r in (82, 85, 88)]
MEDIO, _f = [], F(PROB, 55)
for _n in ACCIONES:
    MEDIO.append(list(range(_f, _f + _n)))
    _f += _n
A701, A702, VARIAB, SUP_D, A703, SUP_O, A705, A706 = (F(BREC, r) for r in (18, 24, 33, 38, 44, 63, 69, 78))
A704 = [F(BREC, 53, k) for k in range(OFERTAS)]
T704 = [F(BREC, 58, k) for k in range(OFERTAS)]
A801, A801T, A802, A802T, A804, A805, A806 = (F(TECN, r) for r in (19, 24, 35, 40, 101, 111, 126))
C803 = [F(TECN, 80, k) for k in range(PROCESOS)]
FACTORES_T = [('infraestructura', 0), ('equipo', 5), ('intangibles', 10)]  # cinco filas: activo 1 (2 tecnologías), activo 2 (1), activo 3 (2)
SUB, OTROS, SUBO, TOTAL = F(COST, 29), F(COST, 38), F(COST, 44), F(COST, 46)
A902, FECHA_OP, HOR_F, A903 = F(COST, 53), F(COST, 58), F(COST, 59), F(COST, 65)
INI_E, TIPO_P, NUM_P = F(COST, 86), F(COST, 87), F(COST, 88)
SUB4, OTROS4, SUBO4, TOTAL4, CONCURR = F(COST, 105), F(COST, 109), F(COST, 114), F(COST, 115), F(COST, 117)
AP_SI, AP_NO = F(COST, 124), F(COST, 126)
A1001, A1001B = F(EVAL, 18), F(EVAL, 28)
C1002 = [F(EVAL, 42, k) for k in range(len(ACCIONES) + 1)]
OTROS_S, TOTAL_S = F(EVAL, 50), F(EVAL, 54)
OYM_S, MANT_S = F(EVAL, 64), F(EVAL, 90)
LINEAS_OP = [(F(EVAL, 65), 'Personal', ['calificada', 'semi', 'no']), (F(EVAL, 69), 'Bienes', None), (F(EVAL, 76), 'Servicios', None), (F(EVAL, 83), 'Otros', None)]
C1003 = [F(EVAL, 100, k) for k in range(3)]
A1004, A1005T, A1005 = F(EVAL, 123), F(EVAL, 135), F(EVAL, 142)
S = lambda r, k=0: F(SOST, r, k)
A1104, A1105 = S(76), S(87)
G = lambda r, k=0: F(GEST, r, k)
A1202, A1203E, A1203F, A1204, A1205 = G(50), G(62), G(68), G(76), G(82)
AMB_E, AMB_F = F(AMBI, 17), F(AMBI, 21)
ML_FIN, ML_PRO, ML_C, ML_A = (F(MARC, r) for r in (16, 17, 18, 21))
CRITERIOS = [8, *R(10, 18), *R(20, 33), *R(35, 43)]


def _grupos(ini, con_titulo=True):
    """[(fila del título, [filas de sus acciones])] de los cinco componentes y de las medidas."""
    out, f = [], ini
    for n in [*ACCIONES, MEDIDAS]:
        out.append((f if con_titulo else None, list(range(f + con_titulo, f + con_titulo + n))))
        f += con_titulo + n
    return out


C901, C904, C905, C806 = _grupos(F(COST, 19)), _grupos(F(COST, 94)), _grupos(F(COST, 135), False), _grupos(A806, False)
A904, A905 = C904[0][0], C905[0][1][0]
_abc = lambda a, n: [letras(numero(a) + k) for k in range(n)]
ANIO_B = _abc('F', ANIOS)     # 7.03, 7.05, 7.06, 9.02, 9.03 y la sección 11 (del año 1 al 10)
ANIO_D = _abc('D', ANIOS)     # 7.02
ANIO_S = _abc('C', ANIOS)     # 10.01
ANIO_F = _abc('C', ANIOS + 1)  # 10.03 (del año 0 al 10)
ANIO_T = _abc('E', ANIOS + 1)  # sección 11 (del año 0 al 10)
PER_4, PER_O, PER_5 = _abc('I', PERIODOS), _abc('D', PERIODOS), _abc('J', PERIODOS)
TOT_4, TOT_O, TOT_5 = 'U', 'P', 'V'
SENS = _abc('D', 7)
ACC901, ACC904, ACC905, ACC806 = ([r for _, fs in c for r in fs] for c in (C901, C904, C905, C806))
PASOS = {'ET': (G(18), G(19), G(20), G(23), G(24)), 'SUP': (G(25), G(26), G(27), G(30), G(31)), 'EJE': (G(32), G(33), G(34), G(37), G(38))}
CIERRE = [G(r) for r in (42, 43, 44)]
PASO_ACCION = list(range(G(39), G(39) + PASOS_EJECUCION))
HOJAS_PASO = [r for ini, sel, a, b, x in PASOS.values() for r in (*range(a, b + 1), *([x] if ini != PASOS['EJE'][0] else []))] + PASO_ACCION + CIERRE
TEC_ACTIVO = [f + d + j for f in C803 for _, d in FACTORES_T for j in (0, 2, 3)] + [f + 15 for f in C803]
TEC_FILAS = [f + j for f in C803 for j in range(16)]
UP_FILAS = [f + j for f in C305 for j in range(10)]
LINEAS_S = ['Insumo no transable', 'Insumo transable', 'Mano de obra calificada', 'Mano de obra semicalificada', 'Mano de obra no calificada', 'Combustibles']


def lineas_oym():
    """[(fila del rubro, nombre, [(fila, línea)])] de los costos de operación y mantenimiento a precios sociales."""
    out = []
    for r, n, personal in [*LINEAS_OP, (F(EVAL, 91), 'Mantenimiento', None)]:
        ls = LINEAS_S[2:5] if personal else LINEAS_S
        out.append((r, n, [(r + 1 + j, x) for j, x in enumerate(ls)]))
    return out


OYM_L = lineas_oym()

# ---------------------------------------------------------------- celdas que se llenan
_dos = lambda xs, a, n: cols(xs, a, a + n - 1)
INGRESOS = {
    P: ['R8', 'R10', 'R12', 'R14', *(f'G{r}' for r in range(20, 29, 2)), 'B35', 'J35', 'Q35', 'M42', *_dos('B M Q U Y', A104, INDICADORES), f'M{A104C}'],
    AREA: [*_dos('C G K O S', A201, LOCALIDADES), *_dos('C G K O S', A202, LOCALIDADES), f'T{LEY2}', f'G{FUE2}', *_dos('B E H K', SUELO, SUELOS), *(f'{c}{CLIMA}' for c in 'BEIL'),
           f'B{ACCESO}', *_dos('B H P V', SPUB, SERV_PUB), *_dos('G I Q S', PELI, 16)],
    UP: [f'F{A301}', f'J{A302}', *_dos('C F I L O', A303, UPS), *_dos('C G K', A304, PROCESOS), *(f'{c}{r}' for r in UP_FILAS for c in 'EGIJO'), f'I{PLAN_O + 1}', f'J{PLAN_O + 1}', f'B{DOC_O}',
         *_dos('B D E F G I K M O Q T', A306, MANTENIDOS), *_dos('B D F G H I J', A307, SERVICIOS), *_dos('G H I', A308, 16), *_dos('J K L M', A309, 6), f'N{LEY3}', *_dos('N Q', A310, EXPUESTOS), f'E{FUE3}'],
    INVO: [*(f'{c}{A401}' for c in 'BEHK'), *_dos('G I', A402, 16), *_dos('B', A403 + 1, AGENTES - 1), *_dos('E H K N', A403, AGENTES)],
    PROB: [*(f'{c}{A501}' for c in 'BFJMN'), *(f'{c}{r}' for r in CAUSA for c in 'BF'), *(f'J{r + k}' for r in CAUSA for k in range(3)),
           *(f'{c}{r}' for r in EFECTO for c in 'BF'), *(f'{c}{r + k}' for r in EFECTO for k in range(3) for c in 'JN'), f'B{OBJ}',
           *(f'C{fs[0]}' for fs in MEDIO), *(f'G{r}' for fs in MEDIO for r in fs), *(f'B{r}' for r in FIN), *(f'F{r + k}' for r in FIN for k in range(3)),
           *(f'B{r}' for r in ALTERNATIVA), *(f'{c}{r + k}' for r in ALTERNATIVA for k in range(ACC_ALT) for c in 'FJN')],
    HORI: [f'{c}{F(HORI, r)}' for c in 'HJL' for r in (17, 24, 25, 26, 28)],
    BREC: [f'B{A701}', *_dos(ANIO_D, A702, 5), *_dos('B E H', VARIAB, SERVICIOS), f'B{SUP_D}', *(x for a in (A703, A705, A706) for x in _dos(['B', 'C', 'E', *ANIO_B], a, SERVICIOS)),
           *(f'B{a}' for a in A704), *(f'{c}{a + 2 * j}' for a in A704 for j in range(ACTIVOS_O) for c in 'DEGL'), *(f'I{a + j}' for a in A704 for j in range(2 * ACTIVOS_O)),
           *(f'{c}{t}' for t in T704 for c in 'GL'), f'B{SUP_O}'],
    TECN: [f'B{A801}', *_dos('C F G H', A801T, 3), f'B{A802}', *_dos('C F H', A802T, 3), *(f'E{r}' for r in TEC_ACTIVO), *(f'{c}{r}' for r in TEC_FILAS for c in 'GIJKL'), f'B{A804}',
           *(f'B{A805 + 3 * k}' for k in range(3)), *_dos('D F H J L N', A805, 9)],
    COST: [*(f'B{t}' for t, _ in C901[:-1]), *(f'{c}{r}' for r in ACC901 for c in 'BEGIJKLMN'), f'E{OTROS}:E{OTROS + 4}', *_dos(['B', 'D', 'E', *ANIO_B], A902, REINVERSIONES), f'G{FECHA_OP}', f'G{HOR_F}',
           *(f'{c}{A903 + 7 * s + j}' for s in (0, 1) for j in (1, 2, 3, 4, 6) for c in ANIO_B), f'F{INI_E}', f'F{TIPO_P}', f'F{NUM_P}', *(f'{c}{r}' for r in ACC904 for c in PER_4), *_dos(PER_O, OTROS4, 5), f'P{CONCURR}',
           f'C{AP_SI}', f'C{AP_NO}', f'H{AP_SI}', *_dos(PER_5, A905, TODAS)],
    EVAL: [*_dos('B C E H K', A1001, BENEFICIOS), *_dos(ANIO_S, A1001B, 4), *(f'C{t + 1}:C{t + 6}' for t in C1002), *(f'E{t + 2}:E{t + 6}' for t in C1002), *(f'C{r}' for _, _, ls in OYM_L for r, _ in ls),
           *(f'E{r}' for _, _, ls in OYM_L for r, x in ls if x != LINEAS_S[0]), *(x for t in C1003 for x in (*_dos(ANIO_F, t + 4, 3), *_dos(ANIO_F, t + 10, 5))), *_dos('F G H', A1004, 7), f'B{A1005T}', *_dos(SENS, A1005, 7)],
    SOST: [f'K{S(12)}', *_dos('B E', S(20), TARIFAS), f'{ANIO_T[0]}{S(29)}:{ANIO_T[-1]}{S(29)}', f'B{S(36)}', f'K{S(38)}', *(f'{ANIO_T[0]}{r}:{ANIO_T[-1]}{r}' for r in (S(45), S(46), S(47), S(64), S(65))), f'B{S(56)}', f'D{S(58)}', f'D{S(69)}',
           *_dos('G K', A1104, 4), *_dos('B E H J L', A1105, RIESGOS)],
    GEST: ['F4', 'G4', *(f'B{r}' for r in PASO_ACCION), *(f'{c}{r}' for r in HOJAS_PASO for c in 'FGH'), *_dos('G', A1202, 5), *_dos('G H', A1203E, 5), *_dos('G H', A1203F, 5), f'B{A1204}', *_dos('G', A1205, 5)],
    AMBI: [*_dos('B F I', AMB_E, IMPACTOS_E), *_dos('B F I', AMB_F, IMPACTOS_F)],
    MARC: [*_dos('E H K', ML_FIN, 2), *_dos('E H K', ML_C, ML_COMP + ML_ACC)],
    CONC: ['B6'],
    PROT: [f'{c}{r}' for r in CRITERIOS for c in 'JK'],
}
EDITABLES = {AREA: [f'B{F(AREA, 35)}'], UP: [f'B{F(UP, 130)}'], FIRM: ['E10', 'J10', 'E17', 'J17']}  # los croquis y las firmas

# ---------------------------------------------------------------- textos y números fijos
_anios = lambda hoja, fila, cs, ini=1, pre='Año ': {f'{c}{fila}': f'{pre}{k + ini}' if pre else k + ini for k, c in enumerate(cs)}
_num = lambda c, a, n: {f'{c}{a + k}': k + 1 for k in range(n)}
FACTORES = ['Especificaciones técnicas', 'Garantía del servicio de mantenimiento a los equipos', 'Grado de dependencia del proveedor', 'Entrenamiento que brindará el proveedor', 'Obsolescencia tecnológica',
            'Seguridad industrial y riesgos ambientales asociados', 'Condiciones climáticas y físicas', 'Disponibilidad de recursos']
VALORES = {
    AREA: {**_num('B', A201, LOCALIDADES), **_num('B', A202, LOCALIDADES)},
    UP: {**_num('B', A303, UPS), **_num('B', A304, PROCESOS), **{f'B{r}': f'Proceso {k + 1}' for k, r in enumerate(C305)}, **{f'C{r + 9}': 'Otros' for r in C305},
         **{f'B{A308 + k}': n for k, n in enumerate(PELIGROS)}},
    PROB: {**{f'B{fs[0]}': k + 1 for k, fs in enumerate(MEDIO)}, **{f'A{r}': f'{n} {k + 1}' for n, rs in (('C.D', CAUSA), ('E.D', EFECTO), ('F.D', FIN)) for k, r in enumerate(rs)},
           f'B{F(PROB, 49)}': '* Esta información proviene de la información registrada en la tabla 1.04'},
    HORI: {f'J{F(HORI, 16)}': 'Alternativa 2', f'L{F(HORI, 16)}': 'Alternativa 3'},
    BREC: {**_anios(BREC, F(BREC, 22), ANIO_D), **_anios(BREC, F(BREC, 42), ANIO_B), **_anios(BREC, F(BREC, 67), ANIO_B), **_anios(BREC, F(BREC, 76), ANIO_B)},
    TECN: {**_num('B', A801T, 3), **_num('B', A802T, 3), **{f'B{r}': f'Proceso {k + 1}' for k, r in enumerate(C803)}, **{f'XFC{k + 1}': n for k, n in enumerate(FACTORES)}},
    COST: {**_anios(COST, F(COST, 51), ANIO_B, 1, ''), **_anios(COST, F(COST, 63), ANIO_B, 1, ''), **_anios(COST, F(COST, 91), PER_4, 1, ''), **_anios(COST, F(COST, 107), PER_O, 1, ''),
           **_anios(COST, F(COST, 132), PER_5, 1, 'Periodo '), **{f'{c}{F(COST, 133)}': 'Meta física' for c in PER_5}, f'B{OTROS4 + 4}': 'Otros',
           **{f'A{t}': f'Comp. {k + 1}' for cs in (C901, C904) for k, (t, _) in enumerate(cs[:-1])},
           **{f'A{r}': (f'{k + 1}.{j + 1}' if k < len(ACCIONES) else f'M.{j + 1}') for cs in (C901, C904, C905) for k, (_, fs) in enumerate(cs) for j, r in enumerate(fs)}},
    EVAL: {**_anios(EVAL, F(EVAL, 27), ANIO_S, 1, ''), **{k: v for t in C1003 for k, v in _anios(EVAL, t + 2, ANIO_F, 0, '').items()}, f'H{F(EVAL, 121)}': 'Alternativa 3', f'B{OTROS_S + 4}': 'Otros (línea de base, etc.)',
           f'D{F(EVAL, 62)}': 'Costo a precios de mercado (año 1)',
           **{f'B{t}': f'10.03 FLUJO DE BENEFICIOS Y COSTOS A PRECIOS SOCIALES (EVALUACIÓN SOCIAL) ALTERNATIVA DE SOLUCIÓN N° {k + 1}' for k, t in enumerate(C1003)}},
    SOST: {f'J{S(12)}': '¿Aplica?', f'J{S(38)}': '¿Aplica?', f'B{S(47)}': 'Demanda por servicio 3', **{k: v for r in (27, 42, 62) for k, v in _anios(SOST, S(r), ANIO_T, 0, '').items()}},
    GEST: {**_anios(GEST, G(16), PER_5, 1, ''), f'B{G(67)}': 'Funcionamiento', f'B{G(57)}': '(Referido a los aspectos técnicos y regulatorios que el proyecto deberá cumplir durante las fases de Ejecución y de Funcionamiento).'},
}
# Numeración que se ve delante de lo que se escribe (formato de celda «"C.D 1: "@»).
_tres = lambda c, filas, pre: {f'{c}{r + j}': f'{pre} {k + 1}.{j + 1}: ' for k, r in enumerate(filas) for j in range(3)}
_uno = lambda c, filas, pre: {f'{c}{r}': f'{pre} {k + 1}: ' for k, r in enumerate(filas)}
PREFIJOS = {
    PROB: {**_uno('B', CAUSA, 'C.D'), **_tres('J', CAUSA, 'C.I.'), **_uno('B', EFECTO, 'E.D'), **_tres('J', EFECTO, 'E.I.'), **_uno('B', FIN, 'F.D'), **_tres('F', FIN, 'F.I.'), **_uno('B', ALTERNATIVA, 'Alternativa'),
           **{f'{c}{r + j}': f'{pre} {j + 1}: ' for r in ALTERNATIVA for c, pre in zip('FJN', ('Ae', 'Ai', 'Ac')) for j in range(ACC_ALT)}},
    COST: _uno('B', [t for t, _ in C901[:-1]], 'Componente'),
    AMBI: {**_uno('B', range(AMB_E, AMB_E + IMPACTOS_E), 'Impacto'), **_uno('B', range(AMB_F, AMB_F + IMPACTOS_F), 'Impacto')},
}

# ---------------------------------------------------------------- fórmulas
_suma, _copia = A._suma, A._copia
_c = lambda ref: f"'{COST}'!{ref}"
_o, _m = lambda s, j=0: A903 + 7 * s + j, lambda s: A903 + 7 * s + 5  # filas de operación (y su detalle) y de mantenimiento: s = 0 sin proyecto, 1 con proyecto
INC_O, INC_M = A903 + 14, A903 + 15
_oym = lambda c: f'{_c(f"{c}{_o(1)}")},{_c(f"{c}{_m(1)}")}'
FORMULAS = {
    PROB: {f'F{OBJ}': _copia(f"'{P}'!B{A104}"), f'J{OBJ}': _copia(f'J{A501}'), f'M{OBJ}': _copia(f"'{P}'!M{A104}"), f'N{OBJ}': _copia(f"'{P}'!Y{A104}")},
    HORI: {**{f'{c}{F(HORI, 22)}': f'IF(COUNT({c}{F(HORI, 24)}:{c}{F(HORI, 26)})=0,"",MAX({c}{F(HORI, 24)}:{c}{F(HORI, 26)}))' for c in 'HJL'},
           **{f'{c}{F(HORI, 20)}': f'IF(COUNT({c}{F(HORI, 22)},{c}{F(HORI, 28)})=0,"",MIN({c}{F(HORI, 22)},{c}{F(HORI, 28)}))' for c in 'HJL'},
           **{f'{c}{F(HORI, 31)}': f'IF(COUNT({c}{F(HORI, 17)},{c}{F(HORI, 20)})=0,"",N({c}{F(HORI, 17)})+N({c}{F(HORI, 20)}))' for c in 'HJL'}},
    TECN: {},
    COST: {f'M{SUB}': f'SUM(N{C901[0][0]}:N{C901[-1][1][-1]})', f'E{SUBO}': f'SUM(E{OTROS}:E{OTROS + 4})', f'E{TOTAL}': f'E{SUBO}+M{SUB}',
           **{f'{c}{_o(s)}': f'IF(COUNT({c}{_o(s, 1)}:{c}{_o(s, 4)})=0,"",SUM({c}{_o(s, 1)}:{c}{_o(s, 4)}))' for s in (0, 1) for c in ANIO_B}, **{f'{c}{_m(s)}': _copia(f'{c}{_m(s) + 1}') for s in (0, 1) for c in ANIO_B},
           **{f'{c}{x}': f'IF(COUNT({c}{a},{c}{b})=0,"",N({c}{b})-N({c}{a}))' for c in ANIO_B for x, a, b in ((INC_O, _o(0), _o(1)), (INC_M, _m(0), _m(1)))},
           f'{TOT_4}{SUB4}': f'SUM({TOT_4}{A904}:{TOT_4}{C904[-1][1][-1]})', f'{TOT_O}{SUBO4}': f'SUM({TOT_O}{OTROS4}:{TOT_O}{OTROS4 + 4})', f'{TOT_O}{TOTAL4}': f'{TOT_4}{SUB4}+{TOT_O}{SUBO4}',
           **{f'{TOT_O}{OTROS4 + k}': _suma(PER_O, OTROS4 + k) for k in range(5)}, f'H{AP_NO}': f'E{TOTAL}-N(H{AP_SI})'},
    EVAL: {}, SOST: {}, GEST: {},
}
for k, ((t1, f1), (t4, f4), (_, f5), (_, f6)) in enumerate(zip(C901, C904, C905, C806)):
    if k < len(ACCIONES):
        FORMULAS[COST][f'B{t4}'] = f'IF(B{t1}="","","Componente {k + 1}: "&B{t1})'
    for r1, r4, r5, r6 in zip(f1, f4, f5, f6):
        FORMULAS[COST].update({f'{c}{r4}': _copia(f'{c}{r1}') for c in 'BEG'})
        FORMULAS[COST].update({f'B{r5}': _copia(f'B{r1}'), f'D{r5}': _copia(f'E{r1}'), f'F{r5}': _copia(f'G{r1}'), f'H{r5}': f'IF(N(L{r1})>0,K{r1},IF(I{r1}="","",I{r1}))',
                               f'{TOT_4}{r4}': _suma(PER_4, r4), f'{TOT_5}{r5}': _suma(PER_5, r5)})
        FORMULAS[TECN].update({f'{c6}{r6}': _copia(_c(f'{c1}{r1}')) for c6, c1 in zip('BDFHIJK', 'BEGIJKL')})

# 10.02: el costo de cada componente se reparte en insumos (composición %) y se corrige con los factores del Anexo N° 11.
FE = FORMULAS[EVAL]
_linea = lambda r, tot: f'IF(OR(N($D${tot})=0,N(C{r})=0,N(E{r})=0),"",$D${tot}*C{r}*E{r})'
_sumar = lambda c, rs: f'IF(COUNT({",".join(f"{c}{r}" for r in rs)})=0,"",SUM({",".join(f"{c}{r}" for r in rs)}))'
for k, (t, (t1, fs)) in enumerate(zip(C1002, C901)):
    FE[f'B{t}'] = f'IF({_c(f"B{t1}")}="","","Componente {k + 1}: "&{_c(f"B{t1}")})' if k < len(ACCIONES) else f'IF(D{t}="","","Medidas de reducción del riesgo y de mitigación ambiental")'
    FE[f'D{t}'] = f'IF(SUM({_c(f"N{fs[0]}:N{fs[-1]}")})=0,"",SUM({_c(f"N{fs[0]}:N{fs[-1]}")}))'
    FE[f'E{t + 1}'] = '1/1.18'
    FE.update({f'F{r}': _linea(r, t) for r in range(t + 1, t + 7)})
    FE[f'F{t}'] = f'IF(COUNT(F{t + 1}:F{t + 6})=0,"",SUM(F{t + 1}:F{t + 6}))'
for k in range(5):
    r = OTROS_S + k
    FE.update({f'D{r}': _copia(_c(f'E{OTROS + k}')), f'E{r}': '1/1.18', f'F{r}': f'IF(N(D{r})=0,"",D{r}*E{r})'})
_D, _F = (','.join(f'{c}{t}' for t in C1002) for c in 'DF')
FE[f'D{TOTAL_S}'] = f'IF(COUNT({_D},D{OTROS_S}:D{OTROS_S + 4})=0,"",SUM({_D},D{OTROS_S}:D{OTROS_S + 4}))'
FE[f'F{TOTAL_S}'] = f'IF(OR(COUNT({_F})=0,COUNT({_F})<COUNT({_D})),"",SUM({_F},F{OTROS_S}:F{OTROS_S + 4}))'
for j, (r, n, ls) in enumerate(OYM_L):
    con, sin = ((_o(1, j + 1), _o(0, j + 1)) if j < 4 else (_m(1) + 1, _m(0) + 1))
    FE[f'D{r}'] = f'IF(COUNT({_c(f"F{con}")},{_c(f"F{sin}")})=0,"",N({_c(f"F{con}")})-N({_c(f"F{sin}")}))'
    FE[f'F{r}'] = f'IF(COUNT(F{ls[0][0]}:F{ls[-1][0]})=0,"",SUM(F{ls[0][0]}:F{ls[-1][0]}))'
    for q, x in ls:
        FE[f'F{q}'] = _linea(q, r)
        if x == LINEAS_S[0]:
            FE[f'E{q}'] = '1/1.18'
_rub = [r for r, *_ in OYM_L]
FE.update({f'D{OYM_S}': _sumar('D', _rub[:4]), f'F{OYM_S}': _sumar('F', _rub[:4]), f'D{MANT_S}': _copia(f'D{_rub[4]}'), f'F{MANT_S}': _copia(f'F{_rub[4]}')})
# 10.03: totales y flujo neto de cada alternativa. Un año sin montos cuenta como cero si la alternativa tiene flujo.
for t in C1003:
    hay = f'COUNT($C{t + 4}:$M{t + 6},$C{t + 10}:$M{t + 14})'
    for c in ANIO_F:
        FE.update({f'{c}{t + 7}': f'IF({hay}=0,"",SUM({c}{t + 4}:{c}{t + 6}))', f'{c}{t + 15}': f'IF({hay}=0,"",SUM({c}{t + 10}:{c}{t + 14}))', f'{c}{t + 16}': f'IF({hay}=0,"",{c}{t + 7}-{c}{t + 15})'})

FS = FORMULAS[SOST]
for r, si in ((S(30), S(12)), (S(44), S(38)), (S(66), None)):
    cond = f'$K${si}<>"Sí"' if si else f'COUNT($E${S(64)}:$O${S(65)})=0'
    FS[f'E{r}'] = f'IF({cond},"",0)'
    FS.update({f'{c}{r}': f'IF(OR({cond},COUNT({_oym(c)})=0),"",SUM({_oym(c)}))' for c in ANIO_B})
for c in ANIO_T:
    a, b = f'{c}{S(29)}', f'{c}{S(30)}'
    FS.update({f'{c}{S(31)}': f'IF(COUNT({a},{b})<2,"",{a}-{b})', f'{c}{S(32)}': f'IF(OR(COUNT({a},{b})<2,N({b})=0),"",{a}/{b})',
               f'{c}{S(67)}': f'IF(COUNT($E${S(64)}:$O${S(65)})=0,"",N({c}{S(64)})-N({c}{S(65)})-N({c}{S(66)}))'})
FS.update({f'E{S(49)}': f'IF(SUM(E{S(44)}:O{S(44)})=0,"",SUM(E{S(44)}:O{S(44)}))', f'E{S(50)}': f'IF(SUM(E{S(45)}:O{S(47)})=0,"",SUM(E{S(45)}:O{S(47)}))', f'E{S(51)}': f'IF(COUNT(E{S(49)}:E{S(50)})<2,"",E{S(49)}/E{S(50)})',
           f'D{S(70)}': f'IF(OR(N(D{S(69)})=0,COUNT(E{S(67)}:O{S(67)})=0),"",E{S(67)}+NPV(D{S(69)},F{S(67)}:O{S(67)}))'})

# 12.01: los títulos toman la primera y la última fecha de sus actividades y las marcas salen de las fechas (como en el 06-A).
_TIT = {}
for ini, sel, a, b, x in PASOS.values():
    _TIT[sel] = (a, b)
    if ini == PASOS['EJE'][0]:
        _TIT[x] = (PASO_ACCION[0], PASO_ACCION[-1])
    _TIT[ini] = (sel, PASO_ACCION[-1] if ini == PASOS['EJE'][0] else x)
for t, (a, b) in _TIT.items():
    FORMULAS[GEST].update({f'F{t}': f'IF(COUNT(F{a}:F{b})=0,"",MIN(F{a}:F{b}))', f'G{t}': f'IF(COUNT(G{a}:G{b})=0,"",MAX(G{a}:G{b}))'})
_G1, _GN = G(18), CIERRE[-1]
assert (_G1, G(16)) == (A.F(A.GEST, 9), A.F(A.GEST, 7)), 'el plan de 12.01 ya no está en las filas del 06-A'
_AUX_PLAN = {
    'XFD1': f'IF(COUNT(F{_G1}:F{_GN})=0,0,MIN(F{_G1}:F{_GN}))',
    'XFD2': f'IF(OR(XFD1=0,COUNT(G{_G1}:G{_GN})=0),0,(YEAR(MAX(G{_G1}:G{_GN}))-YEAR(XFD1))*12+MONTH(MAX(G{_G1}:G{_GN}))-MONTH(XFD1)+1)',
    'XFD3': 'IF(XFD2<=12,1,IF(XFD2<=24,2,IF(XFD2<=36,3,IF(XFD2<=48,4,IF(XFD2<=72,6,12)))))',
}
for r in range(_G1, _GN + 1):
    for k, c in enumerate(PER_5):
        FORMULAS[GEST][f'{c}{r}'] = (f'IF(AND(N($F{r})>0,N($G{r})>=N($F{r})),IF(AND(INT({A._mes(f"$F{r}")}/$XFD$3)<={k},INT({A._mes(f"$G{r}")}/$XFD$3)>={k}),"X",""),"")')
FORMULAS[GEST][f'J{G(15)}'] = A.FORMULAS[A.GEST][f'J{A.F(A.GEST, 6)}']

_X = '"X"'
LISTAS = {
    P: {'R8:R8': '"Gobierno Nacional,Gobierno Regional,Gobierno Local"'},
    AREA: {x: '"Sí,No"' for x in _dos('G Q', PELI, 16)},
    UP: {**{f'I{r}': _X for r in UP_FILAS}, f'I{PLAN_O + 1}:J{PLAN_O + 1}': _X, f'D{A306}:F{A306 + MANTENIDOS - 1}': _X, f'G{A308}:I{A308 + 15}': _X, f'J{A309}:M{A309 + 5}': _X},
    INVO: {f'E{A403}:E{A403 + AGENTES - 1}': '"Cooperante,Beneficiario,Oponente,Perjudicado"'},
    TECN: {f'{c}{r}': '$XFC$1:$XFC$8' for r in TEC_FILAS for c in 'IJK'},
    COST: {f'F{TIPO_P}:F{TIPO_P}': '"Meses,Bimestres,Trimestres,Cuatrimestres,Semestres,Años"', f'C{AP_SI}:C{AP_SI}': _X, f'C{AP_NO}:C{AP_NO}': _X},
    EVAL: {f'C{A1001}:C{A1001 + BENEFICIOS - 1}': '"Directo,Indirecto,Externalidad positiva,Intangible"'},
    SOST: {f'K{S(12)}:K{S(12)}': '"Sí,No"', f'K{S(38)}:K{S(38)}': '"Sí,No"', f'H{A1105}:H{A1105 + RIESGOS - 1}': '"Baja,Media,Alta"', f'J{A1105}:J{A1105 + RIESGOS - 1}': '"Bajo,Moderado,Mayor"'},
    GEST: {f'G{a}:G{a + 4}': _X for a in (A1202, A1203E, A1203F, A1205)},
    PROT: {f'J{r}': _X for r in CRITERIOS},
}
LISTAS = {h: {k if ':' in k else f'{k}:{k}': v for k, v in d.items()} for h, d in LISTAS.items()}

# ---------------------------------------------------------------- h) celdas auxiliares de revisión
_npv = lambda f: f'(C{f}+NPV(0.08,D{f}:M{f}))'
_cerca = lambda dato, calc: f'IF(ABS({dato}-{calc})<=MAX(1,ABS({dato})*0.005),0,ROUND({dato}-{calc},2))'
AUXILIARES = {
    GEST: {**_AUX_PLAN, **{f'XFD{r}': f'IF(AND(N(F{r})>0,N(G{r})>0,N(G{r})<N(F{r})),1,0)' for r in HOJAS_PASO}, f'XFD4': 'IF(AND(XFD2>0,N(F4)*12+N(G4)>0),N(F4)*12+N(G4)-XFD2,"")'},
    COST: {
        **{f'XFD{r}': f'IF(AND(N(M{r})>0,N(N{r})>0,OR(N(J{r})>0,N(L{r})>0)),IF(MIN(ABS(M{r}*N(J{r})-N{r}),ABS(M{r}*N(L{r})-N{r}),ABS(M{r}*N(J{r})*N(L{r})-N{r}))<=MAX(1,N{r}*0.001),0,'
                      f'ROUND(MIN(ABS(M{r}*N(J{r})-N{r}),ABS(M{r}*N(L{r})-N{r})),2)),"")' for r in ACC901},
        **{f'XFD{r4}': f'IF(COUNT({PER_4[0]}{r4}:{PER_4[-1]}{r4})>0,ROUND({TOT_4}{r4}-N(N{r1}),2),"")' for r1, r4 in zip(ACC901, ACC904)},
        **{f'XFD{OTROS4 + k}': f'IF(COUNT({PER_O[0]}{OTROS4 + k}:{PER_O[-1]}{OTROS4 + k})>0,ROUND({TOT_O}{OTROS4 + k}-N(E{OTROS + k}),2),"")' for k in range(5)},
        **{f'XFD{r5}': f'IF(COUNT({PER_5[0]}{r5}:{PER_5[-1]}{r5})>0,ROUND({TOT_5}{r5}-IF(N(L{r1})>0,L{r1},N(J{r1})),2),"")' for r1, r5 in zip(ACC901, ACC905)},
        f'XFD{AP_SI}': f'IF(AND(C{AP_SI}="X",C{AP_NO}="X"),2,IF(OR(C{AP_SI}="X",C{AP_NO}="X"),1,0))',
        f'XFD{TOTAL}': f"IF(AND(SUM('{AMBI}'!I{AMB_E}:I{AMB_E + IMPACTOS_E - 1})>0,E{TOTAL}>0),ROUND(SUM('{AMBI}'!I{AMB_E}:I{AMB_E + IMPACTOS_E - 1})-SUM(N{C901[-1][1][0]}:N{C901[-1][1][-1]}),2),\"\")",
        # control concurrente: lo que pasa del 2 %, y el costo total cuando no llega a 10 millones; costo total, si ya hay
        f'XFD{CONCURR}': f'IF(AND(N(P{CONCURR})>0,E{TOTAL}>0),ROUND(P{CONCURR}-E{TOTAL}*0.02,2),"")', f'XFD{CONCURR - 1}': f'IF(AND(N(P{CONCURR})>0,E{TOTAL}>0,E{TOTAL}<=10000000),E{TOTAL},"")',
        f'XFD{SUBO}': f'IF(E{TOTAL}>0,E{TOTAL},"")',
    },
    # años en que la brecha no es la demanda menos la oferta (en cualquiera de los dos signos), si los tres cuadros nombran el mismo servicio
    BREC: {f'XFD{A706 + k}': f'IF(AND(TRIM(B{A706 + k})<>"",TRIM(B{A706 + k})=TRIM(B{A703 + k}),TRIM(B{A706 + k})=TRIM(B{A705 + k}),COUNT(F{A706 + k}:O{A706 + k})>0),'
                             + '+'.join(f'IF(COUNT({c}{A706 + k},{c}{A703 + k},{c}{A705 + k})=3,IF(ABS(ABS({c}{A706 + k})-ABS({c}{A703 + k}-{c}{A705 + k}))>MAX(1,ABS({c}{A703 + k})*0.005),1,0),0)' for c in ANIO_B) + ',"")' for k in range(SERVICIOS)},
    # XFD2: 1 si existe unidad productora (no es un proyecto solo de creación): la sección 3 se exige
    P: {'XFD2': 'IF(AND(ISNUMBER(SEARCH("creaci",B35)),NOT(ISNUMBER(SEARCH("mejora",B35))),NOT(ISNUMBER(SEARCH("amplia",B35))),NOT(ISNUMBER(SEARCH("recupera",B35)))),0,1)',
        f'XFD{A104}': f"IF(AND(ISNUMBER(Y{A104}),ISNUMBER('{PROB}'!N{A501}),TRIM(B{A104})=TRIM('{PROB}'!F{A501})),ROUND(Y{A104}-'{PROB}'!N{A501},4),\"\")"},
    # peligros con antecedentes en 2.05 sin grado de exposición en 3.08 (si la unidad productora existe), y filas con más de una marca
    UP: {**{f'XFD{A308 + k}': f'IF(COUNTIF(G{A308 + k}:I{A308 + k},"X")>1,2,IF(AND(COUNTIF($G${A308}:$I${A308 + 15},"X")>0,\'{AREA}\'!G{PELI + k}="Sí",COUNTIF(G{A308 + k}:I{A308 + k},"X")=0),1,0))' for k in range(16)},
         **{f'XFD{A309 + k}': f'COUNTIF(J{A309 + k}:M{A309 + k},"X")' for k in range(6)}, f'XFD{PLAN_O + 1}': f'COUNTIF(I{PLAN_O + 1}:J{PLAN_O + 1},"X")'},
    EVAL: {**{f'XFD{t}': f'IF(COUNT(C{t + 1}:C{t + 6})>0,ROUND((SUM(C{t + 1}:C{t + 6})-1)*100,2),"")' for t in C1002},
           **{f'XFD{r}': f'IF(COUNT(C{ls[0][0]}:C{ls[-1][0]})>0,ROUND((SUM(C{ls[0][0]}:C{ls[-1][0]})-1)*100,2),"")' for r, _, ls in OYM_L},
           # VAN y VAC escritos en 10.04 menos los que dan los flujos de 10.03 con la tasa social de descuento de 8 %
           **{f'XFD{t + 16}': f'IF(AND(COUNT(C{t + 16}:M{t + 16})=11,ISNUMBER({c}{A1004}),SUM(C{t + 4}:M{t + 6})>0,SUM(C{t + 10}:M{t + 14})>0),{_cerca(f"{c}{A1004}", _npv(t + 16))},"")' for t, c in zip(C1003, 'FGH')},
           **{f'XFD{t + 15}': f'IF(AND(COUNT(C{t + 15}:M{t + 15})=11,ISNUMBER({c}{A1004 + 3}),SUM(C{t + 10}:M{t + 14})>0),{_cerca(f"{c}{A1004 + 3}", _npv(t + 15))},"")' for t, c in zip(C1003, 'FGH')},
           # el centro de la tabla de sensibilidad (0 %, 0 %) es el indicador de la alternativa elegida
           f'XFD{A1005 + 3}': f'IF(AND(ISNUMBER(G{A1005 + 3}),COUNT(F{A1004}:H{A1004 + 6})>0),IF(SUMPRODUCT((ABS(F{A1004}:H{A1004 + 6}-G{A1005 + 3})<=MAX(0.01,ABS(G{A1005 + 3})*0.005))*(F{A1004}:H{A1004 + 6}<>""))>0,0,1),"")'},
    SOST: {f'XFD{S(12)}': f'IF(AND(K{S(12)}="Sí",K{S(38)}="Sí"),1,0)'},
}

# ---------------------------------------------------------------- presentación
FECHA = A.FECHA
FORMATOS = {
    AREA: {49: [*_dos('S', A201, LOCALIDADES), *_dos('S', A202, LOCALIDADES)]},
    P: {0: [*_dos('Y', A104, INDICADORES), f'M{A104C}'], 1: _dos('U', A104, INDICADORES)},
    UP: {4: [*_dos('K', A306, MANTENIDOS), *_dos('F G H I J', A307, SERVICIOS)]},
    INVO: {0: _dos('G', A402, 16), 4: [f'B{A401}']},
    PROB: {0: [f'N{A501}']},
    HORI: {0: [f'{c}{F(HORI, r)}' for c in 'HJL' for r in (17, 20, 22, 24, 25, 26, 28, 31)]},
    BREC: {4: [*_dos(ANIO_D, A702, 5), *(x for a in (A703, A705, A706) for x in _dos(ANIO_B, a, SERVICIOS)), *(f'{c}{a + 2 * j}' for a in A704 for j in range(ACTIVOS_O) for c in 'GL'), *(f'{c}{t}' for t in T704 for c in 'GL')],
           10: _dos('E', VARIAB, SERVICIOS)},
    TECN: {4: [*_dos('G', A801T, 3), *_dos('I K', A806, TODAS)]},
    COST: {4: [f'J{ACC901[0]}:J{ACC901[-1]}', f'L{ACC901[0]}:N{ACC901[-1]}', f'M{SUB}', f'E{OTROS}:E{OTROS + 4}', f'E{SUBO}', f'E{TOTAL}', *_dos(['E', *ANIO_B], A902, REINVERSIONES), *_dos(ANIO_B, A903, 16),
               *(f'{c}{r}' for r in ACC904 for c in [*PER_4, TOT_4]), f'{TOT_4}{SUB4}', *_dos([*PER_O, TOT_O], OTROS4, 5), f'{TOT_O}{SUBO4}', f'{TOT_O}{TOTAL4}', f'P{CONCURR}', f'H{AP_SI}', f'H{AP_NO}', *_dos([*PER_5, TOT_5], A905, TODAS)],
           49: [f'G{FECHA_OP}', f'F{INI_E}']},
    EVAL: {4: [*_dos(ANIO_S, A1001B, 4), *(f'{c}{r}' for t in C1002 for r in range(t, t + 7) for c in 'DF' if not (c == 'D' and r > t)), *_dos('D F', OTROS_S, 6), f'D{OYM_S}', f'F{OYM_S}', f'D{MANT_S}', f'F{MANT_S}',
               *(f'{c}{r}' for r, _, _ in OYM_L for c in 'DF'), *(f'F{r}' for _, _, ls in OYM_L for r, _ in ls), *(x for t in C1003 for x in (*_dos(ANIO_F, t + 4, 4), *_dos(ANIO_F, t + 10, 7))),
               f'F{A1004}:H{A1004}', f'F{A1004 + 2}:H{A1004 + 6}', *_dos(SENS, A1005, 7)],
           10: [f'F{A1004 + 1}:H{A1004 + 1}', *(f'C{t + 1}:C{t + 6}' for t in C1002), *(f'C{r}' for _, _, ls in OYM_L for r, _ in ls)],
           300: [*(f'E{t + 1}:E{t + 6}' for t in C1002), f'E{OTROS_S}:E{OTROS_S + 4}', *(f'E{r}' for _, _, ls in OYM_L for r, _ in ls)]},
    SOST: {4: [*_dos('E', S(20), TARIFAS), *(f'E{r}:O{r}' for r in (S(29), S(30), S(31), S(44), S(45), S(46), S(47), S(64), S(65), S(66), S(67))), f'E{S(49)}:E{S(51)}', f'D{S(70)}'], 10: [f'E{S(32)}:O{S(32)}', f'D{S(69)}']},
    GEST: {FECHA: cols('F G', _G1, _GN)},
    AMBI: {4: [*_dos('I', AMB_E, IMPACTOS_E), *_dos('I', AMB_F, IMPACTOS_F)]},
}
_alto = lambda a, n, h: {a + k: h for k in range(n)}
ALTOS = {
    P: {35: 60, 42: 30, **_alto(A104, INDICADORES, 45)},
    AREA: {**_alto(SUELO, SUELOS, 40), CLIMA: 45, ACCESO: 110, **_alto(SPUB, SERV_PUB, 40), **_alto(PELI, 16, 40), **_alto(F(AREA, 36), 1, 170)},
    UP: {**_alto(A303, UPS, 30), **_alto(A304, PROCESOS, 60), **{r: 40 for r in UP_FILAS}, DOC_O: 30, **_alto(A306, MANTENIDOS, 45), **_alto(A307, SERVICIOS, 28), **_alto(A308, 16, 18), **_alto(A310, EXPUESTOS, 30), F(UP, 131): 150},
    INVO: {A401: 45, **_alto(A402, 16, 27), **_alto(A403, AGENTES, 75)},
    PROB: {A501: 75, OBJ: 75, **{r + k: 36 for r in [*CAUSA, *EFECTO, *FIN] for k in range(3)}, **{r: 30 for fs in MEDIO for r in fs}, **{r + k: 36 for r in ALTERNATIVA for k in range(ACC_ALT)}},
    BREC: {A701: 130, SUP_D: 130, SUP_O: 130, **_alto(VARIAB, SERVICIOS, 30), **{r: 36 for a in (A703, A705, A706) for r in range(a, a + SERVICIOS)}, **{a + j: 30 for a in A704 for j in range(2 * ACTIVOS_O)}, **{t: 24 for t in T704}},
    TECN: {A801: 110, A802: 110, **_alto(A804, 4, 40), **_alto(A801T, 3, 40), **_alto(A802T, 3, 45), **{r: 60 for r in TEC_FILAS}, **_alto(A805, 9, 45), **_alto(A806, TODAS, 30)},
    COST: {**{r: 36 for r in [*ACC901, *ACC904, *ACC905]}, **_alto(A902, REINVERSIONES, 27), **{t: 24 for cs in (C901, C904) for t, _ in cs}, F(COST, 118): 45},
    EVAL: {**_alto(A1001, BENEFICIOS, 60), A1005T: 40, A1005T + 1: 40, A1005T + 2: 40, **{t: 30 for t in C1002}, **{t: 20 for t in C1003}},
    SOST: {**_alto(S(20), TARIFAS, 26), S(36): 100, S(56): 100, **_alto(A1104, 4, 75), **_alto(A1105, RIESGOS, 60)},
    GEST: {**{r: 27 for r in PASO_ACCION}, A1204: 40, **_alto(A1203E, 5, 30), **_alto(A1203F, 5, 30)},
    AMBI: {**_alto(AMB_E, IMPACTOS_E, 36), **_alto(AMB_F, IMPACTOS_F, 36)},
    MARC: {**_alto(ML_FIN, 2, 75), **_alto(ML_C, ML_COMP + ML_ACC, 60)},
    CONC: {r: 75 for r in R(6, 9)},
}
_junta = lambda pares, filas: [f'{x}{r}:{y}{r}' for r in filas for x, y in pares]
COMBINAR = {
    AREA: [*_junta([('E', 'G')], range(SUELO, SUELO + SUELOS)), f'G{FUE2}:S{FUE2}'],
    UP: [f'E{FUE3}:M{FUE3}'],
    PROB: _junta([('G', 'J')], [r for fs in MEDIO for r in fs]),
    HORI: [f'L{F(HORI, 28)}:L{F(HORI, 29)}'],
    BREC: [y for a in A704 for y in (f'B{a}:C{a + 5}', *(f'{x}{a + 2 * j}:{z}{a + 2 * j + 1}' for j in range(ACTIVOS_O) for x, z in (('D', 'D'), ('E', 'F'), ('G', 'H'), ('L', 'M'))))],
    COST: [f'E{OTROS + 3}:F{OTROS + 3}'],
    SOST: [f'B{S(36)}:M{S(36)}', f'B{S(56)}:M{S(56)}'],
    GEST: [f'B{A1204}:M{A1204}'],
}
# Celdas de ingreso que el formato pinta como rótulo: toman el aspecto de una celda de ingreso de la misma hoja (y al revés).
ESTILO_DE = {
    UP: {f'F{A307}': [*(f'{c}{r}' for r in range(A307, A307 + SERVICIOS) for c in 'BC'), *(f'I{r}' for r in UP_FILAS), f'I{PLAN_O + 1}', f'J{PLAN_O + 1}', *(f'{c}{r}' for r in range(A306, A306 + MANTENIDOS) for c in 'DEF'),
                          *(f'{c}{r}' for r in range(A308, A308 + 16) for c in 'GHI'), *(f'{c}{r}' for r in range(A309, A309 + 6) for c in 'JKLM'), f'N{LEY3}', f'E{FUE3}']},
    TECN: {f'G{C803[0]}': [f'{c}{r}' for r in TEC_FILAS for c in 'IJK'], f'D{A805}': [f'B{A805 + 3 * k}' for k in range(3)]},
    COST: {f'D{OTROS4}': [f'P{CONCURR}'], f'{TOT_4}{ACC904[0]}': [f'{TOT_4}{r}' for r in C904[-1][1]]},
    BREC: {f'E{A703}': [f'{c}{r}' for r in range(VARIAB, VARIAB + SERVICIOS) for c in 'BCD']},
    EVAL: {f'C{C1002[0] + 1}': [*(f'E{t + j}' for t in C1002 for j in range(2, 7)), *(f'E{r}' for _, _, ls in OYM_L for r, x in ls if x != LINEAS_S[0])], f'E{A1001}': [f'B{A1005T}'],
           # los montos por año, todos a la derecha (el formato alterna justificado y derecha)
           f'D{A1001B}': [*(f'{c}{r}' for r in range(A1001B, A1001B + 4) for c in ANIO_S), *(f'{c}{t + j}' for t in C1003 for j in (4, 5, 6, 10, 11, 12, 13, 14) for c in ANIO_F)],
           **{f'E{C1003[0] + j}': [f'{c}{t + j}' for t in C1003 for c in ANIO_F] for j in (7, 15)}},
    SOST: {f'E{S(20)}': [*(f'{c}{r}' for r in range(S(20), S(20) + TARIFAS) for c in 'BCD'), f'K{S(12)}', f'K{S(38)}'],
           f'B{S(36)}': [f'B{S(56)}'], f'E{S(29)}': [f'{c}{r}' for r in (S(29), S(30), S(45), S(46), S(47), S(64), S(65), S(66), S(67)) for c in ANIO_T]},
    GEST: {f'F{G(20)}': [f'G{a + k}' for a in (A1202, A1203E, A1203F, A1205) for k in range(5)]},
    PROT: {'K8': [f'J{r}' for r in CRITERIOS]},
}
CENTRADAS = {
    AREA: _dos('G Q', PELI, 16), GEST: [*cols(PER_5, _G1, _GN), *_dos('G', A1202, 5), *_dos('G', A1203E, 5), *_dos('G', A1203F, 5), *_dos('G', A1205, 5)], PROT: [f'J{r}' for r in CRITERIOS],
    UP: [*(f'I{r}' for r in UP_FILAS), f'I{PLAN_O + 1}:J{PLAN_O + 1}', *_dos('D E F', A306, MANTENIDOS), *_dos('G H I', A308, 16), *_dos('J K L M', A309, 6)], SOST: [f'K{S(12)}', f'K{S(38)}'],
    COST: [f'C{AP_SI}', f'C{AP_NO}'],
}
# (primera columna, última, ancho): un costo de más de un millón salía «###», y aquí los hay de decenas de millones.
ANCHOS = {COST: ('H', 'V', 15), TECN: ('I', 'K', 16), EVAL: ('C', 'M', 15), SOST: ('D', 'O', 14), BREC: ('F', 'O', 12), PROB: ('N', 'Q', 11), UP: ('F', 'J', 12)}
_ult = lambda hoja: sum(len(g) for g in PLAN[hoja])
AREA_IMPRESION = {P: f'$A$1:$AC${_ult(P)}', AREA: f'$A$1:$AB${_ult(AREA)}', UP: f'$A$1:$U${_ult(UP)}', INVO: f'$A$1:$Q${_ult(INVO)}', PROB: f'$A$1:$Q${_ult(PROB)}', HORI: f'$A$1:$N${_ult(HORI)}', BREC: f'$A$1:$P${_ult(BREC)}',
                  TECN: f'$A$1:$O${_ult(TECN)}', COST: f'$A$1:$W${_ult(COST)}', EVAL: f'$A$1:$N${_ult(EVAL)}', SOST: f'$A$1:$P${_ult(SOST)}', GEST: f'$A$1:$V${_ult(GEST)}', AMBI: f'$A$1:$J${_ult(AMBI)}', MARC: f'$A$1:$N${_ult(MARC)}',
                  CONC: '$A$1:$N$10', FIRM: '$A$1:$N$19', ANEX: '$A$1:$P$17', PROT: '$A$1:$N$45'}
A.AREA_IMPRESION = AREA_IMPRESION


def datos_generales(files, rel):
    """Los títulos de 1.01 a 1.04 son dibujos: se quedan, corridos con las filas; los botones de navegación se van."""
    dib = 'xl/drawings/' + re.search(r'drawings/(drawing\d+\.xml)"', files[rel].decode('utf-8')).group(1)
    d = files[dib].decode('utf-8')

    def ancla(m):
        x = m.group(0)
        if int(re.search(r'<xdr:row>(\d+)</xdr:row>', x).group(1)) < 9:
            return ''
        x = re.sub(r'<xdr:row>(\d+)</xdr:row>', lambda q: f'<xdr:row>{int(q.group(1)) - 9 + (INDICADORES - 1 if int(q.group(1)) >= 56 else 0)}</xdr:row>', x)
        return re.sub(r'<a:hlinkClick\b[^>]*/>|<a:hlinkClick\b.*?</a:hlinkClick>', '', re.sub(r'\bmacro="[^"]*"', 'macro=""', x), flags=re.S)
    d = re.sub(r'<xdr:(twoCellAnchor|oneCellAnchor|absoluteAnchor)\b.*?</xdr:\1>', ancla, d, flags=re.S)
    assert 'r:id=' not in d and 'r:embed=' not in d and d.count('<xdr:twoCellAnchor') == 8, d.count('<xdr:twoCellAnchor')
    files[dib] = d.encode('utf-8')
    files.pop(dib.replace('drawings/', 'drawings/_rels/') + '.rels', None)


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
    datos_generales(files, hojas[P].replace('worksheets/', 'worksheets/_rels/') + '.rels')
    estilos = Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = dict.fromkeys(('vaciadas', 'desbloqueadas', 'bloqueadas', 'formulas', 'agregadas', 'listas', 'listas_rotas', 'listas_repuestas',
                            'auxiliares', 'combinadas', 'estilos_columna', 'filas'), 0)
    propios = {}  # texto de la numeración → numFmtId (300 es el de los factores: 0.000)

    for nombre, ruta in hojas.items():
        q = Cuadro(files[ruta].decode('utf-8'))
        for f1, f2, col, n in COLUMNAS.get(nombre, []):
            q.columnas(f1, f2, col, n)
        quitar = {(*partir(a), *partir(b)) for a, b in (x.split(':') for x in DESCOMBINAR.get(nombre, []))}
        assert quitar <= set(q.comb), (nombre, 'no estaban combinadas', quitar - set(q.comb))
        q.comb = [m for m in q.comb if m not in quitar]
        if nombre in PLAN:
            antes = len(q.h.filas)
            perdidas = [r for r in q.repetir(PLAN[nombre]) if r not in SOBRAN.get(nombre, [])]
            assert not perdidas, (nombre, 'filas del formato que se pierden', perdidas)
            cuenta['filas'] += len(q.h.filas) - antes
        if nombre == HORI:  # tercera alternativa: copia de la segunda
            for r in (16, 17, 20, 22, 24, 25, 26, 28, 29, 31):
                r = F(HORI, r)
                q.h.filas[r][1][numero('L')] = [Cuadro._en(q.h.filas[r][1][numero('J')][0], numero('L'), r), None]
            q.comb = [m for m in q.comb if not (m[0] <= numero('L') <= m[2] and m[1] in {F(HORI, x) for x in (16, 17, 20, 22, 24, 25, 26, 28, 31)})]
        nuevas = [(*partir(a), *partir(b)) for a, b in (x.split(':') for x in COMBINAR.get(nombre, []))]
        q.comb += [m for m in nuevas if m not in q.comb]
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
        for origen, destinos in ESTILO_DE.get(nombre, {}).items():
            s = H.estilo_de(h.celda(origen)[0])
            for ref in destinos:
                c = h.celda(ref, crear=True)
                c[0] = H.con_estilo(c[0], s)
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
                elif ref in libres:
                    if dentro:
                        cuenta['vaciadas'] += 1
                    a, dentro = H.sin_tipo(a), None
                elif dentro is not None and '<f' in dentro and col < 16383:
                    raise AssertionError((nombre, ref, 'fórmula del formato que no está en FORMULAS', dentro[:80]))
                s, libre = H.estilo_de(a), ref in libres
                nuevo = s
                if estilos.bloqueado(nuevo) == libre:
                    nuevo = estilos.con_bloqueo(nuevo, not libre)
                    cuenta['desbloqueadas' if libre else 'bloqueadas'] += 1
                if ref in prefijos:
                    nuevo = estilos.con_formato(nuevo, propios.setdefault(prefijos[ref], 301 + len(propios)))
                elif ref in formatos:
                    nuevo = estilos.con_formato(nuevo, formatos[ref])
                if (ref in ingresos and formatos.get(ref, 49) == 49) or (ref in formulas and ref not in formatos and nombre in (COST, PROB, TECN, EVAL)):
                    nuevo = estilos.con_texto(nuevo)
                if ref in centradas or ref in ingresos or ref in formulas:
                    nuevo = estilos.con_centro(nuevo, ref in centradas)
                if nuevo != s:
                    a = H.con_estilo(a, nuevo)
                c[0], c[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')
        if nombre == P:  # el texto de muestra «a»
            c = h.celda('C16')
            assert c[1], 'C16 ya no trae la «a»'
            c[0], c[1] = H.sin_tipo(c[0]), None
        for r, alto in ALTOS.get(nombre, {}).items():
            at = re.sub(r'\s(?:ht|customHeight|spans)="[^"]*"', '', h.filas[r][0])
            h.filas[r][0] = f'{at} ht="{alto}" customHeight="1"'

        nuevo = q.xml()
        nuevo = re.sub(r'<conditionalFormatting\b.*?</conditionalFormatting>', '', nuevo, flags=re.S)  # solo pintaban las muestras, y uno es #REF!
        nuevo = re.sub(r'<rowBreaks\b.*?</rowBreaks>|<colBreaks\b.*?</colBreaks>|<legacyDrawing\b[^>]*/>|<phoneticPr\b[^>]*/>', '', nuevo, flags=re.S)
        nuevo = re.sub(r'<mc:AlternateContent\b(?:(?!</controls>).)*<controls>.*?</controls>.*?</mc:AlternateContent>', '', nuevo, flags=re.S)
        assert '<control' not in nuevo, nombre
        if nombre != P:
            nuevo = re.sub(r'<drawing\b[^>]*/>', '', nuevo)
        # Las listas del formato leían la hoja «Hoja2», que se quita: todas están en LISTAS.
        nuevo = re.sub(r'<(x14:)?dataValidation\b(?:[^>]*/>|.*?</\1dataValidation>)', '', nuevo, flags=re.S)
        nuevo = H.listas(nuevo, LISTAS.get(nombre, {}), libres, cuenta)
        nuevo = H.bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = H.proteger(nuevo)
        if nombre in (AREA, UP):
            nuevo = nuevo.replace(' objects="1"', '', 1)
        nuevo = re.sub(r'\s+(?:macro|tabSelected|topLeftCell|codeName|zoomScaleSheetLayoutView|zoomScaleNormal)="[^"]*"', '', nuevo)
        nuevo = re.sub(r'\s+view="pageBreakPreview"|<pane\b[^>]*/>|<selection\b[^>]*/>', '', nuevo)
        nuevo = re.sub(r'\bzoomScale="\d+"', 'zoomScale="85"', nuevo)
        nuevo = re.sub(r'<sheetPr\s*/>|<sheetPr\b[^>]*/>|<sheetPr\b[^>]*>.*?</sheetPr>', '', nuevo, flags=re.S)
        i = nuevo.index('<dimension') if '<dimension' in nuevo else nuevo.index('<sheetViews')
        nuevo = nuevo[:i] + '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>' + nuevo[i:]
        orientacion = 'landscape' if nombre in (COST, GEST, BREC, EVAL, SOST) else 'portrait'
        nuevo = re.sub(r'<pageSetup\b[^>]*/>', f'<pageSetup paperSize="9" orientation="{orientacion}" fitToWidth="1" fitToHeight="0"/>', nuevo)
        nuevo = re.sub(r'<dimension\b[^>]*/>', '', nuevo)
        if nombre in ANCHOS:
            nuevo = anchos(nuevo, *ANCHOS[nombre])
        if nombre == P:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')

    st = estilos.a_xml()
    extra = f'<numFmt numFmtId="{FECHA}" formatCode="dd/mm/yyyy"/><numFmt numFmtId="300" formatCode="0.000"/>' + ''.join(
        f'<numFmt numFmtId="{i}" formatCode="{escapar(chr(34) + t + chr(34) + "@").replace(chr(34), "&quot;")}"/>' for t, i in propios.items())
    m = re.search(r'<numFmts count="(\d+)">', st)
    usados = {int(x) for x in re.findall(r'<numFmt numFmtId="(\d+)"', st)}
    assert not usados & {FECHA, 300, *propios.values()}, 'número de formato repetido'
    st = st.replace(m.group(0), f'<numFmts count="{int(m.group(1)) + len(propios) + 2}">{extra}', 1)
    files['xl/styles.xml'] = st.encode('utf-8')

    A.quitar_partes(files, hojas)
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


def anchos(xml, a, b, ancho):
    """Ensancha las columnas a..b y deja las demás como están."""
    a, b = numero(a), numero(b)
    m = re.search(r'<cols>(.*?)</cols>', xml, re.S)
    out = []
    for t in re.findall(r'<col\b[^>]*/>', m.group(1)) if m else []:
        i, j = (int(re.search(rf'\b{k}="(\d+)"', t).group(1)) for k in ('min', 'max'))
        for x, y in ((i, min(j, a - 1)), (max(i, b + 1), j)):
            if x <= y:
                out.append((x, re.sub(r'\bmin="\d+"', f'min="{x}"', re.sub(r'\bmax="\d+"', f'max="{y}"', t))))
        s = re.search(r'\bstyle="(\d+)"', t)
        for x in range(max(i, a), min(j, b) + 1):
            out.append((x, f'<col min="{x}" max="{x}" width="{ancho}" customWidth="1"{" " + s.group(0) if s else ""}/>'))
    hay = {x for x, _ in out}
    out += [(x, f'<col min="{x}" max="{x}" width="{ancho}" customWidth="1"/>') for x in range(a, b + 1) if x not in hay]
    nuevas = f'<cols>{"".join(t for _, t in sorted(out))}</cols>'
    return xml.replace(m.group(0), nuevas, 1) if m else xml.replace('<sheetData>', nuevas + '<sheetData>', 1)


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
