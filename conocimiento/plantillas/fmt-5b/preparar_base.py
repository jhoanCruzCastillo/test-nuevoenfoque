"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 05-B oficial
(fuentes/mef/Formato05B_directiva001_2019EF6301.xlsx: «Registro agregado de ideas de IOARR»).

El libro oficial trae una sola hoja, sin fórmulas, listas ni protección. Usa el proceso del Formato N° 05-A
(../fmt-5a/preparar_base.py) con los datos de este formato. Hace:

  a) Amplía los cuadros (PLAN): servicios con su indicador de brecha, localizaciones y tipos de IOARR.
  b) Agrega en 10.2 el cuadro de Unidades Formuladoras: el formato pide añadirlas y no trae dónde.
  c) Borra dos «699» que quedaron en blanco sobre blanco y corrige los textos: la nota del numeral 1 remite a los numerales
     6 y 7, pero el tipo de IOARR y las unidades productoras están en el 7 y el 8; «07--C», «Nucleo», «Continua».
  d) Listas: el tipo de IOARR (los mismos nombres de la ficha del Formato N° 07-C) y la X de las casillas.
  e) Celdas auxiliares (columna XFD) para la revisión.
  f) Protección: solo quedan libres las celdas que se llenan. Papel A4 horizontal a lo ancho.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_5a_para_5b', os.path.join(AQUI, '..', 'fmt-5a', 'preparar_base.py'))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
A, H, R, celdas = M.A, M.H, M.R, M.celdas

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato05B_directiva001_2019EF6301.xlsx')
SALIDA = os.path.join(AQUI, 'base.xlsx')
P = 'F08 IDEA IOARR'

# ---------------------------------------------------------------- tamaño de los cuadros
SERVICIOS, LUGARES, TIPOS_FILAS, FORMULADORAS = 3, 8, 8, 6
PLAN = [
    R(1, 19), *[R(20, 28)] * SERVICIOS, R(29, 59), *[[60]] * LUGARES, R(61, 65), *[[67]] * TIPOS_FILAS, R(70, 102),
    [65], *[[67]] * FORMULADORAS, [103],  # el cuadro que falta en 10.2, con el aspecto del cuadro del numeral 8
]
M.PLAN, M.P, A.P = PLAN, P, P
M.OCULTAS, M.ZOOM, M.PAPEL = {66}, 85, 9  # de la 66 solo se pierde el «699»
A.QUITAR = []
M.ANCHOS = {P: {6: 17, 8: 17}}  # «Establecimientos de salud» y «Departamental» se partían a media palabra
F, c = M.F, M.c

BLOQUE = [F(20, k) for k in range(SERVICIOS)]  # primera fila de cada servicio con su indicador
LUG = R(F(60), F(60) + LUGARES - 1)
TIP = R(F(67), F(67) + TIPOS_FILAS - 1)
CAB_UF = F(65, 1)
UFS = R(CAB_UF + 1, CAB_UF + FORMULADORAS)
MOD, FTE = R(F(74), F(78)), R(F(84), F(88))
NOMBRE, UPS, SI_CREDITO, NO_CREDITO = c('F7'), c('B56'), c('C92'), c('C95')
ORGANOS = {'4': R(F(31), F(34)), '5': R(F(39), F(42)), '6': R(F(47), F(49))}
CADENA = R(F(12), F(15))

# ---------------------------------------------------------------- celdas que se llenan
_en = lambda columnas, filas: [f'{x}{r}' for r in filas for x in columnas.split()]
MARCAS = [*_en('E', [*MOD, *FTE]), SI_CREDITO, NO_CREDITO]
INGRESOS = {P: [NOMBRE, UPS, *MARCAS, *_en('D', [*CADENA, *(r for g in ORGANOS.values() for r in g)]),
                *(x for b in BLOQUE for x in (f'G{b}', f'H{b + 2}', f'F{b + 4}', f'H{b + 4}', f'J{b + 4}', f'L{b + 4}', f'H{b + 6}')),
                *_en('B C D', LUG), *_en('B E', [*TIP, *UFS])]}

TIPOS = ['Optimización', 'Ampliación marginal del servicio', 'Ampliación marginal de la edificación u obra civil', 'Ampliación marginal - Adquisición de terrenos',
         'Ampliación marginal - Liberación de interferencias', 'Reposición', 'Rehabilitación']
VALORES = {P: {
    c('B8'): 'Nota: con base en la información consignada en los numerales 7 y 8',
    c('B78'): 'Administración Indirecta - Núcleo Ejecutor',
    c('E92'): 'Se requiere adelantar el registro de las IOARR (Formato N° 07-C) para las cuales solicitan el financiamiento con Recursos por Operaciones Oficiales de Crédito.',
    c('E95'): 'Continúa al numeral 10.2',
    f'B{CAB_UF}': 'ENTIDAD', f'E{CAB_UF}': 'NOMBRE DE LA UNIDAD FORMULADORA',
    **{f'XFA{k + 1}': x for k, x in enumerate(TIPOS)},
}}
X = '"X"'
LISTAS = {P: {**{f'{m}:{m}': X for m in MARCAS}, f'B{TIP[0]}:B{TIP[-1]}': f'$XFA$1:$XFA${len(TIPOS)}'}}

# ---------------------------------------------------------------- celdas auxiliares de revisión
_si = lambda cond: f'IF({cond},1,0)'


def _llano(x):
    """El texto en mayúsculas y sin tildes («Áncash» y «ANCASH» son lo mismo)."""
    x = f'UPPER({x})'
    for a, b in ('ÁA', 'ÉE', 'ÍI', 'ÓO', 'ÚU'):
        x = f'SUBSTITUTE({x},"{a}","{b}")'
    return x


COSTO = c('XFD65')  # suma del numeral 8: el formato no trae el total
AUXILIARES = {P: {
    COSTO: f'SUM(E{TIP[0]}:E{TIP[-1]})',
    # numeral 8: 1 falta el costo, 2 falta el tipo, 3 tipo repetido; XFC: el nombre no dice ese tipo de IOARR (de las
    # ampliaciones marginales con apellido vale también solo este: «liberación de interferencias»)
    **{f'XFD{r}': f'IF(B{r}="",IF(E{r}="",0,2),IF(COUNTIF(B${TIP[0]}:B${TIP[-1]},B{r})>1,3,IF(N(E{r})<=0,1,0)))' for r in TIP},
    **{f'XFC{r}': f'IF(OR(B{r}="",{NOMBRE}=""),0,IF(OR(ISNUMBER(SEARCH(LEFT(B{r},8),{NOMBRE})),AND(ISNUMBER(SEARCH(" - ",B{r})),ISNUMBER(SEARCH(MID(B{r},24,9),{NOMBRE})))),0,1))' for r in TIP},
    # el departamento de la primera localización no está en el nombre
    f'XFC{LUG[0]}': f'IF(OR(B{LUG[0]}="",{NOMBRE}=""),0,IF(ISNUMBER(SEARCH({_llano(f"B{LUG[0]}")},{_llano(NOMBRE)})),0,1))',
    # localización con provincia o distrito, pero sin departamento; o con distrito, pero sin provincia
    **{f'XFD{r}': f'IF(OR(AND(C{r}&D{r}<>"",B{r}=""),AND(D{r}<>"",C{r}="")),1,0)' for r in LUG},
    # 10.2: una fila con la UF y sin la entidad, o al revés; y una municipalidad que registra transferencias de otro nivel de gobierno
    **{f'XFD{r}': _si(f'(B{r}="")<>(E{r}="")') for r in UFS},
    f'XFD{CAB_UF}': _si(f'AND(COUNTA(B{UFS[0]}:B{UFS[-1]})>0,ISNUMBER(SEARCH("municipalidad",D{ORGANOS["4"][1]})))'),
}}

# ---------------------------------------------------------------- presentación
FORMATOS = {P: {4: [*_en('E', TIP), *(x for b in BLOQUE for x in (f'L{b + 4}', f'H{b + 6}'))], 1: [f'J{b + 4}' for b in BLOQUE]}}
ALTOS = {P: {F(7): 48, F(56): 36, **{r: 24 for r in (*CADENA, *(x for g in ORGANOS.values() for x in g), *LUG)}, **{r: 30 for r in (*TIP, *UFS)}, F(73): 48, F(83): 64, F(92): 20, F(93): 20, F(95): 20,
             **{b: 40 for b in BLOQUE}, **{b + 2: 36 for b in BLOQUE}, **{b + 4: 48 for b in BLOQUE}, **{b + 6: 28 for b in BLOQUE}}}
SEPARAR = {P: [f'{a}{r}:{b}{r}' for r in (65, 67) for a, b in (('G', 'I'), ('J', 'L'))] + ['E65:F65']}
COMBINAR = {P: [f'F{F(7)}:L{F(7)}', f'B{F(56)}:F{F(56)}', *(x for b in BLOQUE for x in (f'G{b}:L{b}', f'H{b + 2}:L{b + 2}')), *(f'E{r}:F{r}' for r in (F(65), *TIP, *MOD, *FTE)), *(f'E{r}:L{r}' for r in (CAB_UF, *UFS))]}
ASPECTO = {P: {f'{x}{r}': f'E{r}' for r in (CAB_UF, *UFS) for x in 'GHIJK'} | {f'L{r}': c('L7') for r in (CAB_UF, *UFS)}}
CENTRADAS = {P: [*MARCAS, *(x for b in BLOQUE for x in (f'F{b + 4}', f'H{b + 4}', f'J{b + 4}', f'L{b + 4}', f'H{b + 6}'))]}
A.AREA_IMPRESION = {P: f'$A$2:$P${UFS[-1] + 1}'}

for _n in 'INGRESOS VALORES LISTAS AUXILIARES FORMATOS ALTOS SEPARAR COMBINAR ASPECTO CENTRADAS'.split():
    setattr(M, _n, globals()[_n])
M.EDITABLES, M.VACIAR, M.FORMULAS = {}, {P: [c('G75')]}, {}
EDITABLES = {P: []}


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
