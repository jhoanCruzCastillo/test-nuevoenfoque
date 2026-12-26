"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Formato N° 07-E oficial
(fuentes/mef/Formato7E.xlsx: «Registro de IOARR - Estado de Emergencia por peligro inminente u ocurrencia de desastres»,
Directiva N° 001-2019-EF/63.01; el Excel conserva su nombre anterior, «Registro de inversiones de rehabilitación y de
reposición de emergencia»).

Se prepara igual que los formatos 07-C y 07-D (ver ../ioarr-7c/preparar_base.py, que hace el trabajo): cuadros ampliados,
textos de muestra vaciados, fórmulas de totales y copias, listas, celdas auxiliares y protección. Es mucho más corto: un solo
cuadro de activos (D.2) con sus dos cronogramas (D.3 y D.4), sin registro simplificado ni secciones por tipo de IOARR.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_7c', os.path.join(AQUI, '..', 'ioarr-7c', 'preparar_base.py'))
C7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C7)
H, cols, R = C7.H, C7.cols, C7.R
letras, numero = C7.letras, C7.numero

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'mef', 'Formato7E.xlsx')
SALIDA = os.path.join(AQUI, 'base.xlsx')
HOJA = 'Formato 02 IOARR'           # así se llama la hoja del formato oficial

# ---------------------------------------------------------------- tamaño de los cuadros
LUGARES, ACTIVOS, MESES = 4, 15, 18
SIMPLES = 0

# La fila 59 (rótulo y recuadro ancho) sirve de molde para el sustento del registro fuera de plazo (fila 14).
PLAN = [R(1, 13), [59], R(14, 63), *[[64]] * LUGARES, R(65, 95), *[[97]] * ACTIVOS, R(102, 116), *[[118]] * ACTIVOS, R(120, 133), *[[135]] * ACTIVOS, R(137, 164)]
COLUMNAS = [(115, 127, 'J', MESES - 7), (132, 136, 'J', MESES - 6)]


def F(origen, copia=0):
    """Fila de la base que corresponde a una fila del formato (la copia k-ésima, si se repite)."""
    return [i + 1 for i, r in enumerate(r for g in PLAN for r in g) if r == origen][copia]


_c = lambda a, n: [letras(numero(a) + k) for k in range(n)]
FUERA = F(59)                       # sustento del registro dentro de los 30 días posteriores
UPN, UBI = F(59, 1), F(64)
SITUACION, SOLUCION = F(78), F(85)
D2, ET, TOTAL, CONTROL = F(97), F(102), F(105), F(107)
D3, D3O, SUB3, SUB3O, TOTAL3, D4 = F(118), F(122), F(120), F(125), F(127), F(135)
MOD = F(141)
C2 = D2
MES, MES4 = _c('E', MESES), _c('F', MESES)
TOT2, TOT3 = letras(numero('E') + MESES), letras(numero('F') + MESES)  # columnas de total de D.3 y de D.4
FF2, FF3, FF4 = (R(a, a + ACTIVOS - 1) for a in (D2, D3, D4))

# ---------------------------------------------------------------- celdas que se llenan
INGRESOS = [
    'C8', 'E10', 'E12', f'F{FUERA}', *(f'E{F(r)}' for r in (17, 19, 21, 23)), *(f'H{F(r)}' for r in (28, 29, 30, 31, 34, 35, 36, 37, 40, 41, 42, 43, 46, 49)), f'F{F(55)}', f'F{UPN}',
    *cols('C D E F G', UBI, UBI + LUGARES - 1), f'C{SITUACION}', f'C{SOLUCION}', *cols('C D E F G H I', D2, D2 + ACTIVOS - 1), f'I{ET}:I{ET + 2}', f'I{CONTROL}',
    *cols(MES, D3, D3 + ACTIVOS - 1), *cols(MES, D3O, D3O + 2), *cols(MES4, D4, D4 + ACTIVOS - 1), f'F{MOD}:F{MOD + 3}',
]
EDITABLES = [f'D{F(68)}']           # adjunto de las UP lineales: lo escribe la persona, no la IA

VALORES = {
    f'C{FUERA}': 'Sustento del registro dentro de los 30 días posteriores al plazo de la declaratoria de emergencia (solo en ese caso)',
    f'H{TOTAL}': 'COSTO TOTAL DE INVERSION (A)', f'H{CONTROL}': 'CONTROL CONCURRENTE* (hasta 2% de A)',
    **{f'{c}{F(116)}': k + 1 for k, c in enumerate(MES)}, **{f'{c}{F(133)}': k + 1 for k, c in enumerate(MES4)},
}

# ---------------------------------------------------------------- fórmulas
_copia, _suma = C7._copia, C7._suma
FORMULAS = {
    f'I{TOTAL}': f'SUM(I{D2}:I{ET + 2})', f'{TOT2}{SUB3}': f'SUM({TOT2}{D3}:{TOT2}{D3 + ACTIVOS - 1})', f'{TOT2}{SUB3O}': f'SUM({TOT2}{D3O}:{TOT2}{D3O + 2})',
    f'{TOT2}{TOTAL3}': f'{TOT2}{SUB3}+{TOT2}{SUB3O}', **{f'{TOT2}{D3O + k}': _suma(MES, D3O + k) for k in range(3)},
}
for r2, r3, r4 in zip(FF2, FF3, FF4):
    FORMULAS.update({f'C{r3}': _copia(f'D{r2}'), f'D{r3}': _copia(f'E{r2}'), f'{TOT2}{r3}': _suma(MES, r3), f'C{r4}': _copia(f'D{r2}'), f'D{r4}': _copia(f'E{r2}'),
                     f'E{r4}': _copia(f'G{r2}'), f'{TOT3}{r4}': _suma(MES4, r4)})

# R.D. 005-2020, arts. 2 y 3 (modificados por la R.D. 0002-2023): peligro inminente, ampliación marginal de obra civil y
# rehabilitación; desastres, rehabilitación y reposición.
TIPOS = ['Rehabilitación', 'Reposición', 'Ampliación marginal de la edificación u obra civil']
FACTORES = ['Infraestructura', 'Equipamiento', 'Mobiliario', 'Vehículo']
_l = C7._l
LISTAS = {
    f'F{MOD}:F{MOD + 3}': C7.X, **{f'H{F(r)}:H{F(r)}': _l(['Gobierno Nacional', 'Gobierno Regional', 'Gobierno Local']) for r in (28, 34, 40)},
    f'C{D2}:C{D2 + ACTIVOS - 1}': _l(TIPOS), f'F{D2}:F{D2 + ACTIVOS - 1}': _l(FACTORES),
}

# ---------------------------------------------------------------- celdas auxiliares de revisión
_z = D2 + ACTIVOS - 1
_tipo = lambda t: f'COUNTIF(C{D2}:C{_z},"{t}")'
_ultimo = C7._ultimo
_primero = lambda cs, a, b: 'MIN(' + ','.join(f'IF(SUM({c}{a}:{c}{b})>0,{k + 1},99)' for k, c in enumerate(cs)) + ')'
AUXILIARES = {
    'XFD1': f'IF(COUNTA(C{D2}:E{_z})>0,1,0)',
    # reposición (solo desastres) junto con ampliación marginal (solo peligro inminente); rehabilitación que no es de infraestructura
    'XFD2': f'IF(AND({_tipo(TIPOS[1])}>0,{_tipo(TIPOS[2])}>0),1,0)', 'XFD3': f'SUMPRODUCT((C{D2}:C{_z}="Rehabilitación")*(F{D2}:F{_z}<>"")*(F{D2}:F{_z}<>"Infraestructura"))',
    'XFD4': f'SUMPRODUCT((C{D2}:C{_z}="Reposición")*(F{D2}:F{_z}="Infraestructura"))', 'XFD5': f'SUMPRODUCT((C{D2}:C{_z}="{TIPOS[2]}")*(F{D2}:F{_z}<>"")*(F{D2}:F{_z}<>"Infraestructura"))',
    f'XFD{F(130)}': f'IF(COUNT({MES4[0]}{D4}:{MES4[-1]}{D4 + ACTIVOS - 1})=0,"",{_ultimo(MES4, D4, D4 + ACTIVOS - 1)}-{_primero(MES4, D4, D4 + ACTIVOS - 1)}+1)',
    **{f'XFD{b}': f'IF(COUNT({MES[0]}{b}:{MES[-1]}{b})>0,ROUND({TOT2}{b}-N(I{a}),2),"")' for a, b in zip(FF2, FF3)},
    **{f'XFD{D3O + k}': f'IF(COUNT({MES[0]}{D3O + k}:{MES[-1]}{D3O + k})>0,ROUND({TOT2}{D3O + k}-N(I{ET + k}),2),"")' for k in range(3)},
    **{f'XFD{b}': f'IF(COUNT({MES4[0]}{b}:{MES4[-1]}{b})>0,ROUND({TOT3}{b}-N(H{a}),2),"")' for a, b in zip(FF2, FF4)},
    f'XFD{TOTAL}': f'IF(AND({TOT2}{TOTAL3}>0,I{TOTAL}>0),ROUND({TOT2}{TOTAL3}-I{TOTAL},2),"")',
    f'XFD{CONTROL}': f'IF(N(I{CONTROL})=0,"",IF(I{TOTAL}<=10000000,2,IF(I{CONTROL}>I{TOTAL}*0.02+0.5,1,0)))',
}

# ---------------------------------------------------------------- presentación
FORMATOS = {4: [f'H{D2}:I{_z}', f'I{ET}:I{TOTAL}', f'I{CONTROL}', *cols([*MES, TOT2], D3, TOTAL3), *cols([*MES4, TOT3], D4, D4 + ACTIVOS - 1)]}
ALTOS = {
    8: 54, 12: 54, FUERA: 110, **{F(r): 45 for r in (17, 19, 21, 23)}, **{F(r): 30 for r in (29, 30, 35, 36, 41, 42, 46, 49)}, F(55): 30, UPN: 45, **{UBI + k: 36 for k in range(LUGARES)},
    **{SITUACION + k: 70 for k in range(5)}, **{SOLUCION + k: 70 for k in range(5)}, **{r: 60 for r in FF2}, **{r: 40 for r in (*FF3, *FF4)}, ET: 54, D3O: 36, TOTAL: 36, CONTROL: 54, F(115): 26, F(116): 30, F(133): 24,
}
COMBINAR = ['C8:J8', f'C{FUERA}:E{FUERA}', *(f'C{D3O + k}:D{D3O + k}' for k in range(3))]
# Lo que quita la preparación: las filas «Activo 1», «…», «n» de cada cuadro (se repite una) y los textos de muestra.
ESPERADAS = {96, *R(98, 101), 117, 119, 134, 136}
SEPARAR, VACIAR, SIN_AJUSTE = [], set(), set()
ULTIMA = F(160)


class Estilos(C7.A.Estilos):
    """El Excel oficial trae letra blanca en el código y la localización de la unidad productora: lo que se escribe no se ve."""

    def __init__(self, xml):
        super().__init__(xml)
        self.fuentes = re.findall(r'<font>.*?</font>|<font/>', re.search(r'<fonts\b[^>]*>(.*?)</fonts>', xml, re.S).group(1), re.S)
        self.negras = {}  # fuente blanca → la misma sin color

    def con_centro(self, i, centrar):  # solo se llama con las celdas de ingreso y las de fórmula
        i = super().con_centro(i, centrar)
        xf = (self.xfs + self.nuevos)[i]
        f = int(re.search(r'\bfontId="(\d+)"', xf).group(1))
        if not re.search(r'<color (?:theme="0"|rgb="FFFFFFFF"|indexed="9")\s*/>', self.fuentes[f]):
            return i
        n = self.negras.setdefault(f, len(self.fuentes) + len(self.negras))
        xf = re.sub(r'\bfontId="\d+"', f'fontId="{n}"', xf)
        if xf not in self.nuevos:
            self.nuevos.append(xf)
        return len(self.xfs) + self.nuevos.index(xf)

    def a_xml(self):
        nuevas = ''.join(re.sub(r'<color [^>]*/>', '', self.fuentes[f]) for f in self.negras)
        x = re.sub(r'<fonts count="\d+"', f'<fonts count="{len(self.fuentes) + len(self.negras)}"', super().a_xml(), count=1)
        return x.replace('</fonts>', f'{nuevas}</fonts>', 1)


def preparar(fuente, salida):
    """El trabajo es el del 07-C, con las constantes de este formato."""
    for n in ('HOJA', 'PLAN', 'COLUMNAS', 'C2', 'ACTIVOS', 'SIMPLES', 'INGRESOS', 'EDITABLES', 'VALORES', 'FORMULAS', 'LISTAS', 'AUXILIARES', 'FORMATOS', 'ALTOS', 'COMBINAR', 'ESPERADAS',
              'SEPARAR', 'VACIAR', 'SIN_AJUSTE', 'ULTIMA', 'TOT3'):
        assert hasattr(C7, n), n
        setattr(C7, n, globals()[n])
    C7.A.Estilos = Estilos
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
